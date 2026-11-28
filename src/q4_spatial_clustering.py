"""
q4_spatial_clustering.py — Requête spatiale Q4 : clustering des accidents.

DBSCAN ou HDBSCAN est appliqué aux coordonnées métropolitaines en distance
haversine. La méthode et les paramètres proviennent de config/config.yaml ;
leurs valeurs restent provisoires jusqu'à validation de la fiche Q4.

Pilote : Clément — Copilote : Richard (cf. docs/repartition.md)
Option HDBSCAN (fiche Q4 §10, point 2) et mesure de l'étendue des clusters
ajoutées par Richard le 28/11, en l'absence de Clément. La méthode se choisit
par analysis.spatial_clustering.method : config.yaml propose "hdbscan"
(D-031, à confirmer le 30/11) ; "dbscan" redonne les tables de la PR #41.
Sans clé method, le module garde DBSCAN.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

racine_projet = Path(__file__).resolve().parents[1]
if str(racine_projet) not in sys.path:
    sys.path.insert(0, str(racine_projet))

import numpy as np
import pandas as pd
import sklearn
from sklearn.cluster import DBSCAN, HDBSCAN

from src.data_loading import get_path, load_config
from src.evaluation import (
    part_bruit,
    silhouette_haversine,
    silhouette_reference_permutation,
)


RAYON_TERRE_KM = 6371.0
TAILLE_ECHANTILLON_SILHOUETTE = 1500
METHODES = ("dbscan", "hdbscan")
COLONNES_ENTREE = [
    "lat", "long", "dep", "accident_mortel", "coordonnees_suspectes",
]
COLONNES_CLUSTERS = [
    "cluster",
    "lat",
    "long",
    "nombre_accidents",
    "nombre_accidents_mortels",
    "taux_mortalite_accidents_pct",
]
COLONNES_EVALUATION = ["métrique", "valeur"]


# Fonction : charger les colonnes nécessaires aux accidents
# Input  : config (dict) — configuration issue de load_config
# Output : DataFrame — données de data/processed/accidents.parquet
def charger_accidents(config: dict) -> pd.DataFrame:
    chemin = Path(get_path(config, "processed")) / "accidents.parquet"
    if not chemin.exists():
        raise FileNotFoundError(
            f"{chemin} absent. Exécutez python -m src.data_cleaning pour "
            "régénérer les tables nettoyées."
        )
    return pd.read_parquet(chemin, columns=COLONNES_ENTREE)


# Fonction : garder les accidents métropolitains valides pour la carte
# Input  : accidents (DataFrame) — colonnes de COLONNES_ENTREE
# Output : DataFrame — accidents métropolitains, coordonnées suspectes exclues
def filtrer_accidents_metropolitains(accidents: pd.DataFrame) -> pd.DataFrame:
    manquantes = sorted(set(COLONNES_ENTREE) - set(accidents.columns))
    if manquantes:
        raise ValueError(f"Colonnes requises absentes : {manquantes}.")

    dep = accidents["dep"].astype("string").str.strip().str.upper()
    code_metropole = dep.str.fullmatch(
        r"(?:0[1-9]|[1-8][0-9]|9[0-5]|2A|2B)", na=False
    )
    resultat = accidents.loc[code_metropole].copy()
    if resultat.empty:
        raise ValueError("Aucun accident métropolitain dans les données reçues.")

    suspectes = resultat["coordonnees_suspectes"]
    if suspectes.isna().any():
        raise ValueError("coordonnees_suspectes contient une valeur manquante.")
    if not pd.api.types.is_bool_dtype(suspectes):
        if (
            not pd.api.types.is_numeric_dtype(suspectes)
            or not suspectes.isin([0, 1]).all()
        ):
            raise ValueError("coordonnees_suspectes doit être booléen.")
    resultat = resultat.loc[~suspectes.astype(bool)].copy()
    if resultat.empty:
        raise ValueError("Aucun accident métropolitain ne reste après exclusion.")

    mortels = resultat["accident_mortel"]
    if mortels.isna().any():
        raise ValueError("accident_mortel contient une valeur manquante.")
    if not pd.api.types.is_bool_dtype(mortels):
        if (
            not pd.api.types.is_numeric_dtype(mortels)
            or not mortels.isin([0, 1]).all()
        ):
            raise ValueError("accident_mortel doit être booléen ou codé par 0/1.")
    resultat["accident_mortel"] = mortels.astype(bool).to_numpy()

    coordonnees = resultat[["lat", "long"]].apply(pd.to_numeric, errors="coerce")
    valeurs = coordonnees.to_numpy(dtype=float)
    if not np.isfinite(valeurs).all():
        raise ValueError("Les coordonnées restantes doivent être présentes et finies.")
    latitudes = valeurs[:, 0]
    longitudes = valeurs[:, 1]
    if ((latitudes < -90) | (latitudes > 90)).any():
        raise ValueError("Latitude hors de l'intervalle [-90, 90].")
    if ((longitudes < -180) | (longitudes > 180)).any():
        raise ValueError("Longitude hors de l'intervalle [-180, 180].")
    resultat["lat"] = latitudes
    resultat["long"] = longitudes
    return resultat.reset_index(drop=True)


# Fonction : agréger les accidents non-bruités par cluster
# Input  : accidents (DataFrame) — données déjà filtrées
#          etiquettes (ndarray) — une étiquette DBSCAN par accident
# Output : DataFrame — une ligne par cluster, avec centroïde sphérique et taux
def agreger_clusters(
    accidents: pd.DataFrame, etiquettes: np.ndarray
) -> pd.DataFrame:
    if len(accidents) != len(etiquettes):
        raise ValueError("Il faut une étiquette DBSCAN par accident.")

    rattaches = etiquettes != -1
    if not rattaches.any():
        return pd.DataFrame(columns=COLONNES_CLUSTERS)

    latitude = np.radians(accidents["lat"].to_numpy(dtype=float))
    longitude = np.radians(accidents["long"].to_numpy(dtype=float))
    points = accidents.loc[rattaches, ["accident_mortel"]].copy()
    points["cluster"] = etiquettes[rattaches].astype(int)
    points["_fatal"] = points["accident_mortel"].astype("int64")
    points["_x"] = np.cos(latitude[rattaches]) * np.cos(longitude[rattaches])
    points["_y"] = np.cos(latitude[rattaches]) * np.sin(longitude[rattaches])
    points["_z"] = np.sin(latitude[rattaches])

    groupes = points.groupby("cluster", sort=True, observed=True).agg(
        nombre_accidents=("_fatal", "size"),
        nombre_accidents_mortels=("_fatal", "sum"),
        _x=("_x", "mean"),
        _y=("_y", "mean"),
        _z=("_z", "mean"),
    )
    norme = np.sqrt(groupes["_x"] ** 2 + groupes["_y"] ** 2 + groupes["_z"] ** 2)
    if (norme < 1e-12).any():
        raise ValueError("Centroïde sphérique indéfini pour au moins un cluster.")

    groupes["lat"] = np.degrees(
        np.arctan2(groupes["_z"], np.hypot(groupes["_x"], groupes["_y"]))
    )
    groupes["long"] = np.degrees(np.arctan2(groupes["_y"], groupes["_x"]))
    groupes["taux_mortalite_accidents_pct"] = (
        100
        * groupes["nombre_accidents_mortels"]
        / groupes["nombre_accidents"]
    )
    groupes.index.name = "cluster"
    return (
        groupes.reset_index()[COLONNES_CLUSTERS]
        .astype({
            "cluster": "int64",
            "nombre_accidents": "int64",
            "nombre_accidents_mortels": "int64",
            "lat": "float64",
            "long": "float64",
            "taux_mortalite_accidents_pct": "float64",
        })
    )


# Fonction : construire le modèle de clustering demandé
# Input  : methode (str) — "dbscan" ou "hdbscan"
#          eps_km (float | None) — rayon de DBSCAN, en km (ignoré par HDBSCAN)
#          min_samples (int) — voisins exigés autour d'un point dense
#          min_cluster_size (int | None) — taille minimale d'un cluster HDBSCAN
# Output : estimateur scikit-learn, en distance haversine sur des radians
# Note   : DBSCAN applique UN rayon partout. HDBSCAN estime la densité de chaque
#          zone ; un cluster doit tenir sur au moins min_cluster_size accidents.
#          C'est la « méthode adaptée aux densités variables » du §10 de la fiche.
def construire_modele(methode, eps_km, min_samples, min_cluster_size=None):
    if methode == "dbscan":
        if (
            isinstance(eps_km, bool)
            or not isinstance(eps_km, (int, float, np.integer, np.floating))
            or not np.isfinite(eps_km)
            or eps_km <= 0
        ):
            raise ValueError("eps_km doit être un nombre fini strictement positif.")
        return DBSCAN(
            eps=float(eps_km) / RAYON_TERRE_KM,
            min_samples=int(min_samples),
            metric="haversine",
            algorithm="ball_tree",
            n_jobs=-1,
        )
    if methode == "hdbscan":
        if (
            isinstance(min_cluster_size, bool)
            or not isinstance(min_cluster_size, (int, np.integer))
            or min_cluster_size < 2
        ):
            raise ValueError("min_cluster_size doit être un entier d'au moins 2.")
        return HDBSCAN(
            min_cluster_size=int(min_cluster_size),
            min_samples=int(min_samples),
            metric="haversine",
            algorithm="ball_tree",
            n_jobs=-1,
            copy=True,          # ne modifie pas les coordonnées reçues (défaut futur de sklearn)
        )
    raise ValueError(f"Méthode inconnue : {methode!r}. Choisir parmi {METHODES}.")


# Cache des étiquettes — ajouté par Richard le 28/11 pour la démo du notebook final
# Fonction : résumer tout ce qui détermine les étiquettes du clustering
# Input  : coordonnees_rad (ndarray) — latitudes/longitudes en radians
#          methode (str), eps_km (float | None), min_samples (int),
#          min_cluster_size (int | None) — paramètres du modèle
# Output : str — empreinte SHA-256 ; elle change si une coordonnée, un
#          paramètre ou la version de scikit-learn change
def signature_clustering(coordonnees_rad, methode, eps_km, min_samples, min_cluster_size):
    empreinte = hashlib.sha256()
    parametres = f"{methode}|{eps_km}|{min_samples}|{min_cluster_size}|{sklearn.__version__}"
    empreinte.update(parametres.encode("utf-8"))
    empreinte.update(np.ascontiguousarray(coordonnees_rad, dtype=np.float64).tobytes())
    return empreinte.hexdigest()


# Fonction : relire des étiquettes de clustering déjà calculées
# Input  : cache (Path | None) — fichier .npz ; signature (str) ; nombre (int) —
#          nombre d'accidents attendu
# Output : ndarray | None — les étiquettes si le cache existe et correspond
#          exactement, None sinon (il faut alors recalculer)
def lire_etiquettes_en_cache(cache, signature, nombre):
    if cache is None or not Path(cache).exists():
        return None
    with np.load(cache, allow_pickle=False) as contenu:
        if str(contenu["signature"]) != signature or len(contenu["etiquettes"]) != nombre:
            return None
        print(f"  étiquettes relues depuis {Path(cache).name} (signature identique)")
        return contenu["etiquettes"].copy()


# Fonction : enregistrer les étiquettes de clustering pour les relire plus tard
# Input  : cache (Path | None) — fichier .npz ; None n'écrit rien
#          signature (str), etiquettes (ndarray)
# Output : None
def ecrire_etiquettes_en_cache(cache, signature, etiquettes):
    if cache is None:
        return
    Path(cache).parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache, signature=np.array(signature), etiquettes=etiquettes)


# Fonction : analyser un tableau d'accidents avec DBSCAN ou HDBSCAN
# Input  : accidents (DataFrame), eps_km (float | None), min_samples (int),
#          random_seed (int), methode (str) — "dbscan" par défaut,
#          min_cluster_size (int | None) — requis pour "hdbscan"
#          cache (Path | None) — fichier .npz des étiquettes déjà calculées ;
#              None (défaut) recalcule toujours
# Output : dict — données filtrées, étiquettes, clusters et évaluation
# Note   : q4_evaluation.csv garde exactement les mêmes lignes pour DBSCAN ;
#          pour HDBSCAN, la ligne eps_km est remplacée par min_cluster_size,
#          ce qui permet au dashboard de savoir quelle méthode a produit la table.
#          Le cache n'est relu que si sa signature correspond (cf.
#          signature_clustering) : il évite de refaire 40 à 70 min de HDBSCAN
#          lors de la démo du notebook final, sans changer aucun résultat.
def analyser_accidents(
    accidents: pd.DataFrame,
    eps_km: float | None,
    min_samples: int,
    random_seed: int = 42,
    methode: str = "dbscan",
    min_cluster_size: int | None = None,
    cache: Path | None = None,
) -> dict:
    if (
        isinstance(min_samples, bool)
        or not isinstance(min_samples, (int, np.integer))
        or min_samples < 1
    ):
        raise ValueError("min_samples doit être un entier strictement positif.")
    if (
        isinstance(random_seed, bool)
        or not isinstance(random_seed, (int, np.integer))
        or random_seed < 0
    ):
        raise ValueError("random_seed doit être un entier positif ou nul.")
    modele = construire_modele(methode, eps_km, min_samples, min_cluster_size)

    retenus = filtrer_accidents_metropolitains(accidents)
    coordonnees_rad = np.radians(
        retenus[["lat", "long"]].to_numpy(dtype=np.float64)
    )
    signature = signature_clustering(
        coordonnees_rad, methode, eps_km, min_samples, min_cluster_size
    )
    etiquettes = lire_etiquettes_en_cache(cache, signature, len(retenus))
    if etiquettes is None:
        etiquettes = modele.fit_predict(coordonnees_rad)
        ecrire_etiquettes_en_cache(cache, signature, etiquettes)
    clusters = agreger_clusters(retenus, etiquettes)

    nombre_non_bruites = int(np.count_nonzero(etiquettes != -1))
    silhouette = silhouette_haversine(
        coordonnees_rad,
        etiquettes,
        taille=TAILLE_ECHANTILLON_SILHOUETTE,
        random_seed=int(random_seed),
    )
    reference = silhouette_reference_permutation(
        coordonnees_rad,
        etiquettes,
        taille=TAILLE_ECHANTILLON_SILHOUETTE,
        random_seed=int(random_seed),
    )
    evaluation = pd.DataFrame(
        [
            ("nombre_accidents", len(retenus)),
            ("nombre_accidents_mortels", int(retenus["accident_mortel"].sum())),
            (
                "taux_mortalite_base_pct",
                float(100 * retenus["accident_mortel"].mean()),
            ),
            ("nombre_clusters", int(clusters["cluster"].nunique())),
            ("nombre_points_bruit", int(len(retenus) - nombre_non_bruites)),
            ("part_bruit_pct", part_bruit(etiquettes)),
            ("silhouette_haversine", silhouette),
            ("silhouette_reference_permutation", reference),
            (
                "nombre_points_silhouette",
                min(TAILLE_ECHANTILLON_SILHOUETTE, nombre_non_bruites),
            ),
            (
                ("eps_km", float(eps_km)) if methode == "dbscan"
                else ("min_cluster_size", int(min_cluster_size))
            ),
            ("min_samples", int(min_samples)),
            ("random_seed", int(random_seed)),
        ],
        columns=COLONNES_EVALUATION,
    )
    resultat = {
        "accidents": retenus,
        "etiquettes": etiquettes,
        "clusters": clusters,
        "evaluation": evaluation,
    }
    verifier_q4(resultat)
    return resultat


# Fonction : vérifier la cohérence des résultats Q4
# Input  : resultat (dict) — sortie de analyser_accidents / executer_q4
# Output : None — lève une AssertionError au premier problème détecté
def verifier_q4(resultat: dict) -> None:
    accidents = resultat["accidents"]
    etiquettes = np.asarray(resultat["etiquettes"])
    clusters = resultat["clusters"]
    evaluation = resultat["evaluation"]

    assert clusters.columns.tolist() == COLONNES_CLUSTERS
    assert evaluation.columns.tolist() == COLONNES_EVALUATION
    assert len(etiquettes) == len(accidents)
    assert np.isfinite(etiquettes).all()

    clusters_attendus = np.unique(etiquettes[etiquettes != -1]).astype(int)
    assert clusters["cluster"].is_unique
    assert np.array_equal(
        clusters["cluster"].to_numpy(dtype=int), clusters_attendus
    ), "Les lignes exportées ne correspondent pas aux clusters DBSCAN."
    assert (clusters["nombre_accidents"] > 0).all()
    assert (
        clusters["nombre_accidents_mortels"] <= clusters["nombre_accidents"]
    ).all()
    assert (clusters["nombre_accidents_mortels"] >= 0).all()
    centres = clusters[["lat", "long"]].to_numpy(dtype=float)
    assert np.isfinite(centres).all()
    assert ((centres[:, 0] >= -90) & (centres[:, 0] <= 90)).all()
    assert ((centres[:, 1] >= -180) & (centres[:, 1] <= 180)).all()

    taux_attendus = (
        100
        * clusters["nombre_accidents_mortels"]
        / clusters["nombre_accidents"]
    )
    assert np.allclose(
        clusters["taux_mortalite_accidents_pct"], taux_attendus
    ), "Le taux de mortalité ne correspond pas aux effectifs."
    assert int(clusters["nombre_accidents"].sum()) + int(
        np.count_nonzero(etiquettes == -1)
    ) == len(accidents), "Des accidents ont été perdus ou comptés deux fois."

    mesures = evaluation.set_index("métrique")["valeur"]
    assert mesures.index.is_unique
    assert int(mesures["nombre_accidents"]) == len(accidents)
    assert int(mesures["nombre_accidents_mortels"]) == int(
        accidents["accident_mortel"].sum()
    )
    assert np.isclose(
        mesures["taux_mortalite_base_pct"],
        100 * accidents["accident_mortel"].mean(),
    )
    assert int(mesures["nombre_clusters"]) == len(clusters_attendus)
    assert int(mesures["nombre_points_bruit"]) == int(
        np.count_nonzero(etiquettes == -1)
    )
    assert np.isclose(mesures["part_bruit_pct"], part_bruit(etiquettes))
    assert int(clusters["nombre_accidents_mortels"].sum()) == int(
        (
            accidents["accident_mortel"].to_numpy(dtype=bool)
            & (etiquettes != -1)
        ).sum()
    )
    assert np.isfinite(evaluation["valeur"].to_numpy(dtype=float)).all()


# Étendue des clusters — ajoutée par Richard le 28/11 (fiche Q4, analyse HDBSCAN)
# Fonction : mesurer l'étendue spatiale de chaque cluster
# Input  : resultat (dict) — sortie de analyser_accidents
# Output : DataFrame — une ligne par cluster : effectifs, taux et rayon médian
#          (distance médiane d'un accident au centre de son cluster, en km)
def mesurer_etendue_clusters(resultat: dict) -> pd.DataFrame:
    accidents = resultat["accidents"]
    etiquettes = np.asarray(resultat["etiquettes"])
    clusters = resultat["clusters"].set_index("cluster")
    rattaches = etiquettes != -1

    centres = clusters.loc[etiquettes[rattaches], ["lat", "long"]].to_numpy()
    lat_centre, long_centre = np.radians(centres[:, 0]), np.radians(centres[:, 1])
    lat = np.radians(accidents["lat"].to_numpy(dtype=float)[rattaches])
    long = np.radians(accidents["long"].to_numpy(dtype=float)[rattaches])
    terme = (
        np.sin((lat - lat_centre) / 2) ** 2
        + np.cos(lat_centre) * np.cos(lat) * np.sin((long - long_centre) / 2) ** 2
    )
    distances = 2 * RAYON_TERRE_KM * np.arcsin(np.sqrt(np.clip(terme, 0, 1)))

    rayons = (
        pd.Series(distances, index=etiquettes[rattaches])
        .groupby(level=0).median()
        .rename("rayon_median_km")
    )
    return clusters.join(rayons).reset_index()


# Fonction : comparer la mortalité des clusters selon leur étendue
# Input  : etendue (DataFrame) — sortie de mesurer_etendue_clusters
#          bornes_km (tuple) — limites des classes de rayon médian, en km
# Output : DataFrame — une ligne par classe : clusters, accidents, taux de mortalité
def resumer_mortalite_par_etendue(
    etendue: pd.DataFrame, bornes_km: tuple = (2, 5, 10)
) -> pd.DataFrame:
    bornes = [0, *bornes_km, np.inf]
    noms = [f"moins de {bornes_km[0]} km"]
    noms += [f"{a} à {b} km" for a, b in zip(bornes_km, bornes_km[1:])]
    noms += [f"plus de {bornes_km[-1]} km"]
    classes = pd.cut(etendue["rayon_median_km"], bornes, labels=noms, right=False)
    resume = etendue.groupby(classes, observed=False).agg(
        nombre_clusters=("cluster", "size"),
        nombre_accidents=("nombre_accidents", "sum"),
        nombre_accidents_mortels=("nombre_accidents_mortels", "sum"),
    )
    resume["taux_mortalite_accidents_pct"] = (
        100 * resume["nombre_accidents_mortels"] / resume["nombre_accidents"]
    )
    resume.index.name = "rayon_median"
    return resume.reset_index()


# Fonction : charger la configuration et exécuter Q4 sur le Parquet
# Input  : config (dict | None) — configuration ; None charge config/config.yaml
#          utiliser_cache (bool) — relire les étiquettes de
#              data/processed/q4_etiquettes.npz si elles correspondent exactement
# Output : dict — résultats vérifiés de Q4
def executer_q4(config: dict | None = None, utiliser_cache: bool = False) -> dict:
    if config is None:
        config = load_config(racine_projet / "config" / "config.yaml")

    parametres = config.get("analysis", {}).get("spatial_clustering", {})
    methode = parametres.get("method", "dbscan")
    eps_km = parametres.get("eps_km")
    min_samples = parametres.get("min_samples")
    min_cluster_size = parametres.get("min_cluster_size")
    requis = {"dbscan": eps_km, "hdbscan": min_cluster_size}.get(methode, 0)
    if min_samples is None or requis is None:
        cle = "eps_km" if methode == "dbscan" else "min_cluster_size"
        raise ValueError(
            "Paramètres Q4 absents : renseignez analysis.spatial_clustering."
            f"{cle} et min_samples dans config/config.yaml."
        )

    accidents = charger_accidents(config)
    return analyser_accidents(
        accidents,
        eps_km=eps_km,
        min_samples=min_samples,
        random_seed=config.get("random_seed", 42),
        methode=methode,
        min_cluster_size=min_cluster_size,
        cache=(Path(get_path(config, "processed")) / "q4_etiquettes.npz"
               if utiliser_cache else None),
    )


# Fonction : écrire les deux tables attendues par le dashboard
# Input  : resultat (dict), config (dict)
# Output : dict — chemins des fichiers CSV écrits
def ecrire_resultats(resultat: dict, config: dict) -> dict[str, Path]:
    verifier_q4(resultat)
    dossier = Path(get_path(config, "final"))
    tables = {
        "q4_clusters": resultat["clusters"],
        "q4_evaluation": resultat["evaluation"],
    }
    chemins = {}
    for nom, table in tables.items():
        chemin = dossier / f"{nom}.csv"
        table.to_csv(
            chemin,
            index=False,
            encoding="utf-8",
            float_format="%.6f",
            lineterminator="\n",
        )
        print(
            f"  écrit {chemin.name:<24} {len(table):>6} lignes  "
            f"{chemin.stat().st_size / 1024:6.1f} Ko"
        )
        chemins[nom] = chemin
    return chemins


# Exécution directe : python src/q4_spatial_clustering.py
if __name__ == "__main__":
    configuration = load_config(racine_projet / "config" / "config.yaml")
    sortie = executer_q4(configuration)
    verifier_q4(sortie)

    mesures = sortie["evaluation"].set_index("métrique")["valeur"]
    methode = "HDBSCAN" if "min_cluster_size" in mesures.index else "DBSCAN"
    print(
        f"Q4 ({methode}) — {int(mesures['nombre_accidents']):,} accidents, "
        f"{int(mesures['nombre_clusters']):,} clusters, "
        f"{mesures['part_bruit_pct']:.2f} % de bruit, "
        f"silhouette {mesures['silhouette_haversine']:.4f}"
    )
    ecrire_resultats(sortie, configuration)