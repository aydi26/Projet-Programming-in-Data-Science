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


# Option HDBSCAN (fiche Q4 §10, point 2) — tests ajoutés par Richard le 28/11
def test_q4_hdbscan_retrouve_les_deux_amas_et_trace_sa_methode():
    resultat = q4.analyser_accidents(
        accidents_synthetiques(), eps_km=None, min_samples=4,
        methode="hdbscan", min_cluster_size=5,
    )
    mesures = resultat["evaluation"].set_index("métrique")["valeur"]

    assert resultat["clusters"]["nombre_accidents"].tolist() == [8, 8]
    assert int(mesures["nombre_points_bruit"]) == 1
    # La ligne min_cluster_size remplace eps_km : le dashboard s'en sert pour
    # savoir quelle méthode a produit la table.
    assert int(mesures["min_cluster_size"]) == 5
    assert "eps_km" not in mesures.index


def test_q4_dbscan_garde_les_lignes_d_evaluation_d_origine():
    """Les tables DBSCAN déjà publiées doivent rester identiques."""
    resultat = q4.analyser_accidents(accidents_synthetiques(), 0.2, 4)

    assert resultat["evaluation"]["métrique"].tolist() == [
        "nombre_accidents", "nombre_accidents_mortels", "taux_mortalite_base_pct",
        "nombre_clusters", "nombre_points_bruit", "part_bruit_pct",
        "silhouette_haversine", "silhouette_reference_permutation",
        "nombre_points_silhouette", "eps_km", "min_samples", "random_seed",
    ]


@pytest.mark.parametrize(
    ("methode", "min_cluster_size"),
    [("kmeans", 5), ("hdbscan", None), ("hdbscan", 1), ("hdbscan", 2.5)],
)
def test_q4_refuse_une_methode_ou_une_taille_invalide(methode, min_cluster_size):
    with pytest.raises(ValueError):
        q4.analyser_accidents(
            accidents_synthetiques(), 0.2, 4,
            methode=methode, min_cluster_size=min_cluster_size,
        )


# Cache des étiquettes (démo du notebook final) — tests ajoutés par Richard le 28/11
def test_q4_cache_relit_les_etiquettes_sans_refaire_le_clustering(tmp_path, monkeypatch):
    cache = tmp_path / "q4_etiquettes.npz"
    premier = q4.analyser_accidents(accidents_synthetiques(), 0.2, 4, cache=cache)
    assert cache.exists()

    # Si le cache est relu, le modèle n'est jamais ajusté.
    def refuser(*args, **kwargs):
        raise AssertionError("le clustering a été recalculé malgré le cache")
    monkeypatch.setattr(q4.DBSCAN, "fit_predict", refuser)
    second = q4.analyser_accidents(accidents_synthetiques(), 0.2, 4, cache=cache)

    pd.testing.assert_frame_equal(premier["clusters"], second["clusters"])
    pd.testing.assert_frame_equal(premier["evaluation"], second["evaluation"])


def test_q4_cache_ignore_si_un_parametre_change(tmp_path, monkeypatch):
    cache = tmp_path / "q4_etiquettes.npz"
    q4.analyser_accidents(accidents_synthetiques(), 0.2, 4, cache=cache)

    appels = []
    original = q4.DBSCAN.fit_predict
    def compter(self, *args, **kwargs):
        appels.append(self.eps)
        return original(self, *args, **kwargs)
    monkeypatch.setattr(q4.DBSCAN, "fit_predict", compter)

    q4.analyser_accidents(accidents_synthetiques(), 0.25, 4, cache=cache)
    q4.analyser_accidents(accidents_synthetiques(), 0.25, 3, cache=cache)

    # Chaque changement de paramètre impose un nouveau calcul.
    assert len(appels) == 2


def test_mesurer_etendue_clusters_donne_le_rayon_median_en_km():
    # Deux accidents à 0,1° de latitude du centre (0, 0) : 11,12 km chacun.
    accidents = pd.DataFrame({
        "lat": [0.1, -0.1, 0.0, 45.0],
        "long": [0.0, 0.0, 0.0, 5.0],
        "accident_mortel": [True, False, False, False],
    })
    etiquettes = np.array([0, 0, 0, -1])
    resultat = {
        "accidents": accidents,
        "etiquettes": etiquettes,
        "clusters": q4.agreger_clusters(accidents, etiquettes),
    }

    etendue = q4.mesurer_etendue_clusters(resultat)

    assert etendue["cluster"].tolist() == [0]
    assert etendue["rayon_median_km"].iloc[0] == pytest.approx(11.12, abs=0.01)
    assert etendue["nombre_accidents"].iloc[0] == 3


def test_resumer_mortalite_par_etendue_regroupe_par_classe_de_rayon():
    etendue = pd.DataFrame({
        "cluster": [0, 1, 2],
        "nombre_accidents": [100, 300, 100],
        "nombre_accidents_mortels": [1, 3, 20],
        "rayon_median_km": [0.5, 1.9, 12.0],
    })

    resume = q4.resumer_mortalite_par_etendue(etendue)

    assert resume["nombre_clusters"].tolist() == [2, 0, 0, 1]
    assert resume["nombre_accidents"].tolist() == [400, 0, 0, 100]
    assert resume["taux_mortalite_accidents_pct"].iloc[0] == pytest.approx(1.0)
    assert resume["taux_mortalite_accidents_pct"].iloc[3] == pytest.approx(20.0)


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
