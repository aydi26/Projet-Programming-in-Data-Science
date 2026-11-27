"""
evaluation.py — Métriques et comparaison des modèles (étape 12).

Rôle de ce module : réunir les mesures de qualité utilisées par les requêtes,
pour qu'un même indicateur soit calculé de la même façon partout — dans les
notebooks comme dans le dashboard.

Contenu actuel :
    prévision (Q3) — MAE, RMSE, MAPE, couverture d'un intervalle de prévision

Les autres requêtes ajoutent leurs métriques à la suite, dans une section à
leur nom (Q4 : silhouette, part de bruit ; ML : F1, rappel…).

Pilote : Richard — Copilote : Adrian (cf. docs/repartition.md)
"""

import numpy as np
import pandas as pd
from sklearn.metrics import silhouette_score

# ---------------------------------------------------------------------
# Prévision (Q3)
# ---------------------------------------------------------------------


# Fonction : aligner valeurs réelles et prévues avant de les comparer
# Input  : reel (Series), prevu (Series) — indexées par la même période
# Output : tuple (ndarray, ndarray) — les deux séries, dans le même ordre
# Note   : on compare par INDEX et non par position. Comparer deux tableaux
#          décalés d'un mois donnerait une erreur fausse sans aucun message.
#          Les dates sont comparées une à une, et non par Index.equals : ce
#          dernier juge différents deux index aux MÊMES dates stockées dans des
#          unités différentes (microsecondes du Parquet, nanosecondes de
#          pd.date_range) — constaté le 26/11.
def _aligner(reel, prevu):
    if len(reel) != len(prevu) or (reel.index != prevu.index).any():
        raise ValueError(
            "Valeurs réelles et prévues ne portent pas sur les mêmes dates : "
            f"{len(reel)} contre {len(prevu)} valeurs, premières dates "
            f"{reel.index[:1].tolist()} et {prevu.index[:1].tolist()}."
        )
    if reel.isna().any() or prevu.isna().any():
        raise ValueError("Valeur manquante dans les valeurs réelles ou prévues.")
    return reel.to_numpy(dtype=float), prevu.to_numpy(dtype=float)


# Fonction : erreur absolue moyenne (MAE)
# Input  : reel (Series), prevu (Series)
# Output : float — dans l'unité de la série (ici : accidents par mois)
# Note   : « le modèle se trompe en moyenne de X accidents par mois ».
def mae(reel, prevu):
    r, p = _aligner(reel, prevu)
    return float(np.mean(np.abs(r - p)))


# Fonction : racine de l'erreur quadratique moyenne (RMSE)
# Input  : reel (Series), prevu (Series)
# Output : float — dans l'unité de la série
# Note   : toujours ≥ MAE. L'écart entre les deux grandit quand quelques mois
#          concentrent de grosses erreurs : le carré les pénalise davantage.
def rmse(reel, prevu):
    r, p = _aligner(reel, prevu)
    return float(np.sqrt(np.mean((r - p) ** 2)))


# Fonction : erreur absolue moyenne en pourcentage (MAPE)
# Input  : reel (Series), prevu (Series)
# Output : float — en % de la valeur réelle
# Note   : comparable d'une série à l'autre, contrairement à la MAE. Elle n'est
#          pas définie si une valeur réelle vaut 0 : on refuse plutôt que de
#          rendre l'infini.
def mape(reel, prevu):
    r, p = _aligner(reel, prevu)
    if (r == 0).any():
        raise ValueError("MAPE non définie : une valeur réelle vaut 0.")
    return float(100 * np.mean(np.abs((r - p) / r)))


# Fonction : part des valeurs réelles tombées dans l'intervalle de prévision
# Input  : reel (Series), bas (Series), haut (Series) — bornes de l'intervalle
# Output : float — en % ; vers 95 % pour un intervalle à 95 % bien calibré
# Note   : un intervalle trop étroit donne une couverture faible (le modèle
#          est trop sûr de lui) ; trop large, il couvre tout mais n'aide pas.
def couverture(reel, bas, haut):
    r, b = _aligner(reel, bas)
    _, h = _aligner(reel, haut)
    if (b > h).any():
        raise ValueError("Borne basse supérieure à la borne haute.")
    return float(100 * np.mean((r >= b) & (r <= h)))


# Fonction : calculer d'un coup les métriques d'une prévision
# Input  : reel (Series), prevu (Series)
# Output : dict — {"MAE", "RMSE", "MAPE (%)"}
def mesurer_prevision(reel, prevu):
    return {
        "MAE": mae(reel, prevu),
        "RMSE": rmse(reel, prevu),
        "MAPE (%)": mape(reel, prevu),
    }


# Fonction : rassembler les scores de plusieurs modèles en un tableau
# Input  : scores (dict) — {(modele, periode): dict de métriques}
# Output : DataFrame — une ligne par (modèle, période), une colonne par métrique
def comparer(scores):
    tableau = pd.DataFrame.from_dict(scores, orient="index")
    tableau.index = pd.MultiIndex.from_tuples(tableau.index, names=["modèle", "période"])
    return tableau


# ---------------------------------------------------------------------
# Clustering spatial (Q4)
# ---------------------------------------------------------------------


# Fonction : calculer la part des observations étiquetées comme bruit par DBSCAN
# Input  : etiquettes (array-like) — une étiquette par observation ; -1 = bruit
# Output : float — pourcentage d'observations bruitées
def part_bruit(etiquettes):
    valeurs = np.asarray(etiquettes)
    if valeurs.ndim != 1 or valeurs.size == 0:
        raise ValueError("Les étiquettes doivent former un tableau 1D non vide.")
    if pd.isna(valeurs).any():
        raise ValueError("Les étiquettes ne peuvent pas contenir de valeur manquante.")
    return float(100 * np.count_nonzero(valeurs == -1) / valeurs.size)


# Fonction : préparer un échantillon déterministe des points non-bruités
# Input  : coordonnees (array-like) — latitude/longitude en radians, forme (n, 2)
#          etiquettes (array-like) — étiquettes DBSCAN ; -1 = bruit
#          taille (int), random_seed (int)
# Output : tuple (coordonnées, étiquettes, générateur) — échantillon et RNG avancé
def _echantillon_silhouette(coordonnees, etiquettes, taille, random_seed):
    points = np.asarray(coordonnees, dtype=float)
    labels = np.asarray(etiquettes)

    if points.ndim != 2 or points.shape[1] != 2:
        raise ValueError("Les coordonnées doivent avoir la forme (n, 2).")
    if labels.ndim != 1 or len(labels) != len(points):
        raise ValueError("Il faut une étiquette par paire de coordonnées.")
    if len(points) == 0 or not np.isfinite(points).all():
        raise ValueError("Les coordonnées doivent être non vides et finies.")
    if (
        (np.abs(points[:, 0]) > np.pi / 2).any()
        or (np.abs(points[:, 1]) > np.pi).any()
    ):
        raise ValueError(
            "Les coordonnées en radians doivent respecter les bornes "
            "de latitude et de longitude."
        )
    if pd.isna(labels).any():
        raise ValueError("Les étiquettes ne peuvent pas contenir de valeur manquante.")
    if isinstance(taille, bool) or not isinstance(taille, (int, np.integer)) or taille < 1:
        raise ValueError("La taille de l'échantillon doit être un entier positif.")
    if isinstance(random_seed, bool) or not isinstance(
        random_seed, (int, np.integer)
    ) or random_seed < 0:
        raise ValueError("La graine aléatoire doit être un entier positif ou nul.")

    indices = np.flatnonzero(labels != -1)
    if len(indices) < 3:
        raise ValueError("La silhouette exige au moins trois points non-bruités.")

    rng = np.random.default_rng(int(random_seed))
    indices = rng.choice(indices, size=min(int(taille), len(indices)), replace=False)
    points_echantillon = points[indices]
    labels_echantillon = labels[indices]
    groupes = np.unique(labels_echantillon)
    if len(groupes) < 2 or len(groupes) >= len(labels_echantillon):
        raise ValueError(
            "La silhouette exige au moins deux clusters et moins de clusters "
            "que de points dans l'échantillon."
        )
    return points_echantillon, labels_echantillon, rng


# Fonction : mesurer la silhouette spatiale en distance haversine
# Input  : coordonnees (array-like) — latitude/longitude en radians, forme (n, 2)
#          etiquettes (array-like), taille (int), random_seed (int)
# Output : float — coefficient de silhouette, bruit exclu
def silhouette_haversine(coordonnees, etiquettes, taille=1500, random_seed=42):
    points, labels, _ = _echantillon_silhouette(
        coordonnees, etiquettes, taille, random_seed
    )
    return float(silhouette_score(points, labels, metric="haversine"))


# Fonction : mesurer une silhouette de référence après permutation des étiquettes
# Input  : coordonnees (array-like) — latitude/longitude en radians, forme (n, 2)
#          etiquettes (array-like), taille (int), random_seed (int)
# Output : float — silhouette de labels permutés, bruit exclu
def silhouette_reference_permutation(
    coordonnees, etiquettes, taille=1500, random_seed=42
):
    points, labels, rng = _echantillon_silhouette(
        coordonnees, etiquettes, taille, random_seed
    )
    labels_permutes = rng.permutation(labels)
    return float(silhouette_score(points, labels_permutes, metric="haversine"))
