"""
Tests des métriques de src/evaluation.py.

Pilote : Richard — Copilote : Adrian.
Valeurs attendues calculées à la main : chaque test dit d'où vient son chiffre.
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

racine_projet = Path(__file__).resolve().parents[1]
if str(racine_projet) not in sys.path:
    sys.path.insert(0, str(racine_projet))

from src import evaluation as ev

MOIS = pd.date_range("2025-01-01", periods=4, freq="MS")


# Fonction : fabriquer une série mensuelle de 4 mois
# Input  : valeurs (list[float])
# Output : Series — indexée sur MOIS
def serie(valeurs):
    return pd.Series(valeurs, index=MOIS, dtype=float)


def test_mae_rmse_mape_sur_un_exemple_calcule_a_la_main():
    """Erreurs de 10, 10, 10 et 30 sur des valeurs de 100 et 200."""
    reel = serie([100, 100, 200, 200])
    prevu = serie([110, 90, 210, 170])

    assert ev.mae(reel, prevu) == pytest.approx(15.0)            # (10+10+10+30) / 4
    assert ev.rmse(reel, prevu) == pytest.approx(300 ** 0.5)     # √((100+100+100+900) / 4)
    assert ev.mape(reel, prevu) == pytest.approx(10.0)           # (10+10+5+15) / 4 %


def test_rmse_depasse_mae_quand_une_erreur_domine():
    """Le carré pénalise davantage une grosse erreur isolée."""
    reel = serie([100, 100, 100, 100])

    regulier = serie([110, 90, 110, 90])        # 4 erreurs de 10
    concentre = serie([100, 100, 100, 140])     # 1 erreur de 40, même MAE

    assert ev.mae(reel, regulier) == ev.mae(reel, concentre) == 10
    assert ev.rmse(reel, concentre) > ev.rmse(reel, regulier)


def test_les_metriques_refusent_des_dates_decalees():
    """Comparer deux séries décalées d'un mois donnerait une erreur fausse."""
    reel = serie([100, 100, 100, 100])
    decalee = pd.Series([100.0] * 4, index=MOIS + pd.offsets.MonthBegin(1))

    with pytest.raises(ValueError, match="mêmes dates"):
        ev.mae(reel, decalee)


def test_mape_refuse_une_valeur_reelle_nulle():
    with pytest.raises(ValueError, match="vaut 0"):
        ev.mape(serie([0, 100, 100, 100]), serie([10, 100, 100, 100]))


def test_couverture_compte_les_valeurs_dans_l_intervalle():
    """3 valeurs sur 4 dans l'intervalle, bornes comprises."""
    reel = serie([100, 120, 150, 200])
    bas = serie([90, 120, 100, 100])
    haut = serie([110, 130, 150, 180])

    assert ev.couverture(reel, bas, haut) == 75.0


def test_comparer_range_les_scores_par_modele_et_periode():
    scores = {
        ("naïf", "2025"): {"MAE": 1.0},
        ("SARIMA", "2025"): {"MAE": 2.0},
    }

    tableau = ev.comparer(scores)

    assert tableau.loc[("SARIMA", "2025"), "MAE"] == 2.0
    assert list(tableau.index.names) == ["modèle", "période"]


def test_part_bruit_compte_les_etiquettes_moins_un():
    assert ev.part_bruit([0, 0, 1, -1, -1]) == 40.0


@pytest.mark.parametrize("etiquettes", [[], [[0, 1]], [0, None, 1]])
def test_part_bruit_refuse_un_vecteur_vide_mal_forme_ou_incomplet(etiquettes):
    with pytest.raises(ValueError):
        ev.part_bruit(etiquettes)


def test_silhouette_haversine_exclut_le_bruit():
    import numpy as np
    from sklearn.metrics import silhouette_score

    degres = np.array([
        [48.0000, 2.0000], [48.0002, 2.0000], [48.0000, 2.0002],
        [48.0200, 2.0200], [48.0202, 2.0200], [48.0200, 2.0202],
        [49.0000, 3.0000],
    ])
    coordonnees = np.radians(degres)
    etiquettes = np.array([0, 0, 0, 1, 1, 1, -1])

    mesure = ev.silhouette_haversine(coordonnees, etiquettes, taille=20)
    attendue = silhouette_score(
        coordonnees[:-1], etiquettes[:-1], metric="haversine"
    )

    assert mesure == pytest.approx(attendue)


def test_silhouette_reference_permutation_est_reproductible():
    import numpy as np

    rng = np.random.default_rng(42)
    premiers = np.column_stack((
        0.8 + rng.normal(0, 0.0001, 20),
        0.03 + rng.normal(0, 0.0001, 20),
    ))
    seconds = np.column_stack((
        0.81 + rng.normal(0, 0.0001, 20),
        0.04 + rng.normal(0, 0.0001, 20),
    ))
    coordonnees = np.vstack((premiers, seconds))
    etiquettes = np.array([0] * len(premiers) + [1] * len(seconds))

    premiere = ev.silhouette_reference_permutation(
        coordonnees, etiquettes, taille=30, random_seed=17
    )
    seconde = ev.silhouette_reference_permutation(
        coordonnees, etiquettes, taille=30, random_seed=17
    )

    assert premiere == seconde


def test_silhouette_refuse_un_seul_cluster_non_bruite():
    import numpy as np

    with pytest.raises(ValueError, match="au moins deux clusters"):
        ev.silhouette_haversine(
            np.radians([[48, 2], [48.001, 2], [48.002, 2], [48.003, 2], [49, 3]]),
            [0, 0, 0, 0, -1],
        )


def test_les_metriques_acceptent_des_dates_stockees_en_unites_differentes():
    """Mêmes dates en microsecondes (Parquet) et en nanosecondes (date_range)."""
    reel = pd.Series([100.0] * 4, index=MOIS.as_unit("us"))
    prevu = pd.Series([110.0] * 4, index=MOIS.as_unit("ns"))

    assert ev.mae(reel, prevu) == 10.0
