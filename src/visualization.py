"""Fonctions de visualisation réutilisables pour les analyses BAAC.

Toutes les fonctions de tracé renvoient une figure sans l'afficher, pour servir
aussi bien aux notebooks qu'au dashboard.

Pilote : Clément — Copilote : Adrian (cf. docs/repartition.md)
Identité visuelle commune (gabarit "baac", palette validée, deux panneaux au
lieu d'un double axe, étiquettes sélectives) : Richard, 28/11.
"""

from collections.abc import Mapping, Sequence

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio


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

# Réglages de lisibilité appliqués à CHAQUE figure du module, pour que le notebook
# et le dashboard rendent exactement les mêmes graphiques (ils appellent les mêmes
# fonctions, mais pas depuis le même thème ambiant).
# Pas de gabarit complet comme "plotly_white" : Plotly sérialise le gabarit entier
# dans chaque figure, soit 8,2 Ko par graphique — 115 Ko pour les 14 figures du
# notebook 04. Le gabarit "baac" ne contient que les quelques réglages ci-dessous
# (police, encres, marges, survol), soit moins d'1 Ko par figure.
#
# Palette (validée le 28/11 par calcul : contraste, séparation pour les trois
# formes de daltonisme) — chaque couleur a UN sens, partout :
#   bleu  = volume, ou « moins grave que la moyenne » ;
#   rouge = gravité, ou « plus grave que la moyenne » ;
#   gris  = référence (moyenne, prévision naïve, années atypiques).
# La gravité continue (part d'accidents mortels) se lit sur une seule teinte,
# du rouge pâle au rouge sombre : jamais d'arc-en-ciel.
POLICE = 'system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif'
COULEUR_TEXTE = "#1f2933"
COULEUR_AXE = "#5f6b7a"              # encre secondaire : graduations, titres d'axe
COULEUR_GRILLE = "#e8ebf0"
COULEUR_LIGNE_AXE = "#c5cbd5"
ECHELLE_GRAVITE = [[0.0, "#f8bdb5"], [0.4, "#ef6f66"], [0.75, "#c62f30"], [1.0, "#6e1214"]]
GABARIT = "baac"
pio.templates[GABARIT] = go.layout.Template(layout={
    "font": {"family": POLICE, "size": 13, "color": COULEUR_TEXTE},
    "title": {"font": {"size": 16, "color": COULEUR_TEXTE}, "x": 0, "xanchor": "left",
              "y": 0.97, "yanchor": "top"},
    "margin": {"l": 64, "r": 28, "t": 76, "b": 56},
    "colorway": ["#257de0", "#ec4647", "#8c8c8c"],
    "hoverlabel": {"bgcolor": "white", "bordercolor": COULEUR_LIGNE_AXE,
                   "font": {"family": POLICE, "size": 13, "color": COULEUR_TEXTE}},
    "legend": {"orientation": "h", "x": 0, "xanchor": "left", "y": 1.0, "yanchor": "bottom",
               "font": {"size": 12, "color": COULEUR_AXE}, "bgcolor": "rgba(0,0,0,0)"},
    "coloraxis": {"colorbar": {"thickness": 12, "outlinewidth": 0,
                               "tickfont": {"color": COULEUR_AXE}}},
    "barcornerradius": 3,
    "separators": ", ",               # nombres à la française : 5,75 et 54 814
})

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
    # surf et col ajoutés pour Q2 (motifs fréquents) : ce sont des libellés de la
    # notice BAAC, de même nature que lum et atm, et leur place est donc ici
    # plutôt que dans un second dictionnaire concurrent.
    "surf": {
        1: "Normale",
        2: "Mouillée",
        3: "Flaques",
        4: "Inondée",
        5: "Enneigée",
        6: "Boue",
        7: "Verglacée",
        8: "Corps gras ou huile",
        9: "Autre",
    },
    "col": {
        1: "Frontale",
        2: "Par l'arrière",
        3: "Par le côté",
        4: "En chaîne",
        5: "Collisions multiples",
        6: "Autre collision",
        7: "Sans collision",
    },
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


# Fonction : appliquer les réglages de lisibilité communs à une figure
# Input  : graphique (Figure)
#          horizontal (bool) — True si les barres sont horizontales, auquel cas
#              l'axe des valeurs est x et non y
# Output : Figure — la même, modifiée sur place puis renvoyée pour chaîner
# Note   : le gabarit est imposé ici et non laissé au thème du notebook, sinon la
#          même fonction ne rend pas la même figure dans le notebook et dans le
#          dashboard. Cf. GABARIT pour le choix de "none".
#          La grille ne va que sur l'axe des VALEURS : une grille sur l'axe des
#          modalités n'apporte rien et encombre.
def _finaliser(graphique: go.Figure, horizontal: bool = False) -> go.Figure:
    graphique.update_layout(
        template=GABARIT,
        plot_bgcolor="white",
        paper_bgcolor="white",
        bargap=0.25,
        title_x=0,
    )
    encre = {"tickfont": {"color": COULEUR_AXE}, "title_font": {"color": COULEUR_AXE}}
    valeurs = {"showgrid": True, "gridcolor": COULEUR_GRILLE, "zeroline": False,
               "showline": False, **encre}
    modalites = {"showgrid": False, "linecolor": COULEUR_LIGNE_AXE, "ticks": "outside",
                 "tickcolor": COULEUR_LIGNE_AXE, **encre}
    graphique.update_xaxes(**(valeurs if horizontal else modalites))
    graphique.update_yaxes(**(modalites if horizontal else valeurs))
    return graphique


# Fonction : écrire des modalités en texte, sans décimale parasite
# Input  : serie (Series) — modalités textuelles, numériques ou catégorielles
# Output : Series (string) — "30.0" devient "30" ; "2A" et "01" sont inchangés
# Note   : une colonne d'entiers contenant des manquants est lue en décimal par pandas
def en_texte(serie: pd.Series) -> pd.Series:
    return serie.astype("string").str.replace(r"^(-?\d+)\.0$", r"\1", regex=True)


# Fonction : compter les modalités les plus fréquentes d'une colonne
# Input  : frame (DataFrame), colonne (str), top_n (int)
# Output : tuple (Series, int) — effectifs des top_n modalités les plus fréquentes
#          (ordre décroissant), et le nombre total d'observations renseignées
# Note   : ce comptage est le SEUL du module. Les notebooks doivent passer par lui
#          pour formuler leur constat, sinon le texte imprimé et la figure peuvent
#          se contredire : sans en_texte(), une vitesse lue en décimal s'écrit
#          "30.0" dans le constat et "30" sur le graphique.
#          En cas d'ex æquo, value_counts() ne garantit aucun ordre : on trie
#          d'abord par modalité pour que le top_n soit reproductible d'un run à
#          l'autre, puis par effectif décroissant avec un tri stable.
def compter_modalites(
    frame: pd.DataFrame,
    colonne: str,
    top_n: int = 15,
) -> tuple[pd.Series, int]:
    _exiger_colonnes(frame, [colonne])
    if top_n < 1:
        raise ValueError("top_n doit être supérieur ou égal à 1.")

    valeurs = en_texte(frame[colonne].dropna())
    comptes = (
        valeurs.value_counts()
        .sort_index()
        .sort_values(ascending=False, kind="stable")
        .head(top_n)
    )
    return comptes, int(len(valeurs))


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
    codes = en_texte(serie)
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
    if isinstance(ordre, str) and ordre not in ("effectif", "naturel"):
        raise ValueError('ordre doit valoir "effectif", "naturel" ou une liste de modalités.')

    comptes, _ = compter_modalites(frame, colonne, top_n)
    if comptes.empty:
        raise ValueError(f"Aucune valeur disponible pour la colonne {colonne!r}.")

    if ordre == "effectif":
        modalites = comptes.sort_values().index.tolist()
    elif ordre == "naturel":
        # Un axe en ordre naturel tronqué par top_n est trompeur : on garderait les
        # modalités les plus fréquentes, puis on les rangerait par valeur, donnant
        # une séquence à trous (heures 0, 2, 17…) qui se lit comme une série
        # continue. Mieux vaut refuser que publier ce graphique.
        distinctes = int(frame[colonne].dropna().nunique())
        if distinctes > top_n:
            raise ValueError(
                f"{colonne!r} a {distinctes} modalités pour top_n={top_n} : un axe en "
                f"ordre naturel tronqué aurait des trous. Portez top_n à {distinctes}."
            )
        modalites = _ordre_naturel(comptes.index.tolist())
    else:
        oubliees = set(comptes.index) - set(ordre)
        if oubliees:
            raise ValueError(
                f"Modalités absentes de ordre : {sorted(oubliees)}. "
                "libeller() produit aussi « Non renseigné » et « Code X »."
            )
        modalites = [modalite for modalite in ordre if modalite in comptes.index]

    resume = (
        comptes.loc[modalites]
        .rename_axis("Modalité")
        .rename("Observations")
        .reset_index()
    )
    etiquettes = {"Observations": "Nombre d'observations", "Modalité": colonne}
    if ordre == "effectif":
        graphique = px.bar(
            resume,
            x="Observations",
            y="Modalité",
            orientation="h",
            title=titre,
            labels=etiquettes,
        )
        graphique.update_yaxes(type="category", automargin=True)
        return _finaliser(graphique, horizontal=True)

    graphique = px.bar(
        resume,
        x="Modalité",
        y="Observations",
        title=titre,
        labels=etiquettes,
    )
    graphique.update_xaxes(type="category", automargin=True)
    return _finaliser(graphique)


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
    donnees[groupe] = en_texte(donnees[groupe])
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
#          top_n (int | None) — None trace toutes les modalités retenues ;
#              un entier ne garde que les top_n taux les plus élevés. À utiliser
#              dès qu'il y a trop de modalités pour être lues (les 101
#              départements du constat 6 sont illisibles côte à côte) ; le
#              notebook doit alors dire combien de modalités il n'affiche pas.
# Output : Figure Plotly — taux en pourcentage avec l'effectif au survol
def tracer_taux(
    frame: pd.DataFrame,
    groupe: str,
    cible: str,
    titre: str,
    minimum: int = 500,
    top_n: int | None = None,
) -> go.Figure:
    resume = calculer_taux(frame, groupe, cible, minimum)
    if resume.empty:
        raise ValueError(
            f"Aucune modalité de {groupe!r} n'atteint l'effectif minimal ({minimum})."
        )
    if top_n is not None:
        if top_n < 1:
            raise ValueError("top_n doit être supérieur ou égal à 1.")
        # calculer_taux trie par taux croissant : la queue porte les plus élevés.
        resume = resume.tail(top_n).copy()

    resume["Taux (%)"] = 100 * resume["taux"]
    graphique = px.bar(
        resume,
        x=groupe,
        y="Taux (%)",
        title=titre,
        hover_data={"effectif": True, "Taux (%)": ":.2f", "taux": False},
        category_orders={groupe: resume[groupe].tolist()},
    )
    # Axe catégoriel : les codes ("75", "2A") ne sont jamais lus comme des nombres.
    graphique.update_xaxes(type="category", automargin=True)
    graphique.update_layout(yaxis_ticksuffix="%")
    return _finaliser(graphique)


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
    # reindex sur les catégories, et étiquettes construites depuis CE MÊME index :
    # effectifs et libellés ne peuvent donc plus se désaligner. Les reconstruire à
    # part depuis `bornes` supposait que value_counts() rende les classes dans
    # l'ordre des catégories — vrai aujourd'hui, mais un graphique faux et muet le
    # jour où ça change.
    comptes = classes.value_counts().reindex(classes.cat.categories, fill_value=0)
    resume = comptes.rename_axis("Intervalle").rename("Observations").reset_index()
    # include_lowest=True décale la borne gauche du premier intervalle (0 devient
    # -0.001) : on réaffiche la borne demandée pour ce seul intervalle.
    resume["Intervalle"] = [
        f"[{bornes[0]:g} ; {intervalle.right:g}]"
        if rang == 0
        else f"]{intervalle.left:g} ; {intervalle.right:g}]"
        for rang, intervalle in enumerate(comptes.index)
    ]
    graphique = px.bar(
        resume,
        x="Intervalle",
        y="Observations",
        title=titre,
        labels={"Intervalle": colonne, "Observations": "Nombre d'observations"},
    )
    graphique.update_xaxes(type="category", automargin=True)
    return _finaliser(graphique)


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
    graphique = px.bar(
        resume,
        x="Mois",
        y="Accidents",
        title=titre,
        category_orders={"Mois": list(NOMS_MOIS.values())},
        labels={"Mois": "Mois civil", "Accidents": "Nombre d'accidents"},
    )
    return _finaliser(graphique)


# =====================================================================
# Q1 — Agrégation (pilote : Oussama). Ajouts en fin de fichier, sans modifier
# les fonctions existantes (cf. docs/repartition.md §4).
# =====================================================================

# Fonction : classer des modalités selon un indicateur déjà agrégé
# Input  : resultat (DataFrame) — une ligne par modalité (ex. sortie de Q1)
#          groupe (str) — colonne des modalités (ex. "dep")
#          valeur (str) — indicateur porté par la hauteur des barres
#          titre (str), top_n (int) — nombre de modalités affichées
#          couleur (str | None) — second indicateur porté par la couleur
#          libelles (Mapping | None) — {colonne: libellé lisible}
# Output : Figure Plotly — barres triées par valeur décroissante
# Note   : contrairement à tracer_comptage, cette fonction ne compte rien : elle
#          trace un tableau déjà agrégé, donc aussi des taux ou des indicateurs
#          normalisés (accidents pour 100 000 habitants).
def tracer_classement(
    resultat: pd.DataFrame,
    groupe: str,
    valeur: str,
    titre: str,
    top_n: int = 20,
    couleur: str | None = None,
    libelles: Mapping | None = None,
) -> go.Figure:
    colonnes = [groupe, valeur] + ([couleur] if couleur else [])
    _exiger_colonnes(resultat, colonnes)
    if top_n < 1:
        raise ValueError("top_n doit être supérieur ou égal à 1.")

    # Les modalités sans valeur (ex. territoire sans population) ne sont pas classées
    donnees = resultat.dropna(subset=[valeur]).nlargest(top_n, valeur).copy()
    if donnees.empty:
        raise ValueError(f"Aucune valeur disponible pour {valeur!r}.")
    donnees[groupe] = en_texte(donnees[groupe])

    graphique = px.bar(
        donnees,
        x=groupe,
        y=valeur,
        color=couleur,
        title=titre,
        labels=dict(libelles or {}),
        category_orders={groupe: donnees[groupe].tolist()},
        color_continuous_scale=ECHELLE_GRAVITE,
        color_discrete_sequence=[COULEUR_SERIE],
    )
    # Axe catégoriel : "75" et "2A" sont des codes, pas des nombres
    graphique.update_xaxes(type="category", automargin=True)
    return _finaliser(graphique)


# Fonction : superposer un volume et un taux pour chaque modalité
# Input  : resultat (DataFrame) — une ligne par modalité, dans l'ordre voulu
#          groupe (str) — colonne des modalités (ex. "tranche_horaire")
#          volume (str) — colonne tracée en barres (axe de gauche)
#          taux (str) — colonne en pourcentage tracée en ligne (axe de droite)
#          titre (str), libelle_volume (str), libelle_taux (str)
# Output : Figure Plotly — deux panneaux alignés : volume en haut (bleu),
#          taux en bas (rouge), chacun avec sa propre échelle
# Note   : sert à montrer qu'un comptage n'est pas un niveau de risque (D-021) :
#          les deux séries varient souvent en sens inverse. Deux panneaux plutôt
#          qu'un double axe (révision du 28/11) : l'alignement de deux échelles
#          sur un même graphique est arbitraire et suggère une corrélation.
def tracer_volume_et_taux(
    resultat: pd.DataFrame,
    groupe: str,
    volume: str,
    taux: str,
    titre: str,
    libelle_volume: str = "Nombre d'accidents",
    libelle_taux: str = "Part d'accidents mortels (%)",
) -> go.Figure:
    _exiger_colonnes(resultat, [groupe, volume, taux])
    if resultat.empty:
        raise ValueError("Le tableau à tracer est vide.")
    modalites = en_texte(resultat[groupe])

    from plotly.subplots import make_subplots

    graphique = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.14,
                              subplot_titles=[libelle_volume, libelle_taux])
    graphique.add_trace(
        go.Bar(x=modalites, y=resultat[volume], name=libelle_volume,
               marker_color=COULEUR_SERIE,
               hovertemplate="%{x} : %{y:,.0f}<extra></extra>"),
        row=1, col=1,
    )
    graphique.add_trace(
        go.Bar(x=modalites, y=resultat[taux], name=libelle_taux,
               marker_color=COULEUR_AGGRAVANT,
               text=[f"{valeur:.1f} %".replace(".", ",") for valeur in resultat[taux]],
               textposition="outside", cliponaxis=False,
               hovertemplate="%{x} : %{y:.2f} %<extra></extra>"),
        row=2, col=1,
    )
    graphique.update_layout(title=titre, height=560, showlegend=False)
    graphique.update_yaxes(ticksuffix=" %", rangemode="tozero", row=2, col=1)
    graphique.update_annotations(font={"size": 13, "color": COULEUR_AXE}, x=0, xanchor="left")
    graphique.update_xaxes(type="category", automargin=True)
    return _finaliser(graphique)


# ---------------------------------------------------------------------
# Q2 — motifs fréquents (ajouté par Adrian, cf. docs/repartition.md)
# ---------------------------------------------------------------------

# Encodage divergent : le lift a un vrai point neutre en 1 (le risque de base).
# Rouge au-dessus, bleu en dessous, gris sur la bascule. Paire validée sur les
# six contrôles du système de couleurs : écart perceptuel 21,6 en vision des
# couleurs déficiente (cible ≥ 8), 32,3 en vision normale (plancher 15),
# contraste ≥ 3:1 sur fond blanc.
COULEUR_AGGRAVANT = "#ec4647"       # palette validée le 28/11 (cf. en-tête)
COULEUR_PROTECTEUR = "#257de0"
COULEUR_REFERENCE = "#8c8c8c"


# Fonction : comparer le lift des règles d'association d'une requête de motifs
# Input  : regles (DataFrame) — colonnes circonstances, lift, confidence et,
#              si disponibles, accidents_mortels et accidents_concernes
#          titre (str)
#          top_n (int) — nombre de règles affichées, réparties entre les deux
#              extrêmes : la moitié la plus aggravante et la moitié la plus
#              protectrice. Montrer les deux pôles est le propre d'un encodage
#              divergent ; ne garder que le haut masquerait la moitié du résultat
# Output : Figure Plotly — barres horizontales, repère vertical sur le lift 1
# Note   : barres HORIZONTALES parce que les libellés de circonstances sont des
#          phrases ("Chaussée=Normale + Zone=Hors agglomération") : à la
#          verticale, ils se chevauchent ou sont tronqués.
#          La couleur suit le SENS de la règle (aggravante ou protectrice), pas
#          son rang : filtrer la table ne repeint donc aucune barre.
def tracer_regles_mortalite(
    regles: pd.DataFrame,
    titre: str,
    top_n: int = 16,
) -> go.Figure:
    _exiger_colonnes(regles, ["circonstances", "lift", "confidence"])
    if regles.empty:
        raise ValueError("Aucune règle à tracer.")
    if top_n < 2:
        raise ValueError("top_n doit être supérieur ou égal à 2.")

    classees = regles.sort_values("lift")
    if len(classees) > top_n:
        moitie = top_n // 2
        classees = pd.concat([classees.head(moitie), classees.tail(top_n - moitie)])

    graphique = go.Figure()
    groupes = (
        ("Aggrave (lift > 1)", classees["lift"] > 1, COULEUR_AGGRAVANT),
        # « lift ≤ 1 » et non « < 1 » : le test inclut l'égalité, et une règle
        # exactement neutre doit rester affichée plutôt que disparaître.
        ("N'aggrave pas (lift ≤ 1)", classees["lift"] <= 1, COULEUR_PROTECTEUR),
    )
    for nom, selection, couleur in groupes:
        part = classees.loc[selection]
        if part.empty:
            continue
        # Les deux effectifs ensemble : « 4 041 accidents » seul se lisait comme
        # le total, alors que c'était le nombre de MORTELS (corrigé le 26/11).
        if {"accidents_mortels", "accidents_concernes"}.issubset(part.columns):
            survol = [
                f"{100 * confiance:.1f} % de mortels<br>"
                f"{int(mortels):,} mortels sur {int(concernes):,} accidents"
                .replace(",", " ")
                for confiance, mortels, concernes in zip(
                    part["confidence"], part["accidents_mortels"], part["accidents_concernes"]
                )
            ]
        else:
            survol = [f"{100 * confiance:.1f} % de mortels" for confiance in part["confidence"]]
        graphique.add_trace(
            go.Bar(
                x=part["lift"],
                y=part["circonstances"],
                orientation="h",
                name=nom,
                marker_color=couleur,
                customdata=survol,
                hovertemplate="%{y}<br>lift %{x:.2f}<br>%{customdata}<extra></extra>",
            )
        )

    # Le repère du risque de base : sans lui, un lift de 1,1 se lit comme un
    # résultat alors qu'il ne dit presque rien.
    graphique.add_vline(
        x=1,
        line={"color": COULEUR_REFERENCE, "width": 2, "dash": "dash"},
        annotation={"text": "risque de base", "font": {"color": COULEUR_REFERENCE}},
    )
    # Hauteur proportionnelle au nombre de barres : à hauteur fixe, seize
    # modalités sont écrasées et leurs libellés se chevauchent.
    graphique.update_layout(
        title=titre,
        xaxis_title="Lift (facteur multiplicatif sur le risque de base)",
        yaxis_title="",
        height=max(360, 34 * len(classees) + 150),
        margin={"l": 10, "r": 30},      # automargin étend la gauche pour les libellés
    )
    graphique.update_yaxes(type="category", automargin=True)
    return _finaliser(graphique, horizontal=True)


# ---------------------------------------------------------------------
# Q3 — prévision temporelle (ajouté par Richard, cf. docs/repartition.md)
# ---------------------------------------------------------------------

COULEUR_SERIE = "#257de0"     # bleu du volume, le même dans tout le projet


# Fonction : tracer la décomposition d'une série en quatre panneaux
# Input  : decomposition (DataFrame) — colonnes observe, tendance, saison,
#              residu, indexées par date (sortie de q3_forecasting.decomposer)
#          titre (str)
# Output : Figure Plotly — quatre panneaux empilés, axe des dates partagé
# Note   : chaque panneau a SA propre échelle verticale. Sur une échelle
#          commune, la saisonnalité (± 800 accidents) serait écrasée par le
#          niveau de la série (≈ 4 500).
def tracer_decomposition(decomposition: pd.DataFrame, titre: str) -> go.Figure:
    from plotly.subplots import make_subplots

    panneaux = {
        "observe": "Série observée",
        "tendance": "Tendance",
        "saison": "Saisonnalité",
        "residu": "Résidu",
    }
    _exiger_colonnes(decomposition, list(panneaux))
    graphique = make_subplots(
        rows=4, cols=1, shared_xaxes=True, vertical_spacing=0.05,
        subplot_titles=list(panneaux.values()),
    )
    for ligne, colonne in enumerate(panneaux, start=1):
        trace = (
            go.Bar(x=decomposition.index, y=decomposition[colonne],
                   marker_color=COULEUR_SERIE, name=panneaux[colonne])
            if colonne == "residu"      # un résidu se lit comme un écart à 0
            else go.Scatter(x=decomposition.index, y=decomposition[colonne],
                            mode="lines", line={"color": COULEUR_SERIE},
                            name=panneaux[colonne])
        )
        graphique.add_trace(trace, row=ligne, col=1)
    graphique.update_layout(title=titre, height=760, showlegend=False)
    return _finaliser(graphique)


# Fonction : tracer l'ACF et la PACF côte à côte, avec leur borne à 95 %
# Input  : retards (DataFrame) — colonnes retard, acf, pacf, borne
#              (sortie de q3_forecasting.autocorrelations)
#          titre (str)
# Output : Figure Plotly — deux panneaux en bâtons, bornes en pointillés
# Note   : la borne ± 1,96 / √n est ce qui sépare un pic réel du bruit : un
#          bâton qui reste dans la bande ne justifie aucun terme du modèle.
def tracer_acf_pacf(retards: pd.DataFrame, titre: str) -> go.Figure:
    from plotly.subplots import make_subplots

    _exiger_colonnes(retards, ["retard", "acf", "pacf", "borne"])
    graphique = make_subplots(
        rows=1, cols=2, shared_yaxes=True,
        subplot_titles=["ACF (autocorrélation)", "PACF (autocorrélation partielle)"],
    )
    borne = float(retards["borne"].iloc[0])
    for colonne, mesure in enumerate(["acf", "pacf"], start=1):
        graphique.add_trace(
            go.Bar(x=retards["retard"], y=retards[mesure], width=0.3,
                   marker_color=COULEUR_SERIE, name=mesure.upper()),
            row=1, col=colonne,
        )
        for signe in (1, -1):
            graphique.add_hline(
                y=signe * borne, line={"color": COULEUR_REFERENCE, "dash": "dash"},
                row=1, col=colonne,
            )
    graphique.update_xaxes(title_text="Retard (mois)", dtick=6)
    graphique.update_layout(title=titre, showlegend=False, height=380)
    return _finaliser(graphique)


# Fonction : tracer une série observée et sa prévision avec intervalle
# Input  : historique (Series) — valeurs observées, indexées par date
#          prevision (DataFrame) — colonnes prevision, bas, haut, indexées
#              par date (sortie de q3_forecasting.prevoir_sarima / prevoir_futur)
#          titre (str), libelle_y (str)
# Output : Figure Plotly — observé en trait plein, prévision en pointillés,
#          intervalle en bande grisée
# Note   : sert aux deux usages de Q3. Si l'historique couvre la période
#          prévue (test 2025), on voit directement l'écart prévision / réel ;
#          sinon (2026), la prévision prolonge l'historique.
#          La bande est tracée en premier pour rester sous les courbes.
def tracer_prevision(
    historique: pd.Series,
    prevision: pd.DataFrame,
    titre: str,
    libelle_y: str = "Accidents corporels par mois",
) -> go.Figure:
    _exiger_colonnes(prevision, ["prevision", "bas", "haut"])
    graphique = go.Figure()
    if prevision["bas"].notna().all():
        graphique.add_trace(go.Scatter(
            x=list(prevision.index) + list(prevision.index[::-1]),
            y=list(prevision["haut"]) + list(prevision["bas"][::-1]),
            fill="toself", fillcolor="rgba(140, 140, 140, 0.25)",
            line={"width": 0}, hoverinfo="skip", name="Intervalle à 95 %",
        ))
    graphique.add_trace(go.Scatter(
        x=historique.index, y=historique, mode="lines",
        line={"color": COULEUR_SERIE, "width": 2}, name="Observé",
    ))
    graphique.add_trace(go.Scatter(
        x=prevision.index, y=prevision["prevision"], mode="lines+markers",
        line={"color": COULEUR_AGGRAVANT, "width": 2, "dash": "dash"},
        name="Prévision",
    ))
    graphique.update_layout(
        title=titre, yaxis_title=libelle_y, xaxis_title="",
        hovermode="x unified",
    )
    return _finaliser(graphique)


# Fonction : tracer le profil saisonnier en écart au mois moyen
# Input  : profil (DataFrame) — colonnes libelle et ecart_pct
#              (sortie de q3_forecasting.profil_saisonnier)
#          titre (str)
# Output : Figure Plotly — 12 barres de janvier à décembre, autour de 0
# Note   : encodage divergent comme pour Q2 : rouge au-dessus du mois moyen,
#          bleu en dessous. Le zéro a un sens (le mois moyen), d'où le repère.
def tracer_profil_saisonnier(profil: pd.DataFrame, titre: str) -> go.Figure:
    _exiger_colonnes(profil, ["libelle", "ecart_pct"])
    couleurs = [
        COULEUR_AGGRAVANT if ecart > 0 else COULEUR_PROTECTEUR
        for ecart in profil["ecart_pct"]
    ]
    graphique = go.Figure(go.Bar(
        x=profil["libelle"], y=profil["ecart_pct"], marker_color=couleurs,
        hovertemplate="%{x} : %{y:+.1f} %<extra></extra>",
    ))
    graphique.add_hline(y=0, line={"color": COULEUR_REFERENCE, "width": 1})
    graphique.update_layout(
        title=titre, yaxis_title="Écart au mois moyen", showlegend=False,
    )
    graphique.update_yaxes(ticksuffix=" %")
    graphique.update_xaxes(type="category")
    return _finaliser(graphique)


# ---------------------------------------------------------------------
# Dashboard — vues de synthèse (ajouté par Richard, base du dashboard :
# Oussama). Ces figures ne servent qu'à des tables déjà agrégées de
# data/final/ : elles ne recalculent aucun résultat.
# ---------------------------------------------------------------------

# Fonction : tracer le total annuel d'une série mensuelle
# Input  : serie (Series) — valeurs mensuelles indexées par date
#          titre (str), libelle_y (str)
#          annees_marquees (Sequence[int]) — années hors profil, en gris
#              (ex. 2020 et 2021, confinements : D-016)
# Output : Figure Plotly — une barre par année, étiquetée de son total
# Note   : une année grisée n'est pas une erreur de données : c'est le rappel
#          visuel qu'elle ne se compare pas directement aux autres.
def tracer_totaux_annuels(
    serie: pd.Series,
    titre: str,
    libelle_y: str = "Accidents corporels",
    annees_marquees: Sequence[int] = (),
) -> go.Figure:
    if serie.empty:
        raise ValueError("La série est vide.")
    totaux = serie.groupby(pd.DatetimeIndex(serie.index).year).sum()
    couleurs = [
        COULEUR_REFERENCE if annee in set(annees_marquees) else COULEUR_SERIE
        for annee in totaux.index
    ]
    graphique = go.Figure(go.Bar(
        x=[str(annee) for annee in totaux.index],
        y=totaux.to_numpy(),
        marker_color=couleurs,
        text=[f"{valeur:,.0f}".replace(",", " ") for valeur in totaux],
        textposition="outside",
        hovertemplate="%{x} : %{y:,.0f}<extra></extra>",
    ))
    graphique.update_layout(title=titre, yaxis_title=libelle_y, showlegend=False)
    graphique.update_xaxes(type="category")
    # Marge au-dessus des barres pour que les étiquettes ne soient pas coupées
    graphique.update_yaxes(range=[0, 1.15 * float(totaux.max())])
    return _finaliser(graphique)


ECHELLE_MORTALITE_MAX = 15       # % : borne haute de la couleur de la carte Q4
ETIQUETTES_PAR_EXTREME = 6     # points nommés : les 6 plus gros volumes et les 6 plus forts taux


# Fonction : croiser le volume et la gravité de chaque modalité en nuage de points
# Input  : resultat (DataFrame) — une ligne par modalité (ex. q1_departements.csv)
#          groupe (str) — colonne des modalités, affichée au survol
#          volume (str) — effectif, en abscisse (échelle logarithmique)
#          taux (str) — pourcentage, en ordonnée
#          titre (str)
#          reference (float | None) — taux de base, tracé en pointillés
#          libelles (Mapping | None) — {colonne: libellé lisible}
# Output : Figure Plotly — un point par modalité
# Note   : abscisse LOGARITHMIQUE : de 19 à 33 000 accidents selon le
#          département, une échelle linéaire écraserait 90 % des points à gauche.
#          Ce graphique montre ce que le classement seul cache : les départements
#          qui comptent le plus d'accidents sont souvent les MOINS graves (D-021).
def tracer_volume_gravite(
    resultat: pd.DataFrame,
    groupe: str,
    volume: str,
    taux: str,
    titre: str,
    reference: float | None = None,
    libelles: Mapping | None = None,
) -> go.Figure:
    _exiger_colonnes(resultat, [groupe, volume, taux])
    donnees = resultat.dropna(subset=[volume, taux]).copy()
    donnees = donnees.loc[donnees[volume] > 0]
    if donnees.empty:
        raise ValueError("Aucune modalité à placer.")
    donnees[groupe] = en_texte(donnees[groupe])
    noms = dict(libelles or {})
    # Étiquettes sélectives (révision du 28/11) : une étiquette sur chacun des
    # ~100 points les rend illisibles. On nomme les extrêmes, les plus gros volumes
    # et les plus forts taux ; le survol nomme tous les points.
    nommes = set(donnees.nlargest(ETIQUETTES_PAR_EXTREME, volume).index)
    nommes |= set(donnees.nlargest(ETIQUETTES_PAR_EXTREME, taux).index)
    etiquettes = [nom if index in nommes else "" for index, nom in donnees[groupe].items()]

    graphique = go.Figure(go.Scatter(
        x=donnees[volume],
        y=donnees[taux],
        mode="markers+text",
        text=etiquettes,
        customdata=donnees[groupe],
        textposition="top center",
        textfont={"size": 11, "color": COULEUR_AXE},
        marker={"color": COULEUR_SERIE, "size": 10, "opacity": 0.8,
                "line": {"color": "white", "width": 1}},
        hovertemplate=(
            f"{noms.get(groupe, groupe)} %{{customdata}}<br>"
            f"{noms.get(volume, volume)} : %{{x:,.0f}}<br>"
            f"{noms.get(taux, taux)} : %{{y:.2f}} %<extra></extra>"
        ),
    ))
    if reference is not None:
        graphique.add_hline(
            y=reference,
            line={"color": COULEUR_REFERENCE, "width": 2, "dash": "dash"},
            annotation={"text": f"moyenne {reference:.2f} %".replace(".", ","),
                        "font": {"color": COULEUR_REFERENCE}},
        )
    graphique.update_layout(
        title=titre,
        xaxis_title=noms.get(volume, volume) + " (échelle logarithmique)",
        yaxis_title=noms.get(taux, taux),
        showlegend=False,
    )
    graphique.update_xaxes(type="log")
    graphique.update_yaxes(ticksuffix=" %", rangemode="tozero")
    return _finaliser(graphique)


# Fonction : tracer l'effet du seuil de support sur le nombre de règles utiles
# Input  : balayage (DataFrame) — colonnes support_minimal, regles_vers_cible
#              et, si disponible, accidents_mortels_minimum (q2_balayage_support.csv)
#          titre (str)
#          support_retenu (float | None) — seuil choisi, signalé par un repère
# Output : Figure Plotly — courbe du nombre de règles vers la mortalité
# Note   : axe des supports INVERSÉ, du plus exigeant au plus permissif, pour
#          se lire comme on a procédé : on abaisse le seuil jusqu'à obtenir assez
#          de règles, sans descendre sous un effectif de mortels défendable.
def tracer_balayage_support(
    balayage: pd.DataFrame,
    titre: str,
    support_retenu: float | None = None,
) -> go.Figure:
    _exiger_colonnes(balayage, ["support_minimal", "regles_vers_cible"])
    if balayage.empty:
        raise ValueError("Le balayage est vide.")
    donnees = balayage.sort_values("support_minimal", ascending=False)
    if "accidents_mortels_minimum" in donnees.columns:
        survol = [
            f"au moins {int(mortels):,} accidents mortels par règle".replace(",", " ")
            for mortels in donnees["accidents_mortels_minimum"]
        ]
    else:
        survol = [""] * len(donnees)

    graphique = go.Figure(go.Scatter(
        x=donnees["support_minimal"],
        y=donnees["regles_vers_cible"],
        mode="lines+markers+text",
        text=donnees["regles_vers_cible"],
        textposition="top left",
        line={"color": COULEUR_SERIE, "width": 3},
        customdata=survol,
        hovertemplate="support ≥ %{x}<br>%{y} règles<br>%{customdata}<extra></extra>",
    ))
    if support_retenu is not None:
        graphique.add_vline(
            x=support_retenu,
            line={"color": COULEUR_AGGRAVANT, "width": 2, "dash": "dash"},
        )
        # Sur un axe logarithmique, une annotation se place en log10 de la
        # valeur (la ligne, elle, en valeur brute) : sans cela, l'étiquette
        # s'affichait loin de sa ligne.
        graphique.add_annotation(
            x=np.log10(support_retenu), y=1, yref="paper", yanchor="bottom",
            text=f"seuil retenu : {support_retenu:g}".replace(".", ","),
            showarrow=False, font={"color": COULEUR_AGGRAVANT},
        )
    graphique.update_layout(
        title=titre,
        xaxis_title="Support minimal (part des accidents couverts par la règle)",
        yaxis_title="Règles vers « accident mortel »",
        showlegend=False,
    )
    # Graduations aux seuils testés seulement : sur un axe logarithmique, Plotly
    # affiche sinon des « 2, 9, 8, 7… » intermédiaires illisibles.
    supports = donnees["support_minimal"].tolist()
    graphique.update_xaxes(type="log", autorange="reversed", tickvals=supports,
                           ticktext=[f"{valeur:g}".replace(".", ",") for valeur in supports])
    return _finaliser(graphique)


# Fonction : comparer l'erreur de plusieurs modèles, période par période
# Input  : evaluation (DataFrame) — colonnes modèle, période et la métrique
#              (q3_evaluation.csv)
#          metrique (str) — ex. "MAE", "RMSE", "MAPE (%)"
#          titre (str)
# Output : Figure Plotly — barres groupées : une couleur par modèle
# Note   : la première couleur va au modèle retenu, la grise à la référence
#          naïve : c'est la question posée (le modèle fait-il mieux que rien ?).
def tracer_comparaison_erreurs(
    evaluation: pd.DataFrame,
    metrique: str,
    titre: str,
) -> go.Figure:
    _exiger_colonnes(evaluation, ["modèle", "période", metrique])
    if evaluation.empty:
        raise ValueError("L'évaluation est vide.")
    couleurs = [COULEUR_SERIE, COULEUR_REFERENCE, COULEUR_AGGRAVANT, COULEUR_PROTECTEUR]

    graphique = go.Figure()
    for rang, (modele, lignes) in enumerate(evaluation.groupby("modèle", sort=False)):
        graphique.add_trace(go.Bar(
            x=lignes["période"].astype(str),
            y=lignes[metrique],
            name=modele,
            marker_color=couleurs[rang % len(couleurs)],
            text=[f"{valeur:.1f}" for valeur in lignes[metrique]],
            textposition="outside",
            hovertemplate=f"{modele}<br>%{{x}} : %{{y:.1f}}<extra></extra>",
        ))
    graphique.update_layout(
        title=titre,
        barmode="group",
        yaxis_title=metrique + " (plus bas = meilleur)",
    )
    graphique.update_xaxes(type="category")
    return _finaliser(graphique)


# Fonction : tracer des effets estimés avec leur intervalle de confiance
# Input  : effets (DataFrame) — colonnes mois, effet, bas, haut et, si
#              disponibles, effet_pct et p_valeur (q3_effets_confinement.csv)
#          titre (str), libelle_y (str)
# Output : Figure Plotly — une barre par effet, moustaches = intervalle
# Note   : un intervalle qui ne croise pas 0 signale un effet distinct du
#          bruit ; d'où le repère horizontal sur 0.
def tracer_effets_estimes(
    effets: pd.DataFrame,
    titre: str,
    libelle_y: str = "Accidents en moins dans le mois",
) -> go.Figure:
    _exiger_colonnes(effets, ["mois", "effet", "bas", "haut"])
    if effets.empty:
        raise ValueError("Aucun effet à tracer.")
    details = []
    for _, ligne in effets.iterrows():
        morceaux = [f"intervalle [{ligne['bas']:,.0f} ; {ligne['haut']:,.0f}]"]
        if "effet_pct" in effets.columns:
            morceaux.append(f"{ligne['effet_pct']:+.1f} % du niveau attendu")
        if "p_valeur" in effets.columns:
            morceaux.append(f"p = {ligne['p_valeur']:.4f}")
        details.append("<br>".join(morceaux).replace(",", " "))

    graphique = go.Figure(go.Bar(
        x=effets["mois"].astype(str),
        y=effets["effet"],
        marker_color=[COULEUR_PROTECTEUR if effet < 0 else COULEUR_AGGRAVANT
                      for effet in effets["effet"]],
        error_y={
            "type": "data",
            "symmetric": False,
            "array": effets["haut"] - effets["effet"],
            "arrayminus": effets["effet"] - effets["bas"],
            "color": COULEUR_AXE,
        },
        customdata=details,
        hovertemplate="%{x} : %{y:,.0f}<br>%{customdata}<extra></extra>",
    ))
    graphique.add_hline(y=0, line={"color": COULEUR_REFERENCE, "width": 1})
    graphique.update_layout(title=titre, yaxis_title=libelle_y, showlegend=False)
    graphique.update_xaxes(type="category")
    return _finaliser(graphique)


# Fonction : afficher les clusters Q4 sur une carte interactive
# Input  : clusters (DataFrame) — centroïde, effectifs et taux de mortalité
# Output : Figure Plotly — un point par cluster, taille = volume, couleur = mortalité
# Note   : carte « geo » en SVG (révision du 28/11, Richard) plutôt que scatter_map :
#          scatter_map a besoin de WebGL et télécharge son fond de carte sur
#          Internet, si bien que l'export HTML, preuve de fonctionnement exigée,
#          restait vide hors ligne. Les contours de la carte geo sont intégrés à
#          Plotly. La couleur s'arrête à ECHELLE_MORTALITE_MAX % : au-delà, la
#          teinte la plus sombre, sinon les quelques clusters à 20-28 % écrasent
#          l'échelle et tous les autres paraissent pâles. Les plus petits clusters
#          sont dessinés en dernier, pour ne pas disparaître sous les grands.
def tracer_clusters_q4(clusters: pd.DataFrame) -> go.Figure:
    colonnes = [
        "cluster",
        "lat",
        "long",
        "nombre_accidents",
        "nombre_accidents_mortels",
        "taux_mortalite_accidents_pct",
    ]
    _exiger_colonnes(clusters, colonnes)
    if clusters.empty:
        raise ValueError("Aucun cluster à afficher.")
    coordonnees = clusters[["lat", "long"]].to_numpy(dtype=float)
    if not np.isfinite(coordonnees).all():
        raise ValueError("Les centres des clusters doivent être finis.")
    if (clusters["nombre_accidents"] <= 0).any():
        raise ValueError("Chaque cluster doit contenir au moins un accident.")
    if (
        (clusters["taux_mortalite_accidents_pct"] < 0).any()
        or (clusters["taux_mortalite_accidents_pct"] > 100).any()
    ):
        raise ValueError("Le taux de mortalité doit être compris entre 0 et 100.")

    graphique = px.scatter_geo(
        clusters.sort_values("nombre_accidents", ascending=False),
        lat="lat",
        lon="long",
        size="nombre_accidents",
        size_max=34,
        color="taux_mortalite_accidents_pct",
        range_color=(0, ECHELLE_MORTALITE_MAX),
        hover_name="cluster",
        hover_data={
            "nombre_accidents": ":,",
            "nombre_accidents_mortels": ":,",
            "taux_mortalite_accidents_pct": ":.2f",
            "lat": ":.3f",
            "long": ":.3f",
        },
        height=680,
        title="Clusters spatiaux d'accidents — métropole",
        color_continuous_scale=ECHELLE_GRAVITE,
        labels={
            "nombre_accidents": "Accidents",
            "nombre_accidents_mortels": "Accidents mortels",
            "taux_mortalite_accidents_pct": "Mortalité (%)",
            "lat": "Latitude",
            "long": "Longitude",
        },
    )
    graphique.update_traces(marker={"opacity": 0.85, "line": {"color": "white", "width": 0.6}})
    graphique.update_geos(
        scope="europe", resolution=50, projection_type="mercator",
        lataxis_range=[41.2, 51.3], lonaxis_range=[-5.2, 9.8],
        showland=True, landcolor="#f6f7f9", showocean=True, oceancolor="#eef3f8",
        showcountries=True, countrycolor=COULEUR_LIGNE_AXE,
        showcoastlines=True, coastlinecolor=COULEUR_LIGNE_AXE, showlakes=False,
        bgcolor="white",
    )
    graphique.update_layout(coloraxis_colorbar={
        "title": "Mortalité", "ticksuffix": " %",
        "tickvals": [0, 5, 10, 15], "ticktext": ["0 %", "5 %", "10 %", "≥ 15 %"]})
    return _finaliser(graphique)
