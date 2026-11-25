"""Fonctions de visualisation réutilisables pour les analyses BAAC.

Toutes les fonctions de tracé renvoient une figure sans l'afficher, pour servir
aussi bien aux notebooks qu'au dashboard.

Pilote : Clément — Copilote : Adrian (cf. docs/repartition.md)
"""

from collections.abc import Mapping, Sequence

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


NOMS_MOIS = {
    1: "Janvier",
    2: "Février",
    3: "Mars",
    4: "Avril",
    5: "Mai",
    6: "Juin",
    7: "Juillet",
    8: "Août",
    9: "Septembre",
    10: "Octobre",
    11: "Novembre",
    12: "Décembre",
}

# 0 = lundi : convention pandas, celle de la colonne jour_semaine
NOMS_JOURS = {
    0: "Lundi",
    1: "Mardi",
    2: "Mercredi",
    3: "Jeudi",
    4: "Vendredi",
    5: "Samedi",
    6: "Dimanche",
}

# Libellés des codes de la notice BAAC : {colonne: {code: libellé}}
LIBELLES = {
    "lum": {
        1: "Plein jour",
        2: "Crépuscule ou aube",
        3: "Nuit sans éclairage",
        4: "Nuit, éclairage éteint",
        5: "Nuit, éclairage allumé",
    },
    "atm": {
        1: "Normale",
        2: "Pluie légère",
        3: "Pluie forte",
        4: "Neige ou grêle",
        5: "Brouillard ou fumée",
        6: "Vent fort ou tempête",
        7: "Temps éblouissant",
        8: "Temps couvert",
        9: "Autre",
    },
    "agg": {1: "Hors agglomération", 2: "En agglomération"},
    "catr": {
        1: "Autoroute",
        2: "Route nationale",
        3: "Route départementale",
        4: "Voie communale",
        5: "Hors réseau public",
        6: "Parking ouvert",
        7: "Métropole urbaine",
        9: "Autre",
    },
    "grav": {1: "Indemne", 2: "Tué", 3: "Blessé hospitalisé", 4: "Blessé léger"},
    "catv": {
        0: "Indéterminable",
        1: "Bicyclette",
        2: "Cyclomoteur < 50 cm3",
        3: "Voiturette",
        7: "Voiture (VL)",
        10: "Utilitaire (VU)",
        13: "PL 3,5 à 7,5 t",
        14: "PL > 7,5 t",
        15: "PL avec remorque",
        16: "Tracteur routier seul",
        17: "Tracteur + semi-remorque",
        20: "Engin spécial",
        21: "Tracteur agricole",
        30: "Scooter < 50 cm3",
        31: "Moto 50 à 125 cm3",
        32: "Scooter 50 à 125 cm3",
        33: "Moto > 125 cm3",
        34: "Scooter > 125 cm3",
        35: "Quad léger",
        36: "Quad lourd",
        37: "Autobus",
        38: "Autocar",
        39: "Train",
        40: "Tramway",
        41: "3RM <= 50 cm3",
        42: "3RM 50 à 125 cm3",
        43: "3RM > 125 cm3",
        50: "EDP à moteur",
        60: "EDP sans moteur",
        80: "Vélo électrique (VAE)",
        99: "Autre véhicule",
    },
}


# Fonction : vérifier la présence des colonnes requises pour un graphique
# Input  : frame (DataFrame), colonnes (Sequence[str])
# Output : None — lève une erreur explicite si une colonne manque
def _exiger_colonnes(frame: pd.DataFrame, colonnes: Sequence[str]) -> None:
    manquantes = [colonne for colonne in colonnes if colonne not in frame.columns]
    if manquantes:
        raise KeyError(f"Colonnes absentes du DataFrame : {manquantes}")


# Fonction : écrire des modalités en texte, sans décimale parasite
# Input  : serie (Series) — modalités textuelles, numériques ou catégorielles
# Output : Series (string) — "30.0" devient "30" ; "2A" et "01" sont inchangés
# Note   : une colonne d'entiers contenant des manquants est lue en décimal par pandas
def _en_texte(serie: pd.Series) -> pd.Series:
    return serie.astype("string").str.replace(r"^(-?\d+)\.0$", r"\1", regex=True)


# Fonction : trier des modalités dans leur ordre naturel
# Input  : modalites (Sequence[str])
# Output : list[str] — nombres par valeur croissante, puis textes par ordre alphabétique
def _ordre_naturel(modalites: Sequence[str]) -> list[str]:
    nombres = pd.to_numeric(pd.Series(list(modalites), dtype="object"), errors="coerce")
    cles = [
        (pd.isna(nombre), 0 if pd.isna(nombre) else nombre, modalite)
        for nombre, modalite in zip(nombres, modalites)
    ]
    return [cle[2] for cle in sorted(cles)]


# Fonction : convertir les codes BAAC en libellés lisibles
# Input  : serie (Series) — codes textuels ou numériques
#          dictionnaire (Mapping) — association code/libellé
# Output : Series — libellés, codes inconnus et valeurs manquantes explicités
def libeller(
    serie: pd.Series,
    dictionnaire: Mapping[object, str],
) -> pd.Series:
    codes = _en_texte(serie)
    libelles = {str(code): libelle for code, libelle in dictionnaire.items()}
    resultat = codes.map(libelles)
    inconnus = codes.map(lambda valeur: f"Code {valeur}" if pd.notna(valeur) else pd.NA)
    return resultat.fillna(inconnus).fillna("Non renseigné")


# Fonction : représenter les effectifs des modalités les plus fréquentes
# Input  : frame (DataFrame), colonne (str), titre (str), top_n (int)
#          ordre (str | Sequence[str]) — "effectif" : tri par effectif, barres horizontales ;
#              "naturel" : ordre des valeurs (années, heures), barres verticales ;
#              liste de modalités : ordre imposé (ex. jours), barres verticales
# Output : Figure Plotly — sans affichage implicite
# Note   : l'axe des modalités est toujours catégoriel. Sinon, selon le thème, Plotly lit
#          "75" et "974" comme des nombres et perd les départements "2A" et "2B".
def tracer_comptage(
    frame: pd.DataFrame,
    colonne: str,
    titre: str,
    top_n: int = 15,
    ordre: str | Sequence[str] = "effectif",
) -> go.Figure:
    _exiger_colonnes(frame, [colonne])
    if top_n < 1:
        raise ValueError("top_n doit être supérieur ou égal à 1.")
    if isinstance(ordre, str) and ordre not in ("effectif", "naturel"):
        raise ValueError('ordre doit valoir "effectif", "naturel" ou une liste de modalités.')

    valeurs = _en_texte(frame[colonne].dropna())
    comptes = valeurs.value_counts().head(top_n).sort_values()
    if comptes.empty:
        raise ValueError(f"Aucune valeur disponible pour la colonne {colonne!r}.")

    if ordre == "effectif":
        modalites = comptes.index.tolist()
    elif ordre == "naturel":
        modalites = _ordre_naturel(comptes.index.tolist())
    else:
        oubliees = set(comptes.index) - set(ordre)
        if oubliees:
            raise ValueError(f"Modalités absentes de ordre : {sorted(oubliees)}")
        modalites = [modalite for modalite in ordre if modalite in comptes.index]

    resume = comptes.loc[modalites].rename_axis("Modalité").rename("Observations").reset_index()
    if ordre == "effectif":
        graphique = px.bar(
            resume, x="Observations", y="Modalité", orientation="h", title=titre,
            labels={"Observations": "Nombre d'observations", "Modalité": colonne},
        )
        graphique.update_yaxes(type="category", automargin=True)
    else:
        graphique = px.bar(
            resume, x="Modalité", y="Observations", title=titre,
            labels={"Observations": "Nombre d'observations", "Modalité": colonne},
        )
        graphique.update_xaxes(type="category", automargin=True)
    return graphique


# Fonction : calculer la proportion d'événements binaires par modalité
# Input  : frame (DataFrame), groupe (str), cible (str), minimum (int)
# Output : DataFrame — colonnes groupe, taux (0 à 1) et effectif, triées par taux ;
#          les modalités sous l'effectif minimal sont exclues (tableau vide possible)
def calculer_taux(
    frame: pd.DataFrame,
    groupe: str,
    cible: str,
    minimum: int = 500,
) -> pd.DataFrame:
    _exiger_colonnes(frame, [groupe, cible])
    if minimum < 1:
        raise ValueError("minimum doit être supérieur ou égal à 1.")

    donnees = frame[[groupe, cible]].dropna().copy()
    if donnees.empty:
        raise ValueError(f"Aucune donnée complète pour {groupe!r} et {cible!r}.")

    cible_numerique = pd.to_numeric(donnees[cible], errors="raise")
    valeurs_cible = set(cible_numerique.unique())
    if not valeurs_cible.issubset({0, 1, False, True}):
        raise ValueError(f"La cible {cible!r} doit être binaire (0/1 ou booléenne).")

    donnees[cible] = cible_numerique.astype("int8")
    donnees[groupe] = _en_texte(donnees[groupe])
    return (
        donnees.groupby(groupe, observed=True)[cible]
        .agg(taux="mean", effectif="size")
        .loc[lambda tableau: tableau["effectif"] >= minimum]
        .sort_values("taux")
        .reset_index()
    )


# Fonction : comparer la proportion d'événements binaires entre modalités
# Input  : frame (DataFrame), groupe (str), cible (str), titre (str), minimum (int)
#          (cible : accident mortel, usager tué… toute variable binaire)
# Output : Figure Plotly — taux en pourcentage avec l'effectif au survol
def tracer_taux(
    frame: pd.DataFrame,
    groupe: str,
    cible: str,
    titre: str,
    minimum: int = 500,
) -> go.Figure:
    resume = calculer_taux(frame, groupe, cible, minimum)
    if resume.empty:
        raise ValueError(
            f"Aucune modalité de {groupe!r} n'atteint l'effectif minimal ({minimum})."
        )

    resume["Taux (%)"] = 100 * resume["taux"]
    graphique = px.bar(
        resume,
        x=groupe,
        y="Taux (%)",
        title=titre,
        hover_data={"effectif": True, "Taux (%)": ":.2f", "taux": False},
        category_orders={groupe: resume[groupe].tolist()},
    )
    graphique.update_xaxes(type="category", automargin=True)     # codes ("75", "2A") jamais lus comme des nombres
    graphique.update_layout(yaxis_ticksuffix="%")
    return graphique


# Fonction : représenter la distribution d'une variable numérique
# Input  : frame (DataFrame), colonne (str), titre (str), bornes (Sequence|None)
#          (sans bornes : 30 intervalles de même largeur)
# Output : Figure Plotly — effectifs par intervalle
# Note   : seuls les effectifs sont envoyés à Plotly. Un px.histogram embarquerait toutes
#          les valeurs (9 Mo pour l'âge) et alourdirait l'export HTML.
def tracer_distribution_numerique(
    frame: pd.DataFrame,
    colonne: str,
    titre: str,
    bornes: Sequence[float] | None = None,
) -> go.Figure:
    _exiger_colonnes(frame, [colonne])
    valeurs = pd.to_numeric(frame[colonne].dropna(), errors="raise")
    if valeurs.empty:
        raise ValueError(f"Aucune valeur numérique disponible pour {colonne!r}.")

    if bornes is None:
        bornes = np.histogram_bin_edges(valeurs.astype("float64"), bins=30).tolist()

    if len(bornes) < 2 or any(
        borne_gauche >= borne_droite
        for borne_gauche, borne_droite in zip(bornes, bornes[1:])
    ):
        raise ValueError("bornes doit contenir au moins deux valeurs croissantes.")
    if valeurs.min() < bornes[0] or valeurs.max() > bornes[-1]:
        raise ValueError(
            f"Des valeurs de {colonne!r} sont hors des bornes [{bornes[0]}, {bornes[-1]}]."
        )

    classes = pd.cut(valeurs, bins=bornes, include_lowest=True)
    comptes = classes.value_counts(sort=False)
    resume = comptes.rename_axis("Intervalle").rename("Observations").reset_index()
    resume["Intervalle"] = [
        f"{'[' if rang == 0 else ']'}{gauche:g} ; {droite:g}]"
        for rang, (gauche, droite) in enumerate(zip(bornes, bornes[1:]))
    ]
    return px.bar(
        resume,
        x="Intervalle",
        y="Observations",
        title=titre,
        labels={"Intervalle": colonne, "Observations": "Nombre d'observations"},
    )


# Fonction : agréger le nombre d'accidents par mois civil sur plusieurs années
# Input  : frame (DataFrame), colonne_date (str), titre (str)
# Output : Figure Plotly — 12 barres ordonnées de janvier à décembre
def tracer_accidents_par_mois(
    frame: pd.DataFrame,
    colonne_date: str,
    titre: str,
) -> go.Figure:
    _exiger_colonnes(frame, [colonne_date])
    dates = pd.to_datetime(frame[colonne_date], errors="raise").dropna()
    if dates.empty:
        raise ValueError(f"Aucune date disponible pour la colonne {colonne_date!r}.")

    comptes = dates.dt.month.value_counts().reindex(range(1, 13), fill_value=0)
    resume = comptes.rename_axis("mois").rename("Accidents").reset_index()
    resume["Mois"] = resume["mois"].map(NOMS_MOIS)
    return px.bar(
        resume,
        x="Mois",
        y="Accidents",
        title=titre,
        category_orders={"Mois": list(NOMS_MOIS.values())},
        labels={"Mois": "Mois civil", "Accidents": "Nombre d'accidents"},
    )
