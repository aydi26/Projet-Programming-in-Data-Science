"""Vérification de l'environnement de travail.

Chaque membre lance `pytest tests/test_environment.py -v` après l'installation
décrite dans le README. Les tests n'exercent pas des imports « à vide » : ils
reproduisent en miniature ce que le projet fera réellement sur les données BAAC
(lecture au format 2019+, Parquet, Apriori, SARIMA, DBSCAN haversine, Dash),
afin qu'un incompatibilité de version soit détectée maintenant et non en séance 4.

Aucune donnée n'est nécessaire : les jeux de test sont construits en mémoire.
Étape 2 de la feuille de route — pilote : Adrian, copilote : Oussama.
"""

import io
import sys
import warnings

import pytest

# Les versions récentes de statsmodels émettent des avertissements de
# convergence sur des séries aussi courtes : c'est attendu et sans effet ici.
warnings.simplefilter("ignore")

# Versions minimales exigées par requirements.txt (cf. commentaires du fichier).
PYTHON_MINIMUM = (3, 12)


# Fonction : vérifie que l'interpréteur est assez récent pour requirements.txt
# Input  : aucun (lit sys.version_info)
# Output : aucun ; échoue si Python < 3.12
def test_version_de_python():
    assert sys.version_info >= PYTHON_MINIMUM, (
        f"Python {'.'.join(map(str, sys.version_info[:3]))} détecté, "
        f"mais {'.'.join(map(str, PYTHON_MINIMUM))}+ est exigé par numpy 2.5.5. "
        "Voir la décision D-005 dans docs/decisions.md."
    )


# Fonction : vérifie que les 14 bibliothèques du projet sont installées
# Input  : aucun
# Output : aucun ; échoue en listant les bibliothèques manquantes
def test_bibliotheques_installees():
    import importlib

    attendues = [
        "pandas", "numpy", "pyarrow", "matplotlib", "seaborn", "plotly",
        "mlxtend", "statsmodels", "sklearn", "dash", "jupyterlab", "nbdime",
        "pytest", "yaml",
    ]
    manquantes = []
    for nom in attendues:
        try:
            importlib.import_module(nom)
        except ImportError:
            manquantes.append(nom)
    assert not manquantes, (
        f"Bibliothèques absentes : {', '.join(manquantes)}. "
        "Relancer : pip install -r requirements.txt"
    )


# Fonction : vérifie la lecture d'un CSV au format BAAC 2019+
# Input  : aucun (un extrait CSV représentatif est construit en mémoire)
# Output : aucun ; échoue si le séparateur ';' ou la décimale ',' sont mal gérés
def test_lecture_format_baac_2019():
    import pandas as pd

    # Extrait fidèle au format réel : séparateur ';', tous les champs entre
    # guillemets, coordonnées à virgule décimale, département en texte ('2A').
    extrait = (
        "Num_Acc;jour;mois;an;hrmn;lum;dep;lat;long\n"
        '"202500000001";"5";"05";"2025";"15:05";"1";"59";"50,5573700";"3,0586200"\n'
        '"202500000002";"6";"05";"2025";"23:40";"3";"2A";"41,9192100";"8,7386100"\n'
    )
    df = pd.read_csv(io.StringIO(extrait), sep=";", decimal=",",
                     dtype={"dep": "string"})

    assert df.shape == (2, 9)
    # Si la décimale n'est pas paramétrée, lat vaudrait 505573700 : c'est le
    # piège Q7 de docs/dataset.md.
    assert df["lat"].iloc[0] == pytest.approx(50.55737)
    # '2A' (Corse-du-Sud) ne doit jamais être converti en nombre.
    assert df["dep"].iloc[1] == "2A"


# Fonction : vérifie date, catégories, jointure contrôlée et agrégation
# Input  : aucun
# Output : aucun ; échoue si l'une de ces opérations pandas est indisponible
def test_transformations_pandas():
    import pandas as pd

    usagers = pd.DataFrame({
        "Num_Acc": ["A", "A", "B"],
        "jour": [5, 5, 6], "mois": [5, 5, 5], "an": [2025, 2025, 2025],
        "hrmn": ["15:05", "15:05", "23:40"],
        "grav": [2, 4, 1],          # 2 = tué, 4 = blessé léger, 1 = indemne
    })
    usagers["date"] = pd.to_datetime(
        dict(year=usagers["an"], month=usagers["mois"], day=usagers["jour"])
    )
    usagers["heure"] = usagers["hrmn"].str.slice(0, 2).astype(int)

    accidents = pd.DataFrame({"Num_Acc": ["A", "B"], "dep": ["59", "2A"]})
    # validate='many_to_one' est la garde-fou contre la multiplication de
    # lignes décrite dans docs/dataset.md §3 (piège de l'unité de compte).
    joint = usagers.merge(accidents, on="Num_Acc", how="left",
                          validate="many_to_one")

    assert len(joint) == len(usagers)
    assert joint["heure"].tolist() == [15, 15, 23]
    # 2 personnes impliquées dans le 59, dont 1 tuée.
    par_dep = joint.groupby("dep", observed=True)["grav"].agg(
        personnes="size", tues=lambda s: (s == 2).sum()
    )
    assert par_dep.loc["59", "personnes"] == 2
    assert par_dep.loc["59", "tues"] == 1


# Fonction : vérifie la construction de la série mensuelle utilisée par Q3
# Input  : aucun
# Output : aucun ; échoue si resample('ME') ne produit pas 84 mois
def test_serie_mensuelle_pour_prevision():
    import pandas as pd

    jours = pd.date_range("2019-01-01", "2025-12-31", freq="D")
    serie = pd.Series(range(len(jours)), index=jours)
    mensuel = serie.resample("ME").size()
    # 7 années × 12 mois : c'est la longueur de série du périmètre D-002.
    assert len(mensuel) == 84


# Fonction : vérifie l'aller-retour Parquet en conservant les types
# Input  : tmp_path (dossier temporaire fourni par pytest)
# Output : aucun ; échoue si les dtypes datetime ou category sont perdus
def test_aller_retour_parquet(tmp_path):
    import pandas as pd

    avant = pd.DataFrame({
        "date": pd.to_datetime(["2025-05-05"]),
        "lum": pd.Series(["1"], dtype="category"),
        "lat": [50.55737],
    })
    chemin = tmp_path / "essai.parquet"
    avant.to_parquet(chemin, index=False)
    apres = pd.read_parquet(chemin)

    # C'est tout l'intérêt de Parquet face au CSV : ne pas retyper à chaque fois.
    assert str(apres["lum"].dtype) == "category"
    assert str(apres["date"].dtype).startswith("datetime64")
    assert apres["lat"].iloc[0] == pytest.approx(50.55737)


# Fonction : vérifie que matplotlib et seaborn tracent sans affichage
# Input  : aucun
# Output : aucun ; échoue si le backend non interactif est indisponible
def test_graphiques_statiques():
    import matplotlib
    matplotlib.use("Agg")       # backend sans fenêtre, nécessaire en test
    import matplotlib.pyplot as plt
    import pandas as pd
    import seaborn as sns

    fig, ax = plt.subplots()
    sns.barplot(data=pd.DataFrame({"x": ["a", "b"], "y": [1, 2]}),
                x="x", y="y", ax=ax)
    plt.close(fig)


# Fonction : vérifie les graphiques et la CARTE Plotly dont Q4 a besoin
# Input  : aucun
# Output : aucun ; échoue si aucune fonction de carte n'est disponible
def test_cartes_plotly():
    import pandas as pd
    import plotly.express as px

    points = pd.DataFrame({
        "lat": [48.8566, 43.2965],
        "long": [2.3522, 5.3698],
        "accidents": [3, 5],
    })
    px.bar(points, x="lat", y="accidents").to_html(include_plotlyjs=False)

    # Plotly 7 a SUPPRIMÉ px.scatter_mapbox au profit de px.scatter_map.
    # On accepte les deux pour ne pas casser si l'équipe rétrograde Plotly.
    trace_carte = getattr(px, "scatter_map", None) or getattr(px, "scatter_mapbox", None)
    assert trace_carte is not None, (
        "Aucune fonction de carte dans plotly.express : Q4 et le dashboard "
        "ne pourront pas afficher de carte."
    )
    trace_carte(points, lat="lat", lon="long", size="accidents").to_html(
        include_plotlyjs=False
    )


# Fonction : vérifie la chaîne complète de fouille de motifs (requête Q2)
# Input  : aucun
# Output : aucun ; échoue si support, confiance ou lift sont indisponibles
def test_motifs_frequents():
    import pandas as pd
    from mlxtend.frequent_patterns import apriori, association_rules, fpgrowth
    from mlxtend.preprocessing import TransactionEncoder

    # Transactions jouets au format que Q2 produira : une liste de conditions
    # par accident.
    transactions = [
        ["nuit", "pluie", "mortel"],
        ["nuit", "pluie", "mortel"],
        ["jour", "normale"],
        ["nuit", "pluie"],
        ["nuit", "normale", "mortel"],
    ]
    encodeur = TransactionEncoder()
    matrice = pd.DataFrame(
        encodeur.fit(transactions).transform(transactions),
        columns=encodeur.columns_,
    )

    itemsets = apriori(matrice, min_support=0.3, use_colnames=True)
    assert len(itemsets) > 0
    # FP-Growth doit trouver exactement les mêmes itemsets qu'Apriori.
    assert len(fpgrowth(matrice, min_support=0.3, use_colnames=True)) == len(itemsets)

    regles = association_rules(itemsets, metric="lift", min_threshold=1.0)
    assert {"support", "confidence", "lift"} <= set(regles.columns)


# Fonction : vérifie la chaîne de prévision temporelle (requête Q3)
# Input  : aucun
# Output : aucun ; échoue si SARIMAX ne produit pas 12 mois avec intervalle
def test_prevision_sarima():
    import numpy as np
    import pandas as pd
    from statsmodels.tsa.seasonal import seasonal_decompose
    from statsmodels.tsa.statespace.sarimax import SARIMAX
    from statsmodels.tsa.stattools import acf, adfuller, pacf

    mois = pd.date_range("2019-01-31", periods=84, freq="ME")
    generateur = np.random.default_rng(42)      # graine = config.yaml
    # Série synthétique saisonnière, proche en allure de la série réelle.
    serie = pd.Series(
        4500 + 400 * np.sin(np.arange(84) / 12 * 2 * np.pi)
        + generateur.normal(0, 80, 84),
        index=mois,
    )

    seasonal_decompose(serie, model="additive", period=12)
    # Test de stationnarité. result_object est explicite car statsmodels
    # changera la valeur de retour par défaut (tuple -> ADFullerResult) en
    # 0.16 : à prendre en compte en écrivant Q3.
    adfuller(serie.diff().dropna(), result_object=False)
    acf(serie, nlags=24)
    pacf(serie, nlags=24)

    modele = SARIMAX(serie, order=(1, 0, 1), seasonal_order=(1, 0, 0, 12),
                     enforce_stationarity=False).fit(disp=False)
    prevision = modele.get_forecast(steps=12)   # horizon de config.yaml

    assert len(prevision.predicted_mean) == 12
    assert prevision.conf_int().shape == (12, 2)


# Fonction : vérifie le clustering spatial en distance réelle (requête Q4)
# Input  : aucun
# Output : aucun ; échoue si DBSCAN haversine ne sépare pas deux villes
def test_clustering_spatial_haversine():
    import numpy as np
    from sklearn.cluster import DBSCAN
    from sklearn.metrics import silhouette_score

    points = np.array([
        [48.8566, 2.3522], [48.8570, 2.3525], [48.8568, 2.3519],   # Paris
        [43.2965, 5.3698], [43.2969, 5.3702], [43.2961, 5.3694],   # Marseille
        [50.6292, 3.0573],                                          # isolé
    ])
    # La métrique haversine attend des radians, et eps est un angle :
    # 500 m se convertit en divisant par le rayon de la Terre (6371 km).
    radians = np.radians(points)
    eps = 0.5 / 6371.0

    etiquettes = DBSCAN(eps=eps, min_samples=2, metric="haversine").fit_predict(radians)
    clusters = set(etiquettes) - {-1}

    assert len(clusters) == 2, (
        f"{len(clusters)} cluster(s) au lieu de 2 (Paris et Marseille)"
    )
    assert list(etiquettes).count(-1) == 1      # le point isolé est du bruit
    hors_bruit = etiquettes != -1
    silhouette_score(radians[hors_bruit], etiquettes[hors_bruit], metric="haversine")


# Fonction : vérifie qu'une application Dash se construit avec un callback
# Input  : aucun
# Output : aucun ; échoue si Dash ne peut pas être lancé depuis un notebook
def test_application_dash():
    import inspect

    import pandas as pd
    import plotly.express as px
    from dash import Dash, Input, Output, dcc, html

    app = Dash(__name__)
    # Le sujet exige les noms des membres et le nom du dataset dans le dashboard.
    app.layout = html.Div([
        html.H1("Accidents corporels de la circulation routière — BAAC / ONISR"),
        html.P("Richard · Clément · Adrian · Oussama"),
        dcc.Dropdown(id="annee", options=[{"label": "2025", "value": 2025}],
                     value=2025),
        dcc.Graph(id="graphique"),
    ])

    @app.callback(Output("graphique", "figure"), Input("annee", "value"))
    def _mettre_a_jour(annee):
        return px.bar(pd.DataFrame({"annee": [annee], "accidents": [55093]}),
                      x="annee", y="accidents")

    # Le sujet impose que le dashboard soit lancé depuis le `main` du notebook :
    # app.run doit donc accepter jupyter_mode.
    assert "jupyter_mode" in inspect.signature(app.run).parameters


# Fonction : vérifie que la configuration centrale est lisible et cohérente
# Input  : aucun (remonte au dossier du projet depuis ce fichier)
# Output : aucun ; échoue si config.yaml est absent, illisible ou incohérent
def test_lecture_de_la_configuration():
    import pathlib

    import yaml

    racine = pathlib.Path(__file__).resolve().parent.parent
    chemin = racine / "config" / "config.yaml"
    assert chemin.exists(), f"config.yaml introuvable à {chemin}"

    config = yaml.safe_load(chemin.read_text(encoding="utf-8"))

    assert config["project"]["team"] == [
        "Richard Kuete", "Clément Samson", "Adrian Verdes", "Oussama Khadraoui",
    ]
    assert config["source"]["tables"] == [
        "caracteristiques", "lieux", "vehicules", "usagers"
    ]
    # Le périmètre D-002 doit rester une plage d'années continue.
    annees = config["scope"]["years"]
    assert annees == list(range(annees[0], annees[-1] + 1))
    assert config["analysis"]["forecasting"]["horizon"] == 12


# Fonction : vérifie que les modules déjà écrits s'importent sous ces versions
# Input  : aucun (parcourt les fichiers non vides de src/)
# Output : aucun ; échoue en nommant le module et l'erreur d'import
# Note   : c'est le canari de l'environnement. Une montée de version qui casse
#          le code de l'équipe (par exemple pandas 3) est détectée ici plutôt
#          qu'au milieu d'une séance. Les modules encore vides sont ignorés,
#          donc ce test se renforce tout seul à mesure que src/ se remplit.
#          Il ne teste AUCUN comportement : chaque module garde son propre
#          fichier de tests, piloté par son pilote (cf. docs/repartition.md).
def test_modules_du_projet_importables():
    import importlib
    import pathlib

    racine = pathlib.Path(__file__).resolve().parent.parent
    if str(racine) not in sys.path:
        sys.path.insert(0, str(racine))

    echecs = []
    for fichier in sorted((racine / "src").glob("*.py")):
        if fichier.name == "__init__.py" or fichier.stat().st_size == 0:
            continue
        try:
            importlib.import_module(f"src.{fichier.stem}")
        except Exception as erreur:                 # noqa: BLE001 — on veut tout rapporter
            echecs.append(f"src/{fichier.name} -> {type(erreur).__name__}: {erreur}")

    assert not echecs, "Modules non importables :\n  " + "\n  ".join(echecs)
