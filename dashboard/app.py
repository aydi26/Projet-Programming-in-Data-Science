"""
app.py — Tableau de bord des analyses BAAC (étape 14).

Le dashboard ne recalcule AUCUN résultat : il lit les tables légères que les
modules q1 à q4 écrivent dans data/final/ (D-024), et trace leurs figures avec
src/visualization.py. Le notebook, le dashboard et son export HTML montrent
donc exactement les mêmes chiffres. Pour mettre à jour le dashboard, on relance
le module de la requête (ex. python src/q3_forecasting.py), jamais l'inverse.

Crédits :
- Oussama : structure initiale (un onglet par requête, en-tête équipe et
  dataset, export HTML statique comme preuve de fonctionnement), branche
  oussama_project_tasks ;
- Richard : version branchée sur data/final/, vue d'ensemble, filtres,
  onglet Q4 qui se remplit dès que Q4 écrit ses tables, onglet méthodologie ;
  refonte visuelle du 28/11 (en-tête, onglets, cartes par requête, encadrés,
  tableaux au format français).

Lancer :  python dashboard/app.py
          → écrit l'export HTML (config : paths.dashboard_export), puis sert le
            dashboard sur http://127.0.0.1:8050
Depuis le notebook final :  lancer_dashboard(jupyter_mode="external")
"""

import re
import sys
from html import escape
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.io as pio
from dash import Dash, Input, Output, dash_table, dcc, html
from dash.dash_table.Format import Format, Group, Scheme

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from src.data_loading import load_config
from src.q3_forecasting import ANNEES_HORS_PROFIL
from src.visualization import (
    NOMS_MOIS,
    tracer_balayage_support,
    tracer_classement,
    tracer_clusters_q4,
    tracer_comparaison_erreurs,
    tracer_effets_estimes,
    tracer_prevision,
    tracer_profil_saisonnier,
    tracer_regles_mortalite,
    tracer_totaux_annuels,
    tracer_volume_et_taux,
    tracer_volume_gravite,
)


# =====================================================================
# Paramètres
# =====================================================================

CONFIG = load_config(RACINE / "config" / "config.yaml")
DOSSIER_FINAL = RACINE / CONFIG["paths"]["final"]
CHEMIN_EXPORT = RACINE / CONFIG["paths"]["dashboard_export"]
ASSETS = Path(__file__).resolve().parent / "assets"      # servi par Dash, repris dans l'export

# Tables OBLIGATOIRES, et le module qui les produit (pour un message d'erreur utile)
TABLES = {
    "q1_departements": "src/q1_aggregation.py",
    "q1_tranches_horaires": "src/q1_aggregation.py",
    "q2_regles_mortalite": "src/q2_frequent_patterns.py",
    "q2_balayage_support": "src/q2_frequent_patterns.py",
    "q3_serie_mensuelle": "src/q3_forecasting.py",
    "q3_prevision_2026": "src/q3_forecasting.py",
    "q3_evaluation": "src/q3_forecasting.py",
    "q3_profil_saisonnier": "src/q3_forecasting.py",
    "q3_effets_confinement": "src/q3_forecasting.py",
}
# Q4 est FACULTATIVE ici : tant que src/q4_spatial_clustering.py n'a rien écrit,
# l'onglet Q4 affiche ce qu'il attend au lieu de faire planter le dashboard.
MOTIF_Q4 = "q4_*.csv"

SUPPORT_RETENU = 0.01           # seuil de support de Q2 (D-027)
TOP_DEPARTEMENTS = 20           # valeur par défaut du curseur de Q1
EFFECTIF_MINIMAL = 1000         # accidents minimum pour classer un territoire : sous
                                # ce seuil, quelques accidents mortels de plus font
                                # bondir le taux (975 : 1 mortel sur 19 = 5,3 %)
TOP_REGLES = 16                 # règles affichées par défaut dans Q2
SEUIL_CLUSTER = 100             # accidents minimum pour AFFICHER un cluster de Q4 :
                                # 2 881 des 4 313 clusters ont moins de 10 accidents,
                                # et leurs taux (0 ou 20 à 100 %) écrasent l'échelle de
                                # couleur. Le seuil filtre l'affichage, pas le calcul ;
                                # il reste réglable dans l'onglet (fiche Q4, §10.5).
PORT = 8050

LIBELLES_Q1 = {
    "dep": "Département",
    "nombre_accidents": "Accidents (2019-2025)",
    "nombre_accidents_mortels": "Accidents mortels",
    "part_accidents_pct": "Part des accidents (%)",
    "taux_mortalite_accidents_pct": "Part d'accidents mortels (%)",
    "population": "Population (INSEE 2022)",
    "taux_accidents_pour_100k": "Accidents pour 100 000 hab. (cumul)",
    "taux_annuel_moyen_pour_100k": "Accidents par an pour 100 000 hab.",
}
INDICATEURS_Q1 = ["nombre_accidents", "taux_annuel_moyen_pour_100k", "taux_mortalite_accidents_pct"]
TERRITOIRES = {"tous": "France entière", "metropole": "Métropole", "outre_mer": "Outre-mer"}
METRIQUES_Q3 = ["MAE", "RMSE", "MAPE (%)"]

# Libellés lisibles des métriques de q4_evaluation.csv (affichage seulement)
LIBELLES_EVALUATION_Q4 = {
    "nombre_accidents": "Accidents retenus (métropole, coordonnées fiables)",
    "nombre_accidents_mortels": "dont accidents mortels",
    "taux_mortalite_base_pct": "Mortalité de base (%)",
    "nombre_clusters": "Clusters détectés",
    "nombre_points_bruit": "Accidents classés en bruit",
    "part_bruit_pct": "Part de bruit (%)",
    "silhouette_haversine": "Silhouette (distance haversine)",
    "silhouette_reference_permutation": "Silhouette de référence (étiquettes permutées)",
    "nombre_points_silhouette": "Accidents échantillonnés pour la silhouette",
    "eps_km": "Rayon eps en km (DBSCAN)",
    "min_cluster_size": "Taille minimale d'un cluster (HDBSCAN)",
    "min_samples": "Voisins minimum (min_samples)",
    "random_seed": "Graine aléatoire",
}

# Onglets : Dash impose des styles en ligne (boîtes grises) que seul un style en
# ligne peut remplacer ; le reste de l'apparence est dans assets/style.css.
STYLE_ONGLET = {"border": "none", "borderBottom": "3px solid transparent",
                "flex": "0 0 auto", "width": "auto", "whiteSpace": "nowrap",
                "background": "transparent", "padding": "14px 18px",
                "color": "#5f6b7a", "fontWeight": 600}
STYLE_ONGLET_ACTIF = {**STYLE_ONGLET, "color": "#0f2537",
                      "borderBottom": "3px solid #257de0"}


# =====================================================================
# Chargement et contrôles
# =====================================================================

# Fonction : lire les tables du dashboard dans data/final/
# Input  : dossier (Path) — dossier des tables finales
# Output : dict {nom: DataFrame} — les 9 tables obligatoires, plus "q4" :
#          {nom: DataFrame} des tables q4_*.csv trouvées (vide si Q4 pas encore faite)
# Note   : dep est lu en TEXTE ("2A", "01") ; les mois de Q3 sont convertis en dates.
def charger_tables(dossier=DOSSIER_FINAL):
    dossier = Path(dossier)
    manquantes = [nom for nom in TABLES if not (dossier / f"{nom}.csv").exists()]
    if manquantes:
        modules = sorted({TABLES[nom] for nom in manquantes})
        raise FileNotFoundError(
            f"Tables absentes de {dossier} : {manquantes}. "
            f"Relancer : {', '.join('python ' + module for module in modules)}"
        )
    tables = {
        nom: pd.read_csv(dossier / f"{nom}.csv", dtype={"dep": str})
        for nom in TABLES
    }
    for nom in ["q3_serie_mensuelle", "q3_prevision_2026"]:
        tables[nom]["mois"] = pd.to_datetime(tables[nom]["mois"])
        tables[nom] = tables[nom].set_index("mois")
    tables["q4"] = {
        chemin.stem: pd.read_csv(chemin, dtype={"dep": str})
        for chemin in sorted(dossier.glob(MOTIF_Q4))
    }
    return tables


# Fonction : vérifier que les tables des requêtes racontent la même histoire
# Input  : tables (dict) — sortie de charger_tables
# Output : None — lève ValueError à la première incohérence
# Note   : Q1 (par département, par tranche horaire) et Q3 (série mensuelle) comptent
#          les MÊMES accidents : si leurs totaux divergent, une table est périmée.
def verifier_tables(tables):
    total_dep = int(tables["q1_departements"]["nombre_accidents"].sum())
    total_tranches = int(tables["q1_tranches_horaires"]["nombre_accidents"].sum())
    total_serie = int(tables["q3_serie_mensuelle"]["accidents"].sum())
    if not total_dep == total_tranches == total_serie:
        raise ValueError(
            f"Totaux d'accidents incohérents : {total_dep} (Q1 départements), "
            f"{total_tranches} (Q1 tranches), {total_serie} (Q3 série). "
            "Relancer les modules q1 et q3 sur les mêmes données."
        )
    if (tables["q2_regles_mortalite"]["support"] < SUPPORT_RETENU).any():
        raise ValueError("Une règle de Q2 est sous le seuil de support retenu (D-027).")
    if len(tables["q3_prevision_2026"]) != CONFIG["analysis"]["forecasting"]["horizon"]:
        raise ValueError("La prévision de Q3 ne couvre pas l'horizon de config.yaml.")

    # Q4 (facultative) : la métropole de Q4 ne peut pas compter PLUS d'accidents que
    # celle de Q1 (elle en retire seulement les coordonnées suspectes, D-014), et
    # clusters + bruit doivent redonner tous les accidents retenus.
    mesures = mesures_q4(tables["q4"])
    if mesures is not None and "q4_clusters" in tables["q4"]:
        metropole = int(filtrer_departements(tables["q1_departements"], "metropole")
                        ["nombre_accidents"].sum())
        retenus = int(mesures["nombre_accidents"])
        if not 0.99 * metropole <= retenus <= metropole:
            raise ValueError(
                f"Q4 retient {retenus} accidents pour {metropole} en métropole dans Q1 : "
                "relancer src/q4_spatial_clustering.py sur les mêmes données."
            )
        rattaches = int(tables["q4"]["q4_clusters"]["nombre_accidents"].sum())
        if rattaches + int(mesures["nombre_points_bruit"]) != retenus:
            raise ValueError("Q4 : clusters + bruit ne redonnent pas les accidents retenus.")


# Fonction : lire les mesures de q4_evaluation.csv sous forme de dictionnaire
# Input  : tables_q4 (dict {nom: DataFrame}) — tables["q4"]
# Output : dict {métrique: valeur}, ou None si q4_evaluation.csv est absent
def mesures_q4(tables_q4):
    evaluation = tables_q4.get("q4_evaluation")
    if evaluation is None or not {"métrique", "valeur"}.issubset(evaluation.columns):
        return None
    return dict(zip(evaluation["métrique"], evaluation["valeur"]))


# Fonction : dire quelle méthode a produit les tables Q4
# Input  : mesures (dict) — sortie de mesures_q4
# Output : str — "HDBSCAN" si q4_evaluation.csv porte min_cluster_size, sinon "DBSCAN"
# Note   : convention de src/q4_spatial_clustering.py (option ajoutée le 28/11) :
#          DBSCAN écrit eps_km, HDBSCAN écrit min_cluster_size à sa place.
def methode_q4(mesures):
    return "HDBSCAN" if "min_cluster_size" in mesures else "DBSCAN"


# =====================================================================
# Mise en forme
# =====================================================================

# Fonction : écrire un nombre à la française
# Input  : valeur (float), decimales (int)
# Output : str — "382 721", "5,75"
# Note   : le séparateur des milliers est une espace INSÉCABLE : sinon un nombre
#          peut être coupé en fin de ligne (« 55 » puis « 093 »).
def fr(valeur, decimales=0):
    texte = f"{valeur:,.{decimales}f}"
    return texte.replace(",", "\u00a0").replace(".", ",")


# Fonction : convertir le petit sous-ensemble de Markdown utilisé ici en HTML
# Input  : texte (str) — paragraphes séparés par une ligne vide ; listes "- " ;
#              **gras** et `code`
# Output : str — HTML échappé, pour l'export statique (Dash, lui, lit le Markdown)
def markdown_vers_html(texte):
    morceaux = []
    for paragraphe in texte.strip().split("\n\n"):
        lignes = [escape(ligne.strip()) for ligne in paragraphe.strip().splitlines()]
        lignes = [re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", ligne) for ligne in lignes]
        lignes = [re.sub(r"`(.+?)`", r"<code>\1</code>", ligne) for ligne in lignes]
        lignes = [re.sub(r"(?<![*\w])\*([^*\n]+?)\*(?!\*)", r"<em>\1</em>", ligne)
                  for ligne in lignes]
        if all(ligne.startswith("- ") for ligne in lignes):
            items = "".join(f"<li>{ligne[2:]}</li>" for ligne in lignes)
            morceaux.append(f"<ul>{items}</ul>")
        else:
            morceaux.append(f"<p>{' '.join(lignes)}</p>")
    return "".join(morceaux)


# Fonction : préparer les colonnes d'une DataTable, nombres au format français
# Input  : table (DataFrame) ; decimales (dict | None) — {colonne: décimales}
# Output : list[dict] — colonnes Dash ; les colonnes numériques restent triables
#          comme des nombres, mais s'affichent « 2 113 705 » et « 5,75 »
# Note   : une colonne dont toutes les valeurs sont entières s'affiche sans
#          décimale (population, effectifs) ; les autres avec 2 décimales.
def colonnes_table(table, decimales=None):
    colonnes = []
    for colonne in table.columns:
        serie = table[colonne]
        if not pd.api.types.is_numeric_dtype(serie) or pd.api.types.is_bool_dtype(serie):
            colonnes.append({"name": colonne, "id": colonne})
            continue
        valeurs = serie.dropna()
        entiere = valeurs.empty or bool((valeurs == valeurs.round()).all())
        precision = (decimales or {}).get(colonne, 0 if entiere else 2)
        format_fr = Format(precision=precision, scheme=Scheme.fixed, group=Group.yes,
                           groups=3, group_delimiter=" ", decimal_delimiter=",")
        colonnes.append({"name": colonne, "id": colonne, "type": "numeric",
                         "format": format_fr})
    return colonnes


# Fonction : écrire une table en HTML, nombres au format français
# Input  : table (DataFrame) ; lignes (int) — nombre maximal de lignes affichées
# Output : str — tableau HTML (export statique)
def table_vers_html(table, lignes=25):
    extrait = table.head(lignes).copy()
    for colonne in extrait.columns:
        serie = extrait[colonne]
        if pd.api.types.is_numeric_dtype(serie) and not pd.api.types.is_bool_dtype(serie):
            valeurs = serie.dropna()
            entiere = valeurs.empty or bool((valeurs == valeurs.round()).all())
            extrait[colonne] = [
                "—" if pd.isna(valeur) else fr(valeur, 0 if entiere else 2) for valeur in serie
            ]
    return extrait.to_html(index=False, classes="table", border=0, na_rep="—")


# Un onglet est une liste de BLOCS, rendus deux fois : en composants Dash pour
# l'application, en HTML pour l'export. Écrire le contenu une seule fois garantit
# que la preuve de fonctionnement montre bien ce que montre le dashboard.
#   ("titre", str) · ("texte", markdown[, id])
#   ("cartes", [(valeur, libellé[, ton])]) — ton : "volume", "gravite" ou "neutre"
#   ("accroche", titre, markdown) — bandeau du message central
#   ("requetes", [dict]) — une carte par requête : etiquette, question, valeur,
#       legende, phrase (markdown), ton
#   ("encadre", markdown, genre) — genre : "lecture" ou "limite"
#   ("figure", Figure, id | None) · ("table", DataFrame, id | None)
#   ("controles", [composants Dash]) — application seulement


# Fonction : rendre un bloc en composant Dash
# Input  : bloc (tuple) — cf. format ci-dessus
# Output : composant Dash
def bloc_vers_dash(bloc):
    genre = bloc[0]
    if genre == "titre":
        return html.H3(bloc[1])
    if genre == "texte":
        if len(bloc) > 2 and bloc[2]:              # texte mis à jour par un filtre
            return dcc.Markdown(bloc[1], className="texte", id=bloc[2])
        return dcc.Markdown(bloc[1], className="texte")
    if genre == "accroche":
        return html.Div([html.P("Le fil rouge", className="accroche-surtitre"),
                         html.H2(bloc[1]), dcc.Markdown(bloc[2])], className="accroche")
    if genre == "encadre":
        return dcc.Markdown(bloc[1], className=f"texte encadre encadre-{bloc[2]}")
    if genre == "cartes":
        return html.Div(
            [html.Div([html.Div(carte[0], className="valeur"),
                       html.Div(carte[1], className="libelle")],
                      className=f"carte ton-{carte[2] if len(carte) > 2 else 'neutre'}")
             for carte in bloc[1]],
            className="cartes",
        )
    if genre == "requetes":
        return html.Div(
            [html.Div([html.Div(r["etiquette"], className="requete-etiquette"),
                       html.Div(r["question"], className="requete-question"),
                       html.Div(r["valeur"], className=f"requete-valeur ton-{r['ton']}"),
                       html.Div(r["legende"], className="requete-legende"),
                       dcc.Markdown(r["phrase"], className="requete-phrase")],
                      className="requete")
             for r in bloc[1]],
            className="requetes",
        )
    if genre == "figure":
        proprietes = {"figure": bloc[1], "config": {"displaylogo": False}}
        if bloc[2]:
            proprietes["id"] = bloc[2]
        return html.Div(dcc.Graph(**proprietes), className="figure")
    if genre == "table":
        table = bloc[1]
        proprietes = {
            "data": table.to_dict("records"),
            "columns": colonnes_table(table),
            "page_size": 12,
            "sort_action": "native",
            "filter_action": "native",
            "style_as_list_view": True,
            "style_table": {"overflowX": "auto"},
            "style_cell": {"textAlign": "left", "padding": "8px 10px",
                           "fontFamily": "inherit", "fontSize": "13px",
                           "color": "#1f2933", "border": "none",
                           "borderBottom": "1px solid #e8ebf0"},
            "style_header": {"fontWeight": 600, "backgroundColor": "#f1f4f8",
                             "color": "#5f6b7a", "border": "none"},
            "style_filter": {"backgroundColor": "#fbfcfd"},
            "style_data_conditional": [
                {"if": {"row_index": "odd"}, "backgroundColor": "#fafbfc"}],
        }
        if bloc[2]:
            proprietes["id"] = bloc[2]
        return html.Div(dash_table.DataTable(**proprietes), className="table-conteneur")
    if genre == "controles":
        return html.Div(bloc[1], className="controles")
    raise ValueError(f"Bloc inconnu : {genre!r}")


# Fonction : rendre un bloc en HTML statique
# Input  : bloc (tuple), plotly_inclus (list[bool]) — drapeau partagé : la
#              bibliothèque Plotly n'est intégrée qu'une fois, avec la 1re figure
# Output : str — fragment HTML ("" pour les contrôles, inutiles hors application)
def bloc_vers_html(bloc, plotly_inclus):
    genre = bloc[0]
    if genre == "titre":
        return f"<h3>{escape(bloc[1])}</h3>"
    if genre == "texte":
        return f'<div class="texte">{markdown_vers_html(bloc[1])}</div>'
    if genre == "accroche":
        return ('<div class="accroche"><p class="accroche-surtitre">Le fil rouge</p>'
                f"<h2>{escape(bloc[1])}</h2>{markdown_vers_html(bloc[2])}</div>")
    if genre == "encadre":
        return f'<div class="texte encadre encadre-{bloc[2]}">{markdown_vers_html(bloc[1])}</div>'
    if genre == "cartes":
        cartes = "".join(
            f'<div class="carte ton-{carte[2] if len(carte) > 2 else "neutre"}">'
            f'<div class="valeur">{escape(carte[0])}</div>'
            f'<div class="libelle">{escape(carte[1])}</div></div>'
            for carte in bloc[1]
        )
        return f'<div class="cartes">{cartes}</div>'
    if genre == "requetes":
        cartes = "".join(
            '<div class="requete">'
            f'<div class="requete-etiquette">{escape(r["etiquette"])}</div>'
            f'<div class="requete-question">{escape(r["question"])}</div>'
            f'<div class="requete-valeur ton-{r["ton"]}">{escape(r["valeur"])}</div>'
            f'<div class="requete-legende">{escape(r["legende"])}</div>'
            f'<div class="requete-phrase">{markdown_vers_html(r["phrase"])}</div></div>'
            for r in bloc[1]
        )
        return f'<div class="requetes">{cartes}</div>'
    if genre == "figure":
        # Plotly intégré au fichier, pas chargé depuis un CDN : la preuve doit
        # s'ouvrir hors ligne, sur la machine du correcteur.
        fragment = pio.to_html(bloc[1], full_html=False,
                               include_plotlyjs=not plotly_inclus[0],
                               config={"displaylogo": False})
        plotly_inclus[0] = True
        return f'<div class="figure">{fragment}</div>'
    if genre == "table":
        return f'<div class="table-conteneur">{table_vers_html(bloc[1])}</div>'
    if genre == "controles":
        return ""
    raise ValueError(f"Bloc inconnu : {genre!r}")


# =====================================================================
# Vue d'ensemble
# =====================================================================

# Fonction : calculer les chiffres clés affichés en tête du dashboard
# Input  : tables (dict) — sortie de charger_tables
# Output : dict — accidents, mortels, taux de base (%), territoires, années,
#          prévision 2026, observé 2025, règles aggravantes
def chiffres_cles(tables):
    departements = tables["q1_departements"]
    serie = tables["q3_serie_mensuelle"]["accidents"]
    regles = tables["q2_regles_mortalite"]
    accidents = int(departements["nombre_accidents"].sum())
    mortels = int(departements["nombre_accidents_mortels"].sum())
    annees = sorted(serie.index.year.unique())
    return {
        "accidents": accidents,
        "mortels": mortels,
        "taux_base": 100 * mortels / accidents,
        "territoires": len(departements),
        "annees": annees,
        "observe_derniere_annee": int(serie[serie.index.year == annees[-1]].sum()),
        "prevision": float(tables["q3_prevision_2026"]["prevision"].sum()),
        "regles_aggravantes": int((regles["lift"] > 1).sum()),
        "regles": len(regles),
    }


# Grandes villes de métropole (centre-ville, en degrés) pour nommer un cluster
VILLES = {
    "Paris": (48.853, 2.349), "Lyon": (45.764, 4.836), "Marseille": (43.296, 5.370),
    "Toulouse": (43.605, 1.444), "Nice": (43.710, 7.262), "Nantes": (47.218, -1.554),
    "Montpellier": (43.611, 3.877), "Strasbourg": (48.573, 7.752),
    "Bordeaux": (44.838, -0.579), "Lille": (50.629, 3.057),
}


# Fonction : situer le centre d'un cluster en mots
# Input  : lat, long (float) — centre du cluster, en degrés
# Output : str — « autour de Lyon » si le centre est à moins de 25 km d'une des
#          grandes villes de VILLES, sinon les coordonnées : la phrase reste vraie
#          si les paramètres de Q4 changent après la séance
# Note   : distance approchée sur un plan local (1° de latitude ≈ 111 km), assez
#          précise à cette échelle ; un simple carré en degrés étiquetait à tort
#          « autour de Lille » un cluster situé près de Valenciennes.
def situer(lat, long):
    for ville, (lat_ville, long_ville) in VILLES.items():
        nord_sud = 111.0 * (lat - lat_ville)
        est_ouest = 111.0 * np.cos(np.radians(lat_ville)) * (long - long_ville)
        if np.hypot(nord_sud, est_ouest) < 25:
            return f"autour de {ville}"
    return f"centré en ({fr(lat, 2)} ; {fr(long, 2)})"


# Fonction : rendre une règle de Q2 lisible
# Input  : circonstances (str) — ex. "Zone=Hors agglomération + Luminosité=Nuit"
# Output : str — ex. "Zone : Hors agglomération · Luminosité : Nuit"
# Note   : affichage seulement ; les filtres travaillent sur le texte d'origine.
def lisible(circonstances):
    return circonstances.replace("=", " : ").replace(" + ", " · ")


# Fonction : résumer Q4 en une phrase pour la vue d'ensemble
# Input  : tables_q4 (dict) — tables["q4"], éventuellement vide
# Output : str — phrase en Markdown
def phrase_q4(tables_q4):
    mesures = mesures_q4(tables_q4)
    if mesures is None or "q4_clusters" not in tables_q4:
        return "Clustering spatial DBSCAN : résultats en attente (onglet Q4)."
    clusters = tables_q4["q4_clusters"]
    plus_grand = clusters.loc[clusters["nombre_accidents"].idxmax()]
    gros = clusters.loc[clusters["nombre_accidents"] >= SEUIL_CLUSTER]
    au_dessus = int((gros["taux_mortalite_accidents_pct"] > mesures["taux_mortalite_base_pct"]).sum())
    silhouette = mesures["silhouette_haversine"]
    seulement = " seulement" if plus_grand["taux_mortalite_accidents_pct"] < mesures["taux_mortalite_base_pct"] else ""
    return (
        f"{methode_q4(mesures)} trouve {fr(mesures['nombre_clusters'])} clusters ; le plus grand, "
        f"{situer(plus_grand['lat'], plus_grand['long'])}, réunit "
        f"{fr(plus_grand['nombre_accidents'])} accidents, dont "
        f"{fr(plus_grand['taux_mortalite_accidents_pct'], 2)} %{seulement} sont mortels. "
        f"{au_dessus} des {len(gros)} clusters d'au moins {SEUIL_CLUSTER} accidents "
        f"dépassent la mortalité de base. {lire_silhouette(silhouette)} (silhouette "
        f"{fr(silhouette, 3)})."
    )


# Fonction : traduire une silhouette en mots
# Input  : silhouette (float) — entre −1 et 1
# Output : str — « Clusters peu séparés », « assez séparés » ou « nettement séparés »
# Note   : seuils usuels de Kaufman et Rousseeuw (1990) : ≤ 0,25 pas de structure
#          substantielle, 0,26 à 0,50 structure faible, > 0,50 structure raisonnable.
def lire_silhouette(silhouette):
    if silhouette <= 0.25:
        return "Clusters peu séparés"
    if silhouette <= 0.50:
        return "Clusters assez séparés"
    return "Clusters nettement séparés"


# Fonction : construire l'onglet « Vue d'ensemble »
# Input  : tables (dict)
# Output : list[bloc] — le message central, les chiffres clés, une carte par
#          requête et l'évolution annuelle ; tous les chiffres viennent des tables
def blocs_vue_ensemble(tables):
    c = chiffres_cles(tables)
    q1 = tables["q1_departements"]
    plus_accidents = q1.loc[q1["nombre_accidents"].idxmax()]
    tranches = tables["q1_tranches_horaires"]
    plus_grave = tranches.loc[tranches["taux_mortalite_accidents_pct"].idxmax()]
    regles = tables["q2_regles_mortalite"]
    regle = regles.sort_values("lift").iloc[-1]
    prevision = tables["q3_prevision_2026"]["prevision"]
    annee_prevue = prevision.index.year[0]
    evolution = 100 * (c["prevision"] / c["observe_derniere_annee"] - 1)
    tranche = plus_grave["tranche_horaire"].split(" (")[0].lower()

    mesures = mesures_q4(tables["q4"])
    if mesures is not None and "q4_clusters" in tables["q4"]:
        carte_q4 = {"valeur": fr(mesures["nombre_clusters"]),
                    "legende": f"zones de concentration des accidents ({methode_q4(mesures)})"}
    else:
        carte_q4 = {"valeur": "—", "legende": "clustering en attente"}

    requetes = [
        {"etiquette": "Q1 · Agrégation", "question": "Où et quand ?", "ton": "gravite",
         "valeur": fr(plus_grave["taux_mortalite_accidents_pct"], 2) + " %",
         "legende": f"des accidents de la tranche « {tranche} » sont mortels",
         "phrase": (f"La {tranche} ne réunit que "
                    f"{fr(plus_grave['part_accidents_pct'], 1)} % des accidents. Le "
                    f"département {plus_accidents['dep']} en compte le plus "
                    f"({fr(plus_accidents['nombre_accidents'])}), mais "
                    f"{fr(plus_accidents['taux_mortalite_accidents_pct'], 2)} % seulement "
                    "sont mortels.")},
        {"etiquette": "Q2 · Motifs fréquents", "question": "Quelles circonstances ?",
         "ton": "gravite", "valeur": "× " + fr(regle["lift"], 2),
         "legende": "risque de base multiplié par la combinaison la plus aggravante",
         "phrase": (f"« {lisible(regle['circonstances'])} » : "
                    f"{fr(100 * regle['confidence'], 1)} % de ces accidents sont mortels. "
                    f"{c['regles_aggravantes']} règles sur {c['regles']} aggravent le risque.")},
        {"etiquette": "Q3 · Prévision", "question": "Combien en " + str(annee_prevue) + " ?",
         "ton": "volume", "valeur": fr(c["prevision"]),
         "legende": f"accidents corporels prévus en {annee_prevue} (SARIMA)",
         "phrase": (f"Soit {fr(evolution, 1).replace('-', '−')} % par rapport à {c['annees'][-1]} "
                    f"({fr(c['observe_derniere_annee'])}). Mois le plus chargé : "
                    f"{NOMS_MOIS[prevision.idxmax().month].lower()} "
                    f"({fr(prevision.max())} accidents).")},
        {"etiquette": "Q4 · Clustering spatial", "question": "Quelles zones ?",
         "ton": "volume", **carte_q4, "phrase": phrase_q4(tables["q4"])},
    ]
    return [
        ("accroche", "Le volume n'est pas la gravité",
         f"Là où les accidents sont les plus nombreux, ils sont souvent les **moins** "
         f"mortels. Le département {plus_accidents['dep']} compte le plus d'accidents, "
         f"mais {fr(plus_accidents['taux_mortalite_accidents_pct'], 2)} % seulement sont "
         f"mortels ; la {tranche} ne pèse que {fr(plus_grave['part_accidents_pct'], 1)} % "
         f"des accidents, mais {fr(plus_grave['taux_mortalite_accidents_pct'], 2)} % y sont "
         "mortels. Les quatre requêtes le montrent, chacune sous un angle différent."),
        ("cartes", [
            (fr(c["accidents"]), f"accidents corporels, {c['annees'][0]}-{c['annees'][-1]}",
             "volume"),
            (fr(c["mortels"]), "accidents mortels (au moins un tué à 30 jours)", "gravite"),
            (fr(c["taux_base"], 2) + " %", "des accidents sont mortels : le risque de base",
             "gravite"),
            (str(c["territoires"]), "départements et territoires d'outre-mer", "neutre"),
        ]),
        ("titre", "Les quatre requêtes, en un chiffre chacune"),
        ("requetes", requetes),
        ("figure",
         tracer_totaux_annuels(
             tables["q3_serie_mensuelle"]["accidents"],
             "Accidents corporels par année (en gris : années des confinements)",
             annees_marquees=ANNEES_HORS_PROFIL,
         ),
         None),
        ("texte",
         "**Unité de compte : l'accident.** Un accident est *mortel* si au moins un "
         "usager est tué sur le coup ou dans les 30 jours. Les quatre requêtes partent de "
         "la même table nettoyée : leurs totaux sont vérifiés égaux à chaque lancement du "
         "dashboard."),
    ]


# =====================================================================
# Q1 — Agrégation
# =====================================================================

# Fonction : sélectionner les territoires affichés dans Q1
# Input  : departements (DataFrame) — q1_departements.csv
#          territoire (str) — "tous", "metropole" ou "outre_mer"
#          effectif_minimal (int) — accidents minimum pour garder un territoire
# Output : DataFrame — lignes retenues, même colonnes
# Note   : métropole = codes à 2 caractères (01 à 95, 2A, 2B) ; outre-mer = 3 caractères.
def filtrer_departements(departements, territoire="tous", effectif_minimal=0):
    if territoire not in TERRITOIRES:
        raise ValueError(f"Territoire inconnu : {territoire!r}")
    longueur = departements["dep"].str.len()
    garder = departements["nombre_accidents"] >= effectif_minimal
    if territoire == "metropole":
        garder &= longueur == 2
    elif territoire == "outre_mer":
        garder &= longueur == 3
    return departements.loc[garder]


# Fonction : produire les figures et la table de Q1 pour un réglage des filtres
# Input  : tables (dict), indicateur (str) — une colonne de INDICATEURS_Q1
#          territoire (str), top_n (int), effectif_minimal (int)
# Output : (Figure classement, Figure volume × gravité, DataFrame table lisible)
def vues_q1(tables, indicateur="nombre_accidents", territoire="tous",
            top_n=TOP_DEPARTEMENTS, effectif_minimal=EFFECTIF_MINIMAL):
    if indicateur not in INDICATEURS_Q1:
        raise ValueError(f"Indicateur inconnu : {indicateur!r}")
    selection = filtrer_departements(tables["q1_departements"], territoire, effectif_minimal)
    if selection.empty:
        raise ValueError("Aucun territoire ne passe les filtres.")
    nom = TERRITOIRES[territoire]
    couleur = None if indicateur == "taux_mortalite_accidents_pct" else "taux_mortalite_accidents_pct"
    classement = tracer_classement(
        selection, "dep", indicateur,
        f"Top {min(top_n, len(selection))} — {LIBELLES_Q1[indicateur]} ({nom})",
        top_n=top_n, couleur=couleur, libelles=LIBELLES_Q1,
    )
    c = chiffres_cles(tables)
    dispersion = tracer_volume_gravite(
        selection, "dep", "nombre_accidents", "taux_mortalite_accidents_pct",
        f"Volume et gravité : chaque point est un territoire ({nom})",
        reference=c["taux_base"], libelles=LIBELLES_Q1,
    )
    table = (selection.sort_values(indicateur, ascending=False)
             .round(2).rename(columns=LIBELLES_Q1))
    return classement, dispersion, table


# Fonction : construire l'onglet Q1
# Input  : tables (dict)
# Output : list[bloc]
def blocs_q1(tables):
    classement, dispersion, table = vues_q1(tables)
    tranches = tables["q1_tranches_horaires"]
    sans_population = tables["q1_departements"]["population"].isna().sum()
    controles = [
        html.Label(["Indicateur", dcc.Dropdown(
            id="q1-indicateur", value="nombre_accidents", clearable=False,
            options=[{"label": LIBELLES_Q1[col], "value": col} for col in INDICATEURS_Q1])]),
        html.Label(["Territoire", dcc.RadioItems(
            id="q1-territoire", value="tous", inline=True,
            options=[{"label": nom, "value": cle} for cle, nom in TERRITOIRES.items()])]),
        html.Label(["Nombre de territoires classés", dcc.Slider(
            id="q1-top", min=5, max=40, step=5, value=TOP_DEPARTEMENTS)]),
        html.Label(["Accidents minimum par territoire", dcc.Slider(
            id="q1-minimum", min=0, max=5000, step=500, value=EFFECTIF_MINIMAL)]),
    ]
    return [
        ("texte",
         "**Question.** Comment les accidents se répartissent-ils entre départements "
         "et heures de la journée, et le volume dit-il quelque chose du risque ?\n\n"
         "**Indicateurs** (agrégation `groupby` des accidents, `src/q1_aggregation.py`) :\n\n"
         "- **Accidents** : nombre d'accidents corporels sur 2019-2025 ;\n"
         "- **Accidents par an pour 100 000 habitants** : cumul ÷ population INSEE 2022 "
         f"× 100 000 ÷ 7 ans. C'est le seul indicateur comparable entre territoires de "
         f"tailles différentes ({sans_population} territoires sans population INSEE n'ont pas "
         "de taux : Mayotte et les collectivités d'outre-mer) ;\n"
         "- **Part d'accidents mortels** : accidents mortels ÷ accidents. Elle mesure "
         "la **gravité**, pas la fréquence."),
        ("controles", controles),
        ("figure", classement, "q1-classement"),
        ("figure", dispersion, "q1-dispersion"),
        ("encadre",
         "**Lecture.** Le nuage croise les deux axes : les territoires qui ont le plus "
         "d'accidents (à droite) sont surtout urbains, avec des chocs à faible vitesse, "
         "donc **moins souvent mortels** (en bas). Un classement en volume ne se lit "
         "donc jamais comme un classement du danger.", "lecture"),
        ("figure",
         tracer_volume_et_taux(tranches, "tranche_horaire", "nombre_accidents",
                               "taux_mortalite_accidents_pct",
                               "Par tranche horaire : le volume (en haut) et la gravité (en bas)"),
         None),
        ("encadre",
         f"La **nuit** ne concentre que {fr(tranches.iloc[0]['part_accidents_pct'], 1)} % "
         f"des accidents, mais {fr(tranches.iloc[0]['taux_mortalite_accidents_pct'], 2)} % "
         "d'entre eux sont mortels, soit le niveau le plus élevé de la journée. "
         "Tranches définies en D-021.", "lecture"),
        ("titre", "Table par territoire (triable, filtrable)"),
        ("table", table, "q1-table"),
    ]


# =====================================================================
# Q2 — Motifs fréquents
# =====================================================================

# Fonction : lister les familles de circonstances présentes dans les règles
# Input  : regles (DataFrame) — q2_regles_mortalite.csv
# Output : list[str] — ex. ["Chaussée", "Collision", ...], triée
def familles_circonstances(regles):
    items = regles["circonstances"].str.split(" + ", regex=False).explode()
    return sorted(items.str.split("=", n=1).str[0].unique())


# Fonction : filtrer les règles de Q2
# Input  : regles (DataFrame), lift_min, lift_max (float)
#          familles (list[str] | None) — garder les règles qui contiennent AU
#              MOINS une de ces familles (None ou [] : toutes)
#          recherche (str) — texte cherché dans les circonstances, sans casse
# Output : DataFrame — règles retenues
def filtrer_regles(regles, lift_min=0.0, lift_max=float("inf"), familles=None, recherche=""):
    garder = regles["lift"].between(lift_min, lift_max)
    if familles:
        motif = "|".join(re.escape(famille) + "=" for famille in familles)
        garder &= regles["circonstances"].str.contains(motif, regex=True)
    if recherche:
        garder &= regles["circonstances"].str.contains(recherche, case=False, regex=False)
    return regles.loc[garder]


# Fonction : produire la figure, la table et le résumé de Q2 pour un réglage
# Input  : tables (dict), lift_min, lift_max (float), familles (list | None),
#          recherche (str), top_n (int)
# Output : (Figure | None, DataFrame table lisible, str résumé en Markdown)
def vues_q2(tables, lift_min=0.0, lift_max=float("inf"), familles=None,
            recherche="", top_n=TOP_REGLES):
    regles = filtrer_regles(tables["q2_regles_mortalite"], lift_min, lift_max, familles, recherche)
    if regles.empty:
        return None, pd.DataFrame(), "**Aucune règle** ne correspond à ces filtres."
    regles = regles.assign(circonstances=regles["circonstances"].map(lisible))
    figure = tracer_regles_mortalite(
        regles, f"Règles vers « accident mortel » ({len(regles)} retenues, extrêmes affichés)",
        top_n=max(2, top_n),
    )
    table = regles.sort_values("lift", ascending=False).assign(
        confiance_pct=lambda r: 100 * r["confidence"],
        support_pct=lambda r: 100 * r["support"],
    )[["circonstances", "accidents_concernes", "accidents_mortels",
       "confiance_pct", "lift", "support_pct"]].round(3).rename(columns={
        "circonstances": "Circonstances",
        "accidents_concernes": "Accidents concernés",
        "accidents_mortels": "dont mortels",
        "confiance_pct": "Part mortelle (%)",
        "lift": "Lift",
        "support_pct": "Support (%)",
    })
    aggravantes = int((regles["lift"] > 1).sum())
    resume = (f"**{len(regles)} règles** retenues : {aggravantes} aggravantes (lift > 1), "
              f"{len(regles) - aggravantes} qui n'aggravent pas (lift ≤ 1).")
    return figure, table, resume


# Fonction : construire l'onglet Q2
# Input  : tables (dict)
# Output : list[bloc]
def blocs_q2(tables):
    regles = tables["q2_regles_mortalite"]
    figure, table, resume = vues_q2(tables)
    c = chiffres_cles(tables)
    borne_min = float(regles["lift"].min()) // 0.1 / 10
    borne_max = -(-float(regles["lift"].max()) // 0.1) / 10
    controles = [
        html.Label(["Lift", dcc.RangeSlider(
            id="q2-lift", min=borne_min, max=borne_max, step=0.1,
            value=[borne_min, borne_max], tooltip={"placement": "bottom"})]),
        html.Label(["Familles de circonstances (au moins une)", dcc.Dropdown(
            id="q2-familles", multi=True, placeholder="Toutes",
            options=familles_circonstances(regles))]),
        html.Label(["Rechercher dans les circonstances", dcc.Input(
            id="q2-recherche", type="text", placeholder="ex. Nuit, Mouillée", debounce=True)]),
        html.Label(["Règles affichées dans le graphique", dcc.Slider(
            id="q2-top", min=4, max=30, step=2, value=TOP_REGLES)]),
    ]
    return [
        ("texte",
         "**Question.** Quelles combinaisons de circonstances sont associées à un "
         "accident plus souvent mortel que la moyenne ?\n\n"
         "**Méthode.** FP-Growth sur les 382 721 accidents, chaque accident étant un "
         "panier de circonstances (8 familles, D-025) ; on ne garde que les règles "
         "« circonstances ⇒ accident mortel » (D-026).\n\n"
         "**Indicateurs** :\n\n"
         "- **Support** : part de TOUS les accidents qui réunissent les circonstances ET "
         f"sont mortels (seuil {fr(SUPPORT_RETENU, 2)}, D-027) ;\n"
         "- **Confiance (part mortelle)** : parmi les accidents qui réunissent ces "
         "circonstances, part de mortels ;\n"
         f"- **Lift** : confiance ÷ risque de base ({fr(c['taux_base'], 2)} %). "
         "Un lift de 2 signifie : deux fois plus souvent mortel que la moyenne. "
         "C'est une **association**, pas une cause."),
        ("controles", controles),
        ("texte", resume, "q2-resume"),
        ("figure", figure, "q2-regles"),
        ("titre", "Pourquoi un support de 0,01 ?"),
        ("figure",
         tracer_balayage_support(tables["q2_balayage_support"],
                                 "Règles vers la mortalité selon le seuil de support",
                                 support_retenu=SUPPORT_RETENU),
         None),
        ("encadre",
         "À 0,05, aucune règle n'atteint la mortalité : elle est trop rare (5,75 %). "
         "À 0,01, chaque règle repose encore sur **au moins 3 827 accidents mortels** ; "
         "plus bas, les règles se multiplient sur des effectifs de plus en plus faibles.",
         "lecture"),
        ("titre", "Toutes les règles retenues (triables, filtrables)"),
        ("table", table, "q2-table"),
    ]


# =====================================================================
# Q3 — Prévision
# =====================================================================

# Fonction : produire la figure de prévision de Q3 pour une fenêtre d'affichage
# Input  : tables (dict), depuis (int | None) — première année affichée
# Output : Figure
def vue_prevision(tables, depuis=None):
    serie = tables["q3_serie_mensuelle"]["accidents"]
    if depuis is not None:
        serie = serie[serie.index.year >= depuis]
    prevision = tables["q3_prevision_2026"]
    return tracer_prevision(
        serie, prevision,
        f"Accidents par mois et prévision {prevision.index.year[0]} (intervalle à 95 %)",
    )


# Fonction : produire la comparaison d'erreurs de Q3 pour une métrique
# Input  : tables (dict), metrique (str) — une valeur de METRIQUES_Q3
# Output : Figure
def vue_erreurs(tables, metrique="MAE"):
    if metrique not in METRIQUES_Q3:
        raise ValueError(f"Métrique inconnue : {metrique!r}")
    return tracer_comparaison_erreurs(
        tables["q3_evaluation"], metrique,
        f"{metrique} : modèle retenu contre la prévision naïve saisonnière",
    )


# Fonction : construire l'onglet Q3
# Input  : tables (dict)
# Output : list[bloc]
def blocs_q3(tables):
    evaluation = tables["q3_evaluation"]
    modele = evaluation["modèle"].iloc[0]
    derniere = str(chiffres_cles(tables)["annees"][-1])
    test = evaluation.loc[evaluation["période"].astype(str) == derniere].set_index("modèle")
    naif = [nom for nom in test.index if nom != modele][0]
    couverture = test.loc[modele, "couverture 95 % (%)"]
    c = chiffres_cles(tables)
    annee_prevue = tables["q3_prevision_2026"].index.year[0]
    controles = [
        html.Label(["Fenêtre affichée", dcc.RadioItems(
            id="q3-fenetre", value="tout", inline=True,
            options=[{"label": "Depuis 2019", "value": "tout"},
                     {"label": "3 dernières années", "value": "recent"}])]),
        html.Label(["Métrique d'erreur", dcc.RadioItems(
            id="q3-metrique", value="MAE", inline=True,
            options=METRIQUES_Q3)]),
    ]
    return [
        ("texte",
         "**Question.** Combien d'accidents corporels attendre chaque mois l'an prochain ?\n\n"
         f"**Modèle.** {modele} sur la série mensuelle France entière, avec 4 indicatrices "
         "pour les mois de confinement (D-028). Choisi par AIC parmi les 36 modèles de la "
         "grille qui sont valides : convergés, sans coefficient à la frontière, résidus "
         "sans autocorrélation (Ljung-Box) (D-029)."),
        ("cartes", [
            (fr(c["prevision"]), f"accidents prévus en {annee_prevue}", "volume"),
            (fr(test.loc[modele, "MAE"]), f"accidents d'erreur moyenne par mois en {derniere} (MAE)",
             "neutre"),
            (fr(test.loc[naif, "MAE"]), f"MAE de la prévision naïve en {derniere}", "neutre"),
            (fr(couverture) + " %", "des mois testés dans l'intervalle à 95 %", "neutre"),
        ]),
        ("controles", controles),
        ("figure", vue_prevision(tables), "q3-prevision"),
        ("texte",
         "**Évaluation.** Chaque année est prévue avec les seules années antérieures : "
         "2023 et 2024 servent de validation, puis le modèle est testé une seule fois sur "
         f"{derniere}, seule année entièrement hors de l'échantillon qui a servi à le "
         "choisir. La référence est la **prévision naïve saisonnière** (même mois de "
         "l'année précédente) : SARIMA n'est retenu que s'il la bat sur les deux critères "
         "(D-030).\n\n"
         "- **MAE** : erreur moyenne en accidents par mois ;\n"
         "- **RMSE** : idem, mais pénalise davantage les grosses erreurs ;\n"
         "- **MAPE** : erreur moyenne en % du réel ;\n"
         "- **Couverture** : part des mois réels tombés dans l'intervalle à 95 %."),
        ("figure", vue_erreurs(tables), "q3-erreurs"),
        ("encadre",
         f"**Limite.** La couverture de {fr(couverture)} % dépasse les 95 % attendus : "
         "l'intervalle est **trop large**, donc prudent. Il est gonflé par 2020-2021, "
         "que les indicatrices ne corrigent qu'en partie.", "limite"),
        ("titre", "Saisonnalité et effet des confinements"),
        ("figure",
         tracer_profil_saisonnier(tables["q3_profil_saisonnier"],
                                  "Profil saisonnier : écart de chaque mois au mois moyen "
                                  "(hors 2020-2021)"),
         None),
        ("figure",
         tracer_effets_estimes(tables["q3_effets_confinement"],
                               "Effet estimé de chaque mois de confinement (intervalle à 95 %)"),
         None),
        ("titre", "Évaluation détaillée, année par année"),
        ("table", evaluation.round(2).rename(columns={
            "modèle": "Modèle", "période": "Période",
            "couverture 95 % (%)": "Couverture 95 % (%)"}), None),
    ]


# =====================================================================
# Q4 — Clustering spatial
# =====================================================================

# Fonction : construire l'onglet Q4 à partir des tables q4_*.csv disponibles
# Input  : tables_q4 (dict {nom: DataFrame}) — tables["q4"], éventuellement vide
# Output : list[bloc]
# Note   : contrat convenu avec Clément (fiche Q4 §8, respecté par la PR #41) :
#          - q4_clusters.csv : une ligne par cluster — cluster, lat, long,
#            nombre_accidents, nombre_accidents_mortels, taux_mortalite_accidents_pct
#          - q4_evaluation.csv : métrique, valeur (silhouette, part de bruit…)
#          Sans ces deux tables, l'onglet dit ce qu'il attend ; avec d'autres
#          tables q4_*.csv seulement, il les affiche telles quelles.
def blocs_q4(tables_q4):
    introduction = (
        "**Question.** Les accidents se concentrent-ils dans des zones précises, et "
        "ces zones sont-elles plus graves ?\n\n"
        "**Méthode prévue.** DBSCAN ou HDBSCAN (au choix dans `config.yaml`) avec la "
        "distance haversine sur les coordonnées des accidents de métropole, coordonnées "
        "suspectes exclues (D-014) ; évaluation par le coefficient de silhouette et la "
        "part de points classés en bruit.")
    if not tables_q4:
        return [
            ("texte", introduction),
            ("texte",
             "⏳ **Résultats en attente** : `src/q4_spatial_clustering.py` n'a encore écrit "
             "aucune table `data/final/q4_*.csv`. Cet onglet se remplira de lui-même au "
             "prochain lancement, dès qu'elles existeront :\n\n"
             "- `q4_clusters.csv` : une ligne par cluster (`cluster`, `lat`, `long`, "
             "`nombre_accidents`, `nombre_accidents_mortels`, `taux_mortalite_accidents_pct`) ;\n"
             "- `q4_evaluation.csv` : métriques (`métrique`, `valeur`)."),
        ]

    clusters = tables_q4.get("q4_clusters")
    mesures = mesures_q4(tables_q4)
    if clusters is None or mesures is None:
        # Tables présentes mais pas au format convenu : on les montre telles quelles
        blocs = [("texte", introduction)]
        for nom, table in tables_q4.items():
            blocs += [("titre", nom), ("table", table.round(4), None)]
        return blocs

    carte, table, resume = vues_q4(tables_q4)
    plus_grand = clusters.loc[clusters["nombre_accidents"].idxmax()]
    base = mesures["taux_mortalite_base_pct"]
    if methode_q4(mesures) == "HDBSCAN":
        methode = (
            f"**Méthode.** HDBSCAN, distance haversine, sur les {fr(mesures['nombre_accidents'])} "
            "accidents de métropole aux coordonnées fiables (D-003, D-014). Au lieu d'un rayon "
            "unique, HDBSCAN estime la densité d'accidents de chaque zone (d'après les "
            f"{int(mesures['min_samples'])} plus proches voisins) et ne garde que les zones denses "
            f"d'au moins {fr(mesures['min_cluster_size'])} accidents. Une agglomération peut "
            "donc se découper en plusieurs clusters de densités différentes. Paramètres "
            "proposés dans la fiche Q4, à valider en séance.")
        limites = (
            "**Limites.** Chaque cluster compte au moins "
            f"{fr(mesures['min_cluster_size'])} accidents par construction : ce seuil est un "
            "paramètre, pas une propriété des données. Un cluster décrit une concentration "
            "d'accidents, pas un tronçon dangereux, et sa part de mortels se lit avec son "
            "effectif. Les clusters au-dessus de la mortalité de base sont surtout des zones "
            "étendues, de plusieurs kilomètres de rayon : ce ne sont pas des points noirs "
            "(fiche Q4, analyse du 28/11, et notebook 08).")
    else:
        methode = (
            f"**Méthode.** DBSCAN, distance haversine, sur les {fr(mesures['nombre_accidents'])} "
            "accidents de métropole aux coordonnées fiables (D-003, D-014). Un cluster est un "
            f"ensemble d'accidents dont chacun a au moins {int(mesures['min_samples'])} voisins "
            f"à moins de {fr(mesures['eps_km'] * 1000)} m, de proche en proche. Paramètres "
            "proposés dans la fiche Q4, à valider en séance.")
        limites = (
            "**Limites.** La silhouette globale est négative : les clusters sont peu séparés. "
            "Avec un rayon unique, DBSCAN enchaîne de proche en proche toute une zone dense "
            "en un seul cluster et découpe le reste en milliers de petits groupes. "
            "Le choix des paramètres, voire de la méthode, est à trancher en séance "
            "(fiche Q4, §10).")
    controles = [
        html.Label(["Accidents minimum pour afficher un cluster", dcc.Slider(
            id="q4-minimum", min=0, max=1000, step=None, value=SEUIL_CLUSTER,
            marks={seuil: str(seuil) for seuil in [0, 10, 50, 100, 250, 500, 1000]})]),
    ]
    return [
        ("texte",
         "**Question.** Les accidents se concentrent-ils dans des zones précises de "
         "métropole, et la part d'accidents mortels varie-t-elle entre ces zones ?\n\n"
         + methode),
        ("cartes", [
            (fr(mesures["nombre_clusters"]), "clusters détectés", "volume"),
            (fr(mesures["part_bruit_pct"], 1) + " %", "des accidents hors de tout cluster (bruit)",
             "neutre"),
            (fr(mesures["silhouette_haversine"], 3),
             "silhouette, de −1 à 1 : " + lire_silhouette(mesures["silhouette_haversine"]).lower(),
             "neutre"),
            (fr(mesures["silhouette_reference_permutation"], 3),
             "silhouette de référence, étiquettes au hasard", "neutre"),
        ]),
        ("texte",
         "**Indicateurs** :\n\n"
         "- **Nombre d'accidents** d'un cluster : un volume, pas un risque (pas de trafic "
         "dans les données) ;\n"
         "- **Part d'accidents mortels** : à comparer à la base de "
         f"{fr(base, 2)} % en métropole, et toujours avec l'effectif ;\n"
         "- **Bruit** : accidents trop isolés pour appartenir à un cluster. Ce n'est pas "
         "une catégorie d'accident ;\n"
         "- **Silhouette** : proche de 1 si chaque accident est plus près des accidents de "
         "son cluster que de ceux du cluster voisin, négative sinon. La référence permute "
         "les étiquettes au hasard : elle montre le score d'un regroupement sans structure."),
        ("controles", controles),
        ("texte", resume, "q4-resume"),
        ("figure", carte, "q4-carte"),
        ("encadre",
         f"**Lecture.** Le plus grand cluster, {situer(plus_grand['lat'], plus_grand['long'])}, "
         f"réunit {fr(plus_grand['nombre_accidents'])} accidents, "
         + (f"mais seulement {fr(plus_grand['taux_mortalite_accidents_pct'], 2)} % sont "
            "mortels : comme en Q1, la densité urbaine fait le volume, pas la gravité."
            if plus_grand["taux_mortalite_accidents_pct"] < base else
            f"dont {fr(plus_grand['taux_mortalite_accidents_pct'], 2)} % sont mortels, "
            f"au-dessus de la base de {fr(base, 2)} %."), "lecture"),
        ("encadre", limites, "limite"),
        ("titre", "Clusters affichés (triables, filtrables)"),
        ("table", table, "q4-table"),
        ("titre", "Évaluation complète"),
        ("table", evaluation_lisible_q4(tables_q4["q4_evaluation"]), None),
    ]


# Fonction : rendre q4_evaluation.csv lisible
# Input  : evaluation (DataFrame) — colonnes métrique, valeur
# Output : DataFrame — « Mesure » en clair, « Valeur » écrite à la française
def evaluation_lisible_q4(evaluation):
    valeurs = [fr(valeur) if float(valeur).is_integer() else fr(valeur, 3)
               for valeur in evaluation["valeur"]]
    return pd.DataFrame({
        "Mesure": [LIBELLES_EVALUATION_Q4.get(nom, nom) for nom in evaluation["métrique"]],
        "Valeur": valeurs,
    })


# Fonction : produire la carte, la table et le résumé de Q4 pour un seuil d'affichage
# Input  : tables_q4 (dict), minimum (int) — accidents minimum par cluster affiché
# Output : (Figure | dict, DataFrame table lisible, str résumé en Markdown)
# Note   : la carte vient de visualization.tracer_clusters_q4, celle du notebook 08.
#          Taille minimale des marqueurs imposée ici : en aire, un cluster de 100
#          accidents serait 30 fois plus petit que celui de Paris, donc invisible.
def vues_q4(tables_q4, minimum=SEUIL_CLUSTER):
    clusters = tables_q4["q4_clusters"]
    affiches = clusters.loc[clusters["nombre_accidents"] >= minimum]
    if affiches.empty:
        vide = {"layout": {"title": {"text": "Aucun cluster n'atteint ce seuil."}}}
        return vide, pd.DataFrame(), "**Aucun cluster** n'atteint ce seuil."
    carte = tracer_clusters_q4(affiches)
    carte.update_traces(marker={"sizemin": 4})
    base = mesures_q4(tables_q4)["taux_mortalite_base_pct"]
    au_dessus = int((affiches["taux_mortalite_accidents_pct"] > base).sum())
    resume = (
        f"**{fr(len(affiches))} clusters** d'au moins {fr(minimum)} accidents affichés, "
        f"sur {fr(len(clusters))} : {fr(affiches['nombre_accidents'].sum())} accidents ; "
        f"{au_dessus} {'a' if au_dessus <= 1 else 'ont'} une part d'accidents mortels "
        "supérieure à la base de "
        f"{fr(base, 2)} %. Mortalité médiane : "
        f"{fr(affiches['taux_mortalite_accidents_pct'].median(), 2)} %."
    )
    table = (affiches.sort_values("nombre_accidents", ascending=False).round(4)
             .rename(columns={
                 "cluster": "Cluster",
                 "lat": "Latitude du centre",
                 "long": "Longitude du centre",
                 "nombre_accidents": "Accidents",
                 "nombre_accidents_mortels": "dont mortels",
                 "taux_mortalite_accidents_pct": "Part mortelle (%)",
             }))
    return carte, table, resume


# =====================================================================
# Méthodologie
# =====================================================================

# Fonction : construire l'onglet « Méthodologie et limites »
# Input  : tables (dict)
# Output : list[bloc]
def blocs_methodologie(tables):
    c = chiffres_cles(tables)
    depot = CONFIG["project"].get("repository", "")
    return [
        ("texte",
         f"**Données.** {CONFIG['project']['dataset_name']}, {CONFIG['source']['provider']}, "
         f"{CONFIG['source']['license']}. Années {c['annees'][0]} à {c['annees'][-1]} (D-002), "
         "4 tables (caractéristiques, lieux, véhicules, usagers) jointes sur `Num_Acc`. "
         "Données externes : populations municipales INSEE 2022 par département (Q1).\n\n"
         "**Chaîne de traitement** :\n\n"
         "- `src/data_loading.py` : téléchargement et lecture des 28 fichiers officiels ;\n"
         "- `src/data_cleaning.py` : nettoyage et contrôles de vraisemblance (D-010 à D-019) ;\n"
         "- `src/feature_engineering.py` : variables communes (tranche horaire, week-end…) ;\n"
         "- `src/q1_*` à `src/q4_*` : une requête par module, qui écrit ses tables dans "
         "`data/final/` ;\n"
         "- `dashboard/app.py` : ce tableau de bord, qui LIT ces tables sans rien recalculer.\n\n"
         "**Limites communes** :\n\n"
         "- le fichier ne recense que les accidents **corporels** déclarés par les forces "
         "de l'ordre : les accidents matériels en sont absents ;\n"
         "- 2020 et 2021 sont atypiques (confinements, D-016) ;\n"
         "- les associations de Q2 ne sont pas des causes : la mortalité dépend aussi de la "
         "vitesse réelle des véhicules, absente des données (seule la vitesse autorisée `vma` y figure) ;\n"
         "- les codes de la notice BAAC ont changé en 2019 : le périmètre commence donc là.\n\n"
         f"**Code et décisions** : {depot} — `docs/decisions.md` (D-001 à D-031)."),
        ("titre", "Équipe"),
        ("cartes", [(membre, role, "equipe") for membre, role in zip(
            CONFIG["project"]["team"],
            ["chef d'équipe · chargement, Q3 prévision, dashboard",
             "qualité des données, visualisations, Q4 clustering",
             "nettoyage, variables dérivées, Q2 motifs fréquents",
             "exploration, Q1 agrégation et INSEE, base du dashboard"])]),
    ]


# =====================================================================
# Application
# =====================================================================

ONGLETS = [
    ("vue", "Vue d'ensemble"),
    ("q1", "Q1 — Agrégation"),
    ("q2", "Q2 — Motifs fréquents"),
    ("q3", "Q3 — Prévision"),
    ("q4", "Q4 — Clustering spatial"),
    ("methodo", "Méthodologie et limites"),
]


# Fonction : assembler les blocs de tous les onglets
# Input  : tables (dict)
# Output : dict {clé d'onglet: list[bloc]}
def construire_onglets(tables):
    return {
        "vue": blocs_vue_ensemble(tables),
        "q1": blocs_q1(tables),
        "q2": blocs_q2(tables),
        "q3": blocs_q3(tables),
        "q4": blocs_q4(tables["q4"]),
        "methodo": blocs_methodologie(tables),
    }


SURTITRE = "Programming for Data Science · ESILV A4 DIA · données ouvertes 2019-2025"


# Fonction : écrire le pied de page commun (source, licence, dépôt)
# Input  : aucun (lit CONFIG)
# Output : str — texte du pied de page
def texte_pied():
    source = CONFIG["source"]
    return (f"Source : {source['provider']} — {source['license']}. Populations : INSEE 2022. "
            "Toutes les figures sont calculées par les modules de src/ et lues dans data/final/.")


# Fonction : construire l'en-tête commun (nom du projet, dataset, équipe, dépôt)
# Input  : aucun (lit CONFIG)
# Output : (titre, sous-titre, équipe, lien du dépôt) — textes de l'en-tête
def textes_entete():
    projet = CONFIG["project"]
    return (
        projet["name"],
        projet["dataset_name"],
        "Équipe : " + " · ".join(projet["team"]),
        projet.get("repository", ""),
    )


# Fonction : créer l'application Dash et ses interactions
# Input  : tables (dict | None) — sortie de charger_tables ; lues dans
#              data/final/ si None
# Output : Dash — application prête à lancer (app.run)
def creer_app(tables=None):
    if tables is None:
        tables = charger_tables()
    verifier_tables(tables)
    onglets = construire_onglets(tables)
    titre, sous_titre, equipe, depot = textes_entete()

    app = Dash(__name__, title="Dashboard BAAC", assets_folder=str(ASSETS))
    membres = [html.Span(membre, className="puce") for membre in CONFIG["project"]["team"]]
    app.layout = html.Div([
        html.Header(html.Div([
            html.P(SURTITRE, className="entete-surtitre"),
            html.H1(titre),
            html.P(sous_titre, className="entete-dataset"),
            html.Div([html.Span("Équipe", className="entete-equipe-titre"), *membres,
                      html.A("Dépôt GitHub ↗", href=depot, target="_blank", className="bouton")],
                     className="entete-equipe"),
        ], className="entete-interieur"), className="entete"),
        dcc.Tabs(
            value="vue",
            className="onglets",
            parent_className="onglets-parent",
            children=[
                dcc.Tab(label=nom, value=cle, className="onglet",
                        selected_className="onglet-actif",
                        style=STYLE_ONGLET, selected_style=STYLE_ONGLET_ACTIF,
                        children=html.Div([bloc_vers_dash(bloc) for bloc in onglets[cle]],
                                          className="contenu"))
                for cle, nom in ONGLETS
            ],
        ),
        html.Footer([html.P(texte_pied()),
                     html.P([equipe, " · ", html.A("Dépôt GitHub", href=depot, target="_blank")])],
                    className="pied"),
    ])

    # Fonction : mettre à jour l'onglet Q1 quand un filtre change
    # Input  : indicateur (str), territoire (str), top_n (int), minimum (int)
    #              — valeurs des contrôles q1-*
    # Output : tuple (Figure classement, Figure dispersion, list[dict] lignes,
    #              list[dict] colonnes) — figures vides si les filtres excluent tout
    @app.callback(
        Output("q1-classement", "figure"),
        Output("q1-dispersion", "figure"),
        Output("q1-table", "data"),
        Output("q1-table", "columns"),
        Input("q1-indicateur", "value"),
        Input("q1-territoire", "value"),
        Input("q1-top", "value"),
        Input("q1-minimum", "value"),
    )
    def maj_q1(indicateur, territoire, top_n, minimum):
        try:
            classement, dispersion, table = vues_q1(tables, indicateur, territoire,
                                                    top_n, minimum)
        except ValueError as erreur:            # filtres trop stricts : figure vide
            vide = {"layout": {"title": {"text": str(erreur)}}}
            return vide, vide, [], []
        colonnes = colonnes_table(table)
        return classement, dispersion, table.to_dict("records"), colonnes

    # Fonction : mettre à jour l'onglet Q2 quand un filtre change
    # Input  : lift (list[float, float]) — bornes du lift ; familles (list[str]) ;
    #              recherche (str | None) ; top_n (int)
    # Output : tuple (Figure, list[dict] lignes, list[dict] colonnes, str résumé)
    @app.callback(
        Output("q2-regles", "figure"),
        Output("q2-table", "data"),
        Output("q2-table", "columns"),
        Output("q2-resume", "children"),
        Input("q2-lift", "value"),
        Input("q2-familles", "value"),
        Input("q2-recherche", "value"),
        Input("q2-top", "value"),
    )
    def maj_q2(lift, familles, recherche, top_n):
        figure, table, resume = vues_q2(tables, lift[0], lift[1], familles,
                                        recherche or "", top_n)
        if figure is None:
            figure = {"layout": {"title": {"text": "Aucune règle ne correspond à ces filtres."}}}
        colonnes = colonnes_table(table)
        return figure, table.to_dict("records"), colonnes, resume

    # Fonction : mettre à jour l'onglet Q3 quand un filtre change
    # Input  : fenetre (str) — "tout" ou les 3 dernières années ;
    #              metrique (str) — erreur comparée (MAE, RMSE ou MAPE)
    # Output : tuple (Figure prévision, Figure comparaison des erreurs)
    @app.callback(
        Output("q3-prevision", "figure"),
        Output("q3-erreurs", "figure"),
        Input("q3-fenetre", "value"),
        Input("q3-metrique", "value"),
    )
    def maj_q3(fenetre, metrique):
        derniere = tables["q3_serie_mensuelle"].index.year.max()
        depuis = None if fenetre == "tout" else derniere - 2
        return vue_prevision(tables, depuis), vue_erreurs(tables, metrique)

    # Le filtre de Q4 n'existe que si Q4 a écrit ses tables au format convenu
    if "q4_clusters" in tables["q4"] and mesures_q4(tables["q4"]) is not None:
        # Fonction : mettre à jour l'onglet Q4 quand le seuil d'affichage change
        # Input  : minimum (int | None) — accidents minimum par cluster affiché
        # Output : tuple (Figure carte, list[dict] lignes, list[dict] colonnes,
        #              str résumé)
        @app.callback(
            Output("q4-carte", "figure"),
            Output("q4-table", "data"),
            Output("q4-table", "columns"),
            Output("q4-resume", "children"),
            Input("q4-minimum", "value"),
        )
        def maj_q4(minimum):
            carte, table, resume = vues_q4(tables["q4"], minimum or 0)
            colonnes = colonnes_table(table)
            return carte, table.to_dict("records"), colonnes, resume

    return app


# Fonction : exporter le dashboard en une page HTML autonome
# Input  : tables (dict | None), chemin (Path | str | None) — par défaut
#              paths.dashboard_export de config.yaml
# Output : Path du fichier écrit
# Note   : preuve de fonctionnement exigée par le sujet (−2 pts sans elle). Les
#          graphiques restent interactifs (survol, zoom), mais les filtres non :
#          l'export montre l'état par défaut de chaque onglet. Plotly est intégré
#          au fichier : il s'ouvre hors ligne.
def exporter_html(tables=None, chemin=None):
    if tables is None:
        tables = charger_tables()
    verifier_tables(tables)
    chemin = Path(chemin or CHEMIN_EXPORT)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    onglets = construire_onglets(tables)
    titre, sous_titre, equipe, depot = textes_entete()
    style = (ASSETS / "style.css").read_text(encoding="utf-8")

    plotly_inclus = [False]
    sommaire = "".join(f'<a href="#{cle}">{escape(nom)}</a>' for cle, nom in ONGLETS)
    sections = "".join(
        f'<section id="{cle}"><h2>{escape(nom)}</h2>'
        + "".join(bloc_vers_html(bloc, plotly_inclus) for bloc in onglets[cle])
        + "</section>"
        for cle, nom in ONGLETS
    )
    document = (
        '<!doctype html><html lang="fr"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>Dashboard BAAC — {escape(titre)}</title><style>{style}</style></head><body>"
        f'<header class="entete"><div class="entete-interieur">'
        f'<p class="entete-surtitre">{escape(SURTITRE)}</p><h1>{escape(titre)}</h1>'
        f'<p class="entete-dataset">{escape(sous_titre)}</p><div class="entete-equipe">'
        '<span class="entete-equipe-titre">Équipe</span>'
        + "".join(f'<span class="puce">{escape(m)}</span>' for m in CONFIG["project"]["team"])
        + f'<a class="bouton" href="{escape(depot)}">Dépôt GitHub ↗</a></div></div></header>'
        f'<nav class="sommaire">{sommaire}</nav><main class="contenu">{sections}</main>'
        f'<footer class="pied"><p>{escape(texte_pied())}</p><p>Export statique du dashboard '
        "Dash (dashboard/app.py) : les graphiques restent interactifs (survol, zoom), les "
        "filtres ne le sont que dans l'application.</p></footer></body></html>"
    )
    chemin.write_text(document, encoding="utf-8", newline="\n")
    return chemin


# Fonction : lancer le dashboard (script ou notebook final)
# Input  : jupyter_mode (str | None) — None depuis un terminal ; "external",
#              "inline" ou "tab" depuis le notebook final
#          port (int), exporter (bool) — écrire aussi l'export HTML avant
# Output : None — bloque tant que le serveur tourne (hors mode Jupyter)
def lancer_dashboard(jupyter_mode=None, port=PORT, exporter=True):
    tables = charger_tables()
    if exporter:
        chemin = Path(exporter_html(tables))
        # Chemin relatif au dépôt : le chemin absolu exposerait le dossier personnel
        # de la machine dans les sorties du notebook final.
        affiche = chemin.relative_to(RACINE) if chemin.is_relative_to(RACINE) else chemin
        print(f"Export HTML : {affiche}")
    app = creer_app(tables)
    options = {"jupyter_mode": jupyter_mode} if jupyter_mode else {}
    app.run(host="127.0.0.1", port=port, debug=False, **options)


if __name__ == "__main__":
    lancer_dashboard()
