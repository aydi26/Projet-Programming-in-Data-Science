"""
Tests de la requête d'agrégation Q1.

Pilote : Oussama — Copilote : Adrian.
"""

import sys
from pathlib import Path

import pandas as pd

racine_projet = Path(__file__).resolve().parents[1]
if str(racine_projet) not in sys.path:
    sys.path.insert(0, str(racine_projet))

from src import q1_aggregation


def test_aggregate_accidents_by_department():
    """Le nombre d'accidents, les morts et le taux mortel sont cohérents."""
    accidents = pd.DataFrame({
        "dep": ["59", "59", "75", "75", "75"],
        "Num_Acc": ["A", "B", "C", "D", "E"],
        "accident_mortel": [True, False, False, True, False],
    })

    result = q1_aggregation.aggregate_accidents_by_department(accidents)
    nord = result.loc[result["dep"] == "59"].iloc[0]
    paris = result.loc[result["dep"] == "75"].iloc[0]

    assert nord["nombre_accidents"] == 2
    assert nord["nombre_accidents_mortels"] == 1
    assert nord["taux_mortalite_accidents_pct"] == 50.0
    assert paris["nombre_accidents"] == 3
    assert paris["nombre_accidents_mortels"] == 1


def test_add_population_normalization():
    """Le taux est calculé pour 100 000 habitants avec les mêmes clés INSEE."""
    aggregation = pd.DataFrame({
        "dep": ["59", "75"],
        "nombre_accidents": [200, 100],
        "nombre_accidents_mortels": [10, 5],
        "taux_mortalite_accidents_pct": [5.0, 5.0],
    })
    population = pd.DataFrame({
        "dep": ["59", "75"],
        "population": [2_000_000, 1_000_000],
    })

    result = q1_aggregation.add_population_normalization(aggregation, population)

    assert result.set_index("dep").loc["59", "taux_accidents_pour_100k"] == 10.0
    assert result.set_index("dep").loc["75", "taux_accidents_pour_100k"] == 10.0


def test_run_q1_calcule_le_taux_annuel_moyen():
    """Avec la population, le taux cumulé est ramené à une année moyenne."""
    accidents = pd.DataFrame({
        "dep": ["59", "59", "59", "59"],
        "Num_Acc": ["A", "B", "C", "D"],
        "accident_mortel": [True, False, False, False],
        "an": [2024, 2024, 2025, 2025],
    })
    population = pd.DataFrame({"dep": ["59"], "population": [100_000]})

    result, population_available = q1_aggregation.run_q1(accidents, population)

    assert population_available
    assert result.loc[0, "taux_accidents_pour_100k"] == 4.0
    assert result.loc[0, "taux_annuel_moyen_pour_100k"] == 2.0
