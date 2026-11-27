"""Tests de Q4 sur des données synthétiques, sans téléchargement."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

racine_projet = Path(__file__).resolve().parents[1]
if str(racine_projet) not in sys.path:
    sys.path.insert(0, str(racine_projet))

from src import q4_spatial_clustering as q4


# Fonction : fabriquer deux amas métropolitains, un point isolé et deux exclusions
# Input  : aucun
# Output : DataFrame — données en degrés, comme dans le Parquet
def accidents_synthetiques():
    lignes = []
    centres = [(48.8566, 2.3522), (48.8566, 2.3722)]
    for lat_centre, long_centre in centres:
        for i in range(8):
            lignes.append({
                "lat": lat_centre + ((i % 4) - 1.5) * 0.00005,
                "long": long_centre + ((i // 4) - 0.5) * 0.00005,
                "dep": "75",
                "accident_mortel": i % 4 == 0,
                "coordonnees_suspectes": False,
            })

    lignes.extend([
        {
            "lat": 48.90,
            "long": 2.42,
            "dep": "75",
            "accident_mortel": False,
            "coordonnees_suspectes": False,
        },
        {
            "lat": 200.0,
            "long": 200.0,
            "dep": "75",
            "accident_mortel": True,
            "coordonnees_suspectes": True,
        },
        {
            "lat": -21.0,
            "long": 55.0,
            "dep": "974",
            "accident_mortel": False,
            "coordonnees_suspectes": False,
        },
    ])
    return pd.DataFrame(lignes)


def test_filtrer_accidents_exclut_outre_mer_et_coordonnees_suspectes():
    retenus = q4.filtrer_accidents_metropolitains(accidents_synthetiques())

    assert len(retenus) == 17
    assert retenus["dep"].eq("75").all()
    assert not retenus["coordonnees_suspectes"].any()
    assert np.isfinite(retenus[["lat", "long"]].to_numpy()).all()


def test_q4_retrouve_deux_amas_et_compte_le_bruit():
    resultat = q4.analyser_accidents(
        accidents_synthetiques(),
        eps_km=0.2,
        min_samples=4,
        random_seed=42,
    )
    mesures = resultat["evaluation"].set_index("métrique")["valeur"]

    assert resultat["clusters"]["nombre_accidents"].tolist() == [8, 8]
    assert int(mesures["nombre_accidents"]) == 17
    assert int(mesures["nombre_clusters"]) == 2
    assert int(mesures["nombre_points_bruit"]) == 1
    assert mesures["part_bruit_pct"] == pytest.approx(100 / 17)
    assert resultat["clusters"]["long"].iloc[1] > resultat["clusters"]["long"].iloc[0]
    assert resultat["clusters"]["taux_mortalite_accidents_pct"].tolist() == [
        25.0, 25.0,
    ]


@pytest.mark.parametrize(
    ("eps_km", "min_samples"),
    [(0, 5), (0.2, 0), (0.2, 2.5)],
)
def test_q4_refuse_des_parametres_invalides(eps_km, min_samples):
    with pytest.raises(ValueError):
        q4.analyser_accidents(
            accidents_synthetiques(), eps_km, min_samples, random_seed=42
        )


def test_verifier_q4_detecte_un_taux_incoherent():
    resultat = q4.analyser_accidents(
        accidents_synthetiques(), eps_km=0.2, min_samples=4
    )
    resultat["clusters"].loc[0, "taux_mortalite_accidents_pct"] = 99.0

    with pytest.raises(AssertionError, match="taux de mortalité"):
        q4.verifier_q4(resultat)


def test_ecrire_resultats_produit_les_deux_csv_en_lf(tmp_path):
    resultat = q4.analyser_accidents(
        accidents_synthetiques(), eps_km=0.2, min_samples=4
    )
    config = {"_root": tmp_path, "paths": {"final": "data/final"}}

    chemins = q4.ecrire_resultats(resultat, config)

    assert set(chemins) == {"q4_clusters", "q4_evaluation"}
    assert pd.read_csv(chemins["q4_clusters"]).columns.tolist() == q4.COLONNES_CLUSTERS
    assert pd.read_csv(chemins["q4_evaluation"]).columns.tolist() == q4.COLONNES_EVALUATION
    for chemin in chemins.values():
        assert b"\r\n" not in chemin.read_bytes()
