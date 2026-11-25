"""Dashboard des analyses BAAC (étape 14)."""

from pathlib import Path
from html import escape
import sys

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
from dash import Dash, dash_table, dcc, html
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder
from sklearn.cluster import DBSCAN
from statsmodels.tsa.statespace.sarimax import SARIMAX

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_loading import load_config, load_insee_population
from src.q1_aggregation import aggregate_accidents_by_time_band, run_q1
from src.visualization import tracer_classement, tracer_volume_et_taux

TEAM_MEMBERS = ["Richard", "Clément", "Adrian", "Oussama"]
DATASET_NAME = "BAAC — ONISR / Ministère de l'Intérieur"
ACCIDENTS_PATH = PROJECT_ROOT / "data" / "processed" / "accidents.parquet"
USERS_PATH = PROJECT_ROOT / "data" / "processed" / "usagers.parquet"
CONFIG = load_config(PROJECT_ROOT / "config" / "config.yaml")
EARTH_RADIUS_KM = 6371.0088
SAMPLE_SEED = CONFIG["random_seed"]
# Libellés lisibles des indicateurs de Q1 (axes et légendes des graphiques)
Q1_LABELS = {
    "dep": "Département",
    "nombre_accidents": "Accidents",
    "taux_annuel_moyen_pour_100k": "Accidents par an pour 100 000 hab.",
    "taux_mortalite_accidents_pct": "Part d'accidents mortels (%)",
}


# Fonction : charger la population INSEE si elle est disponible
# Input : config (dict), configuration du projet
# Output : DataFrame ["dep", "population"], ou None si le fichier est introuvable
def load_population_or_none(config):
    try:
        # Télécharge le fichier INSEE seulement s'il n'est pas déjà dans data/external/
        return load_insee_population(config, download=True)
    except (RuntimeError, FileNotFoundError, KeyError, ValueError):
        return None


# Fonction : afficher les résultats de Q1 (agrégation par département et par tranche horaire)
# Input : accidents (DataFrame), population (DataFrame | None) issue de l'INSEE
# Output : contenu Dash : classement en volume, taux pour 100 000 habitants,
#          volume et gravité par tranche horaire, tableau par département
# Note : les graphiques viennent de src/visualization.py, pour que le dashboard
#        et le notebook 05 affichent exactement les mêmes figures.
def build_q1(accidents, population=None):
    result, population_available = run_q1(accidents, population)
    count_figure = tracer_classement(
        result,
        "dep",
        "nombre_accidents",
        "Top 20 des départements par nombre d'accidents",
        couleur="taux_mortalite_accidents_pct",
        libelles=Q1_LABELS,
    )
    children = [
        html.P(
            "Unité : accidents. Le taux de mortalité correspond à la part "
            "d'accidents avec au moins un usager tué."
        ),
        dcc.Graph(figure=count_figure),
    ]

    if population_available:
        rate_figure = tracer_classement(
            result,
            "dep",
            "taux_annuel_moyen_pour_100k",
            "Top 20 des départements — accidents par an pour 100 000 habitants",
            couleur="taux_mortalite_accidents_pct",
            libelles=Q1_LABELS,
        )
        missing = int(result["population"].isna().sum())
        year = CONFIG["source"]["external"].get("insee_population_year", "")
        children += [
            html.P(
                f"Dataset externe : populations municipales INSEE {year} par département. "
                "Taux annuel moyen = accidents × 100 000 / population / "
                f"{accidents['an'].nunique()} années. {missing} territoires absents "
                "du fichier INSEE des départements n'ont pas de taux."
            ),
            dcc.Graph(figure=rate_figure),
        ]
    else:
        children.append(
            html.P("Population INSEE indisponible : le taux pour 100 000 habitants n'est pas affiché.")
        )

    # Même agrégation, par tranche horaire (variable commune de feature_engineering.py)
    time_bands = aggregate_accidents_by_time_band(accidents)
    night = time_bands.loc[time_bands["taux_mortalite_accidents_pct"].idxmax()]
    busiest = time_bands.loc[time_bands["nombre_accidents"].idxmax()]
    children += [
        html.P(
            f"Par tranche horaire : « {busiest['tranche_horaire']} » concentre le plus "
            f"d'accidents ({busiest['part_accidents_pct']:.1f} %), mais c'est "
            f"« {night['tranche_horaire']} » qui est la plus grave "
            f"({night['taux_mortalite_accidents_pct']:.1f} % d'accidents mortels). "
            "Un nombre d'accidents ne se lit donc pas comme un niveau de risque."
        ),
        dcc.Graph(
            figure=tracer_volume_et_taux(
                time_bands,
                "tranche_horaire",
                "nombre_accidents",
                "taux_mortalite_accidents_pct",
                "Volume et gravité des accidents par tranche horaire",
            )
        ),
    ]

    table = result.round(1)                # tableau lisible
    children.append(
        dash_table.DataTable(
            data=table.to_dict("records"),
            columns=[{"name": column, "id": column} for column in table.columns],
            page_size=12,
            sort_action="native",
            style_table={"overflowX": "auto"},
            style_cell={"textAlign": "left", "padding": "8px"},
        )
    )
    return html.Div(children)


# Fonction : calculer des règles d'association orientées vers les accidents mortels
# Input : accidents (DataFrame), configuration (dict)
# Output : contenu Dash avec support, confiance et lift sur un échantillon reproductible
def build_q2(accidents, config):
    variables = ["lum", "atm", "catr", "surf", "agg"]
    sample_size = min(50_000, len(accidents))
    sample = accidents.sample(n=sample_size, random_state=SAMPLE_SEED)
    rows = []
    for row in sample[variables + ["accident_mortel"]].itertuples(index=False, name=None):
        items = [
            f"{column}={value}"
            for column, value in zip(variables, row[:-1])
            if pd.notna(value)
        ]
        items.append(f"accident_mortel={bool(row[-1])}")
        rows.append(items)

    encoder = TransactionEncoder()
    matrix = pd.DataFrame(
        encoder.fit(rows).transform(rows),
        columns=encoder.columns_,
    )
    parameters = config["analysis"]["pattern_mining"]
    itemsets = apriori(
        matrix,
        min_support=parameters["min_support"],
        use_colnames=True,
        max_len=3,
        low_memory=True,
    )
    if itemsets.empty or itemsets["itemsets"].map(len).max() < 2:
        return html.Div("Aucun motif fréquent suffisant avec les paramètres actuels.")

    rules = association_rules(
        itemsets,
        num_itemsets=len(sample),
        metric="confidence",
        min_threshold=parameters["min_confidence"],
    )
    rules = rules.loc[
        rules["consequents"].map(lambda items: "accident_mortel=True" in items)
        & (rules["lift"] > 1)
    ].sort_values("lift", ascending=False).head(10)
    if rules.empty:
        patterns = itemsets.loc[itemsets["itemsets"].map(len) > 1].copy()
        patterns["Motif"] = patterns["itemsets"].map(
            lambda items: " + ".join(sorted(items))
        )
        patterns["Support (%)"] = 100 * patterns["support"]
        frequent_figure = px.bar(
            patterns.nlargest(10, "support").sort_values("support"),
            x="Support (%)",
            y="Motif",
            orientation="h",
            title="Top 10 des motifs fréquents",
            labels={"Support (%)": "Support"},
        )
        return html.Div(
            [
                html.P(
                    f"Aucune règle lift > 1 vers un accident mortel n'a été trouvée "
                    f"dans l'échantillon reproductible de {sample_size:,} accidents. "
                    "Les motifs fréquents ci-dessous restent descriptifs; ils "
                    "n'impliquent pas de causalité."
                ),
                html.P(
                    f"Paramètres exploratoires : support ≥ {parameters['min_support']:.3f}, "
                    f"confiance ≥ {parameters['min_confidence']:.2f}."
                ),
                dcc.Graph(figure=frequent_figure),
            ]
        )

    rules = rules.copy()
    rules["Règle"] = rules["antecedents"].map(lambda items: " + ".join(sorted(items)))
    rules["Support (%)"] = 100 * rules["support"]
    rules["Confiance (%)"] = 100 * rules["confidence"]
    figure = px.bar(
        rules.sort_values("lift"),
        x="lift",
        y="Règle",
        orientation="h",
        title="Top des règles associées aux accidents mortels (lift > 1)",
        labels={"lift": "Lift"},
        hover_data={"Support (%)": ":.2f", "Confiance (%)": ":.2f"},
    )
    columns = ["Règle", "Support (%)", "Confiance (%)", "lift"]
    return html.Div(
        [
            html.P(
                f"Apriori sur un échantillon aléatoire reproductible de "
                f"{sample_size:,} accidents. Les règles affichées ont un lift > 1; "
                "elles indiquent une association, pas une causalité."
            ),
            dcc.Graph(figure=figure),
            dash_table.DataTable(
                data=rules[columns].round(3).to_dict("records"),
                columns=[{"name": column, "id": column} for column in columns],
                page_size=10,
                style_cell={"textAlign": "left", "padding": "8px"},
            ),
        ]
    )


# Fonction : ajuster SARIMA et prévoir les accidents mensuels
# Input : accidents (DataFrame), configuration (dict)
# Output : contenu Dash avec série observée et intervalle de prévision
def build_q3(accidents, config):
    forecasting = config["analysis"]["forecasting"]
    monthly = (
        accidents.set_index("date")
        .resample(forecasting["frequency"])
        .size()
        .asfreq(forecasting["frequency"], fill_value=0)
    )
    if len(monthly) < 36:
        raise ValueError("La prévision SARIMA nécessite au moins 36 mois observés.")

    fit = SARIMAX(
        monthly,
        order=(1, 1, 1),
        seasonal_order=(1, 1, 1, 12),
        enforce_stationarity=False,
        enforce_invertibility=False,
    ).fit(disp=False, maxiter=100)
    forecast = fit.get_forecast(steps=forecasting["horizon"])
    interval = forecast.conf_int()

    figure = go.Figure()
    figure.add_trace(go.Scatter(x=monthly.index, y=monthly, name="Observé"))
    figure.add_trace(
        go.Scatter(x=forecast.predicted_mean.index, y=forecast.predicted_mean,
                   name="Prévision", line={"color": "#e45756"})
    )
    figure.add_trace(
        go.Scatter(
            x=list(forecast.predicted_mean.index) + list(forecast.predicted_mean.index[::-1]),
            y=list(interval.iloc[:, 1]) + list(interval.iloc[:, 0][::-1]),
            fill="toself",
            fillcolor="rgba(228,87,86,0.18)",
            line={"color": "rgba(255,255,255,0)"},
            name="Intervalle 95 %",
        )
    )
    figure.update_layout(
        title=f"Prévision SARIMA à {forecasting['horizon']} mois",
        xaxis_title="Mois",
        yaxis_title="Nombre d'accidents",
    )
    total = max(0, int(round(forecast.predicted_mean.sum())))
    return html.Div(
        [
            html.P(
                f"Prévision indicative : environ {total:,} accidents sur les "
                f"{forecasting['horizon']} prochains mois. L'intervalle affiché "
                "représente l'incertitude du modèle; 2020 constitue une rupture COVID-19."
            ),
            dcc.Graph(figure=figure),
        ]
    )


# Fonction : grouper les coordonnées avec DBSCAN haversine
# Input : accidents (DataFrame), configuration (dict)
# Output : contenu Dash avec carte d'échantillon, part de bruit et nombre de clusters
def build_q4(accidents, config):
    spatial = accidents.loc[
        accidents["lat"].notna()
        & accidents["long"].notna()
        & ~accidents["coordonnees_suspectes"]
        & accidents["lat"].between(-25, 55)
        & accidents["long"].between(-180, 180),
        ["Num_Acc", "dep", "lat", "long"],
    ]
    sample_size = min(20_000, len(spatial))
    if sample_size < config["analysis"]["spatial_clustering"]["min_samples"]:
        return html.Div("Pas assez de coordonnées valides pour DBSCAN.")

    sample = spatial.sample(n=sample_size, random_state=SAMPLE_SEED).copy()
    coordinates = np.radians(sample[["lat", "long"]].to_numpy(dtype=float))
    settings = config["analysis"]["spatial_clustering"]
    labels = DBSCAN(
        eps=settings["eps_km"] / EARTH_RADIUS_KM,
        min_samples=settings["min_samples"],
        metric="haversine",
        algorithm="ball_tree",
        n_jobs=-1,
    ).fit_predict(coordinates)
    sample["cluster"] = [
        "Bruit" if label < 0 else f"Cluster {label}"
        for label in labels
    ]
    cluster_count = len(set(labels)) - int(-1 in labels)
    noise_pct = 100 * float((labels < 0).mean())
    figure = px.scatter_map(
        sample,
        lat="lat",
        lon="long",
        color="cluster",
        hover_data=["dep"],
        title="DBSCAN haversine — échantillon des accidents géolocalisés",
        zoom=4,
    )
    return html.Div(
        [
            html.P(
                f"{cluster_count} clusters; {noise_pct:.1f} % des points sont classés "
                f"bruit. Échantillon reproductible de {sample_size:,} points; "
                f"eps={settings['eps_km']} km, min_samples={settings['min_samples']}."
            ),
            dcc.Graph(figure=figure),
        ]
    )


if ACCIDENTS_PATH.exists() and USERS_PATH.exists():
    accidents = pd.read_parquet(ACCIDENTS_PATH)
    q1_content = build_q1(accidents, load_population_or_none(CONFIG))
    q2_content = build_q2(accidents, CONFIG)
    q3_content = build_q3(accidents, CONFIG)
    q4_content = build_q4(accidents, CONFIG)
else:
    missing = [
        str(path.relative_to(PROJECT_ROOT))
        for path in (ACCIDENTS_PATH, USERS_PATH)
        if not path.exists()
    ]
    unavailable = html.Div(
        [
            html.P("Données traitées absentes : " + ", ".join(missing)),
            html.P("Exécutez `python -m src.data_cleaning` pour les générer."),
        ],
        style={"padding": "24px", "color": "#a33"},
    )
    q1_content = q2_content = q3_content = q4_content = unavailable

app = Dash(__name__, title="Dashboard BAAC")
app.layout = html.Div(
    [
        html.Header(
            [
                html.H1("Accidents corporels — tableau de bord BAAC"),
                html.P(DATASET_NAME),
                html.P("Équipe : " + " · ".join(TEAM_MEMBERS)),
            ],
            style={"background": "#17324d", "color": "white", "padding": "20px"},
        ),
        dcc.Tabs(
            [
                dcc.Tab(label="Q1 — Agrégation", children=q1_content),
                dcc.Tab(label="Q2 — Motifs fréquents", children=q2_content),
                dcc.Tab(label="Q3 — Prévision", children=q3_content),
                dcc.Tab(label="Q4 — Clustering spatial", children=q4_content),
            ]
        ),
    ],
    style={"fontFamily": "Arial, sans-serif"},
)


# Fonction : récupérer les figures Plotly contenues dans un composant Dash
# Input : component (composant Dash, liste ou texte), parcouru récursivement
# Output : liste des figures Plotly trouvées, dans l'ordre d'affichage
def collect_graphs(component):
    if isinstance(component, dcc.Graph):
        return [component.figure]
    children = getattr(component, "children", None)
    if isinstance(children, (list, tuple)):
        return [figure for child in children for figure in collect_graphs(child)]
    if children is not None:
        return collect_graphs(children)
    return []


# Fonction : récupérer les textes contenus dans un composant Dash
# Input : component (composant Dash, liste ou texte), parcouru récursivement
# Output : liste des textes trouvés, pour les reprendre dans l'export statique
def collect_text(component):
    if isinstance(component, str):
        return [component]
    children = getattr(component, "children", None)
    if isinstance(children, (list, tuple)):
        return [text for child in children for text in collect_text(child)]
    if children is not None:
        return collect_text(children)
    return []


# Fonction : exporter les graphiques du dashboard vers un HTML statique
# Input : output_path (str | Path | None), chemin de sortie facultatif ;
#         par défaut celui de config.yaml (paths.dashboard_export)
# Output : Path du fichier HTML contenant les graphiques Q1-Q4
def export_static_dashboard(output_path=None):
    output_path = Path(output_path or PROJECT_ROOT / CONFIG["paths"]["dashboard_export"])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tabs = app.layout.children[1].children
    sections = []
    include_plotlyjs = "cdn"
    for tab in tabs:
        plots = collect_graphs(tab.children)
        text_html = "".join(
            f"<p>{escape(text)}</p>" for text in collect_text(tab.children)
        )
        plot_html = "".join(
            pio.to_html(
                figure,
                full_html=False,
                include_plotlyjs=include_plotlyjs,
            )
            for figure in plots
        )
        include_plotlyjs = False
        if not plot_html and not text_html:
            plot_html = "<p>Aucun graphique n'a été produit avec les données et réglages actuels.</p>"
        sections.append(
            f"<section><h2>{escape(tab.label)}</h2>{text_html}{plot_html}</section>"
        )

    document = (
        "<!doctype html><html lang=\"fr\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        "<title>Dashboard BAAC</title>"
        "<style>body{font-family:Arial,sans-serif;max-width:1200px;margin:auto;padding:20px}"
        "header{background:#17324d;color:white;padding:18px}section{margin:28px 0}"
        "</style></head><body>"
        f"<header><h1>Accidents corporels — {escape(DATASET_NAME)}</h1>"
        f"<p>Équipe : {escape(' · '.join(TEAM_MEMBERS))}</p></header>"
        + "".join(sections)
        + "</body></html>"
    )
    output_path.write_text(document, encoding="utf-8")
    return output_path


if __name__ == "__main__":
    export_static_dashboard()
    app.run(host="127.0.0.1", port="8050", debug=False)