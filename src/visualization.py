"""Fonctions de visualisation réutilisables pour les analyses BAAC."""

from collections.abc import Mapping, Sequence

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


# Fonction : vérifier la présence des colonnes requises pour un graphique
# Input  : frame (DataFrame), colonnes (Sequence[str])
# Output : None — lève une erreur explicite si une colonne manque
def _exiger_colonnes(frame: pd.DataFrame, colonnes: Sequence[str]) -> None:
    manquantes = [colonne for colonne in colonnes if colonne not in frame.columns]
    if manquantes:
        raise KeyError(f"Colonnes absentes du DataFrame : {manquantes}")


# Fonction : convertir les codes BAAC en libellés lisibles
# Input  : serie (Series) — codes textuels ou numériques
#          dictionnaire (Mapping) — association code/libellé
# Output : Series — libellés, codes inconnus et valeurs manquantes explicités
def libeller(
    serie: pd.Series,
    dictionnaire: Mapping[object, str],
) -> pd.Series:
    codes = serie.astype("string")
    libelles = {str(code): libelle for code, libelle in dictionnaire.items()}
    resultat = codes.map(libelles)
    inconnus = codes.map(lambda valeur: f"Code {valeur}" if pd.notna(valeur) else pd.NA)
    return resultat.fillna(inconnus).fillna("Non renseigné")


# Fonction : représenter les effectifs des modalités les plus fréquentes
# Input  : frame (DataFrame), colonne (str), titre (str), top_n (int)
# Output : Figure Plotly — barres horizontales, sans affichage implicite
def tracer_comptage(
    frame: pd.DataFrame,
    colonne: str,
    titre: str,
    top_n: int = 15,
) -> go.Figure:
    _exiger_colonnes(frame, [colonne])
    if top_n < 1:
        raise ValueError("top_n doit être supérieur ou égal à 1.")

    valeurs = frame[colonne].dropna().astype("string")
    comptes = valeurs.value_counts().head(top_n).sort_values()
    if comptes.empty:
        raise ValueError(f"Aucune valeur disponible pour la colonne {colonne!r}.")

    graphique = px.bar(
        comptes.rename_axis("Modalité").rename("Observations").reset_index(),
        x="Observations",
        y="Modalité",
        orientation="h",
        title=titre,
        labels={"Observations": "Nombre d'observations"},
    )
    graphique.update_layout(yaxis_title=colonne)
    return graphique


# Fonction : comparer la proportion d'événements binaires entre modalités
# Input  : frame (DataFrame), groupe (str), cible (str), titre (str), minimum (int)
# Output : Figure Plotly — taux en pourcentage avec l'effectif au survol
def tracer_taux_mortel(
    frame: pd.DataFrame,
    groupe: str,
    cible: str,
    titre: str,
    minimum: int = 500,
) -> go.Figure:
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
    donnees[groupe] = donnees[groupe].astype("string")
    resume = (
        donnees.groupby(groupe, observed=True)[cible]
        .agg(taux="mean", effectif="size")
        .loc[lambda tableau: tableau["effectif"] >= minimum]
        .sort_values("taux")
        .reset_index()
    )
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
        labels={groupe: groupe, "Taux (%)": "Taux (%)"},
        category_orders={groupe: resume[groupe].tolist()},
    )
    graphique.update_layout(yaxis_ticksuffix="%")
    return graphique


# Fonction : représenter la distribution d'une variable numérique
# Input  : frame (DataFrame), colonne (str), titre (str), bornes (Sequence|None)
# Output : Figure Plotly — histogramme ou effectifs par intervalle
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
        return px.histogram(
            x=valeurs,
            title=titre,
            labels={"x": colonne, "y": "Nombre d'observations"},
        )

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
    resume["Intervalle"] = resume["Intervalle"].astype(str)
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
