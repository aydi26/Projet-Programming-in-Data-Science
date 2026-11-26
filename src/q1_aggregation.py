"""
q1_aggregation.py — Requête d'agrégation Q1 du projet BAAC.

Question métier traitée (fiche Q1, docs/decisions.md) :
    « Où et quand les accidents corporels sont-ils les plus nombreux, et
      sont-ils aussi les plus graves ? »

Pilote : Oussama — Copilote : Adrian.

Usage : python -m src.q1_aggregation
"""

import sys
from pathlib import Path

# Permet aussi de résoudre src lorsque le module est lancé directement.
racine_projet = Path(__file__).resolve().parents[1]
if str(racine_projet) not in sys.path:
    sys.path.insert(0, str(racine_projet))

import pandas as pd

from src.data_loading import get_path, load_config, load_insee_population
from src.feature_engineering import tranche_horaire


# Fonction : charger la table accidents nettoyée
# Input  : processed_path (str | Path) — chemin du fichier accidents.parquet
#          config (dict | None) — si fourni, le chemin vient de paths.processed,
#              comme pour Q2 et Q3 ; sinon, processed_path est utilisé
# Output : DataFrame — une ligne par accident
def load_accidents(processed_path="data/processed/accidents.parquet", config=None):
    if config is not None:
        processed_path = Path(get_path(config, "processed")) / "accidents.parquet"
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


# Fonction : vérifier la cohérence des résultats de Q1
# Input  : par_departement (DataFrame) — sortie de run_q1
#          par_tranche (DataFrame) — sortie de aggregate_accidents_by_time_band
#          accidents (DataFrame) — la table d'origine
# Output : None — lève une AssertionError au premier problème détecté
# Note   : mêmes principes que verifier_q2 et verifier_q3 : aucun accident
#          perdu ni compté deux fois, et des indicateurs cohérents entre eux.
def verifier_q1(par_departement, par_tranche, accidents):
    total = len(accidents)
    mortels = int(accidents["accident_mortel"].sum())

    for nom, table in (("département", par_departement), ("tranche horaire", par_tranche)):
        # Chaque accident est compté une fois et une seule.
        assert table["nombre_accidents"].sum() == total, (
            f"par {nom} : {table['nombre_accidents'].sum()} accidents pour {total} en table"
        )
        assert table["nombre_accidents_mortels"].sum() == mortels, (
            f"par {nom} : accidents mortels non conservés"
        )
        # Les parts se complètent, et un taux de mortalité reste un pourcentage.
        assert abs(table["part_accidents_pct"].sum() - 100) < 1e-9
        assert table["taux_mortalite_accidents_pct"].between(0, 100).all()

    assert par_departement["dep"].is_unique, "département en double"

    # Un taux pour 100 000 habitants n'existe que là où la population existe.
    if "population" in par_departement.columns:
        sans_population = par_departement["population"].isna()
        assert par_departement.loc[sans_population, "taux_accidents_pour_100k"].isna().all()
        assert par_departement.loc[~sans_population, "taux_accidents_pour_100k"].notna().all()

    print(f"\n  contrôles de Q1 : OK ({len(par_departement)} départements, "
          f"{len(par_tranche)} tranches horaires, {total} accidents)")


# Fonction : écrire les résultats de Q1 pour le dashboard
# Input  : par_departement (DataFrame), par_tranche (DataFrame), config (dict)
# Output : dict — {nom: Path} des fichiers écrits
# Note   : dans data/final/, comme Q2 et Q3 : petites tables destinées au
#          dashboard (D-024, CONTRIBUTING §7). lineterminator="\n" : sous
#          Windows, pandas écrirait du CRLF alors que le dépôt impose LF.
def ecrire_resultats(par_departement, par_tranche, config):
    dossier = Path(get_path(config, "final"))
    tables = {
        "q1_departements": par_departement,
        "q1_tranches_horaires": par_tranche.astype({"tranche_horaire": "string"}),
    }
    chemins = {}
    for nom, table in tables.items():
        chemin = dossier / f"{nom}.csv"
        table.to_csv(
            chemin, index=False, encoding="utf-8", float_format="%.4f",
            lineterminator="\n",
        )
        print(f"  écrit {chemin.name:<28} {len(table):>4} lignes  "
              f"{chemin.stat().st_size / 1024:6.1f} Ko")
        chemins[nom] = chemin
    return chemins


# Exécution directe (python -m src.q1_aggregation).
if __name__ == "__main__":
    cfg = load_config("config/config.yaml")

    print("=" * 70)
    print("Q1 AGRÉGATION — par département (avec population INSEE) et par tranche horaire")
    print("=" * 70)
    accidents = load_accidents(config=cfg)
    try:
        population = load_insee_population(cfg, download=True)
    except (RuntimeError, FileNotFoundError, KeyError) as erreur:
        print(f"  population INSEE indisponible ({erreur}) : taux pour 100 000 non calculés")
        population = None

    par_departement, population_disponible = run_q1(accidents, population)
    par_tranche = aggregate_accidents_by_time_band(accidents)

    colonnes = ["dep", "nombre_accidents", "taux_mortalite_accidents_pct"]
    print("\n  5 premiers départements en volume :")
    print(par_departement[colonnes].head().round(2).to_string(index=False))
    if population_disponible:
        normalise = par_departement.dropna(subset=["population"])
        print("\n  5 premiers en accidents par an pour 100 000 habitants :")
        print(normalise.nlargest(5, "taux_annuel_moyen_pour_100k")[
            ["dep", "nombre_accidents", "taux_annuel_moyen_pour_100k"]
        ].round(1).to_string(index=False))
        sans = par_departement.loc[par_departement["population"].isna(), "dep"].tolist()
        print(f"  sans population INSEE : {sans}")
    print("\n  par tranche horaire :")
    print(par_tranche.round(2).to_string(index=False))

    verifier_q1(par_departement, par_tranche, accidents)
    print("\nÉcriture dans data/final/ :")
    ecrire_resultats(par_departement, par_tranche, cfg)