"""
q1_aggregation.py — Requête d'agrégation Q1 du projet BAAC.

Pilote : Oussama — Copilote : Adrian.
"""

from pathlib import Path

import pandas as pd

from src.feature_engineering import tranche_horaire


# Fonction : charger la table accidents nettoyée
# Input  : processed_path (str | Path) — chemin du fichier accidents.parquet
# Output : DataFrame — une ligne par accident
def load_accidents(processed_path="data/processed/accidents.parquet"):
    processed_path = Path(processed_path)
    if not processed_path.is_absolute():
        project_root = Path(__file__).resolve().parents[1]
        processed_path = project_root / processed_path
    if not processed_path.exists():
        raise FileNotFoundError(
            f"{processed_path} absent. Exécutez python -m src.data_cleaning "
            "pour régénérer les tables nettoyées."
        )
    return pd.read_parquet(processed_path)


# Fonction : agréger les accidents selon une variable de regroupement
# Input  : accidents (DataFrame) — table accidents nettoyée
#          groupe (str) — colonne de regroupement ("dep", "tranche_horaire"…)
# Output : DataFrame — par modalité : nombre d'accidents, part du total,
#          nombre d'accidents mortels et part mortelle des accidents
def aggregate_accidents(accidents, groupe):
    required = {groupe, "Num_Acc", "accident_mortel"}
    missing = required.difference(accidents.columns)
    if missing:
        raise ValueError(f"Colonnes Q1 manquantes : {sorted(missing)}")

    result = (
        accidents.groupby(groupe, observed=True)
        .agg(
            nombre_accidents=("Num_Acc", "size"),
            nombre_accidents_mortels=("accident_mortel", "sum"),
        )
        .reset_index()
    )
    # Part de chaque modalité dans le total des accidents renseignés
    result["part_accidents_pct"] = (
        100 * result["nombre_accidents"] / result["nombre_accidents"].sum()
    )
    result["taux_mortalite_accidents_pct"] = (
        100 * result["nombre_accidents_mortels"]
        / result["nombre_accidents"]
    )
    return result


# Fonction : agréger les accidents par département
# Input  : accidents (DataFrame) — table accidents nettoyée
# Output : DataFrame — une ligne par département, triée par nombre d'accidents
def aggregate_accidents_by_department(accidents):
    result = aggregate_accidents(accidents, "dep")
    return result.sort_values("nombre_accidents", ascending=False).reset_index(drop=True)


# Fonction : agréger les accidents par tranche horaire (variable commune D-021)
# Input  : accidents (DataFrame) — table accidents nettoyée, enrichie ou non
# Output : DataFrame — une ligne par tranche horaire, dans l'ordre de la journée
# Note   : la tranche horaire vient de src/feature_engineering.py ; si la table
#          n'est pas déjà enrichie, on la calcule ici avec la même fonction.
def aggregate_accidents_by_time_band(accidents):
    if "tranche_horaire" not in accidents.columns:
        accidents = accidents.assign(tranche_horaire=tranche_horaire(accidents["heure"]))
    # groupby respecte l'ordre de la catégorie ordonnée : pas de tri à refaire
    return aggregate_accidents(accidents, "tranche_horaire")


# Fonction : ajouter les populations INSEE à l'agrégation
# Input  : aggregation (DataFrame) — résultat par département
#          population (DataFrame) — colonnes ["dep", "population"]
#          n_years (int | None) — nombre d'années couvertes par les accidents
# Output : DataFrame — taux d'accidents pour 100 000 habitants (cumulé sur la
#          période) et, si n_years est fourni, taux annuel moyen pour 100 000
def add_population_normalization(aggregation, population, n_years=None):
    if not {"dep", "population"}.issubset(population.columns):
        raise ValueError("population doit contenir les colonnes dep et population")

    result = aggregation.merge(
        population,
        on="dep",
        how="left",
        validate="many_to_one",
    )
    result["taux_accidents_pour_100k"] = (
        result["nombre_accidents"] * 100_000
        / result["population"]
    )
    if n_years:
        # Les accidents sont cumulés sur plusieurs années alors que la population
        # est celle d'une seule année : on ramène le taux à une année moyenne.
        result["taux_annuel_moyen_pour_100k"] = (
            result["taux_accidents_pour_100k"] / n_years
        )
    return result


# Fonction : exécuter toute la requête Q1
# Input  : accidents (DataFrame)
#          population (DataFrame | None) — donnée INSEE facultative
# Output : tuple (DataFrame agrégé, bool population_disponible)
def run_q1(accidents, population=None):
    result = aggregate_accidents_by_department(accidents)
    if population is not None:
        # Nombre d'années réellement présentes dans les données (7 pour 2019-2025)
        n_years = accidents["an"].nunique() if "an" in accidents.columns else None
        result = add_population_normalization(result, population, n_years=n_years)
        population_available = result["taux_accidents_pour_100k"].notna().any()
    else:
        population_available = False
    return result, population_available