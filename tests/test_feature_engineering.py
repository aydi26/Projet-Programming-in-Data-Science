"""
Tests des variables dérivées communes aux 4 requêtes (étape 9).

Pilote : Adrian — Copilote : Oussama.
Ces tests utilisent des données synthétiques et ne nécessitent aucun téléchargement.
Le critère de fin de l'étape 9 demande un contrôle de cohérence par variable créée :
une tranche d'âge, une tranche horaire, le week-end, les jours fériés et la famille
de véhicule ont chacun le leur ci-dessous.
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

racine_projet = Path(__file__).resolve().parents[1]
if str(racine_projet) not in sys.path:
    sys.path.insert(0, str(racine_projet))

from src import feature_engineering as fe


# Fonction : lister les modalités d'une variable catégorielle, manquants compris
# Input  : categorielle (Categorical | Series)
# Output : list — les libellés, un manquant valant None
# Note   : astype("object") rend NaN et non None, et NaN != NaN : sans cette
#          conversion, une comparaison de liste échoue sur les manquants.
def modalites(categorielle):
    valeurs = pd.Series(categorielle).astype("object")
    return [None if pd.isna(valeur) else valeur for valeur in valeurs]


# Trois des onze jours fériés français se calculent depuis Pâques : si ce calcul
# dérive, est_jour_ferie se trompe sans rien signaler.
@pytest.mark.parametrize(
    ("annee", "attendu"),
    [
        (2019, "2019-04-21"),
        (2020, "2020-04-12"),
        (2021, "2021-04-04"),
        (2022, "2022-04-17"),
        (2023, "2023-04-09"),
        (2024, "2024-03-31"),
        (2025, "2025-04-20"),
    ],
)
def test_paques_retrouve_les_dates_connues(annee, attendu):
    """Le comput grégorien est vérifié sur les sept années du périmètre."""
    assert fe.paques(annee) == pd.Timestamp(attendu)


def test_jours_feries_donne_onze_dates_aux_bons_jours_de_semaine():
    """L'Ascension tombe toujours un jeudi, les deux lundis fériés un lundi."""
    feries = fe.jours_feries([2025])

    assert len(feries) == 11
    par_nom = {nom: date for date, nom in feries.items()}
    assert par_nom["Ascension"].day_name() == "Thursday"
    assert par_nom["Lundi de Pâques"].day_name() == "Monday"
    assert par_nom["Lundi de Pentecôte"].day_name() == "Monday"


def test_est_jour_ferie_distingue_un_ferie_d_un_jour_ordinaire():
    """Le 14 juillet et le lundi de Pentecôte sont fériés, le 15 juillet non."""
    dates = pd.to_datetime(["2025-07-14", "2025-07-15", "2025-06-09", None])

    resultat = fe.est_jour_ferie(pd.Series(dates))

    assert resultat.dtype == bool
    assert resultat.tolist() == [True, False, True, False]


def test_est_jour_ferie_ignore_l_heure():
    """La colonne date porte une heure dans certaines tables : elle ne compte pas."""
    dates = pd.Series(pd.to_datetime(["2025-07-14 23:59", "2025-07-14 00:00"]))

    assert fe.est_jour_ferie(dates).tolist() == [True, True]


def test_tranche_age_classe_les_bornes_du_bon_cote():
    """Les bornes sont fermées à droite ; 0 entre bien dans la première tranche."""
    ages = pd.Series([0.0, 17.0, 18.0, 24.0, 25.0, 110.0, None])

    tranches = fe.tranche_age(ages)

    assert modalites(tranches) == [
        "0-17", "0-17", "18-24", "18-24", "25-34", "75-110", None,
    ]
    # Le type ordonné évite d'avoir à réimposer l'ordre à chaque groupby.
    assert tranches.cat.ordered
    assert list(tranches.cat.categories) == fe.LIBELLES_AGE


def test_tranche_horaire_regroupe_les_heures_de_part_et_d_autre_de_minuit():
    """La nuit enjambe minuit : 23h et 0h sont dans la même tranche."""
    heures = pd.Series([23, 0, 3, 8, 12, 17, 20, None], dtype="Int64")

    tranches = fe.tranche_horaire(heures)

    nuit = "Nuit (22h-05h)"
    assert modalites(tranches) == [
        nuit, nuit, nuit,
        "Pointe du matin (06h-09h)",
        "Milieu de journée (10h-15h)",
        "Pointe du soir (16h-19h)",
        "Soirée (20h-21h)",
        None,
    ]
    assert tranches.ordered


def test_tranche_horaire_refuse_une_heure_impossible():
    """Une heure hors de 0-23 ne doit pas devenir une tranche manquante en silence."""
    with pytest.raises(ValueError, match="hors de TRANCHES_HORAIRES"):
        fe.tranche_horaire(pd.Series([24], dtype="Int64"))


def test_est_weekend_ne_compte_que_samedi_et_dimanche():
    """Le vendredi reste en semaine : ses accidents mortels sont à 5,62 %, pas 7 %."""
    jours = pd.Series([0, 4, 5, 6, None], dtype="Int64")

    resultat = fe.est_weekend(jours)

    assert resultat.dtype == bool
    assert resultat.tolist() == [False, False, True, True, False]


def test_famille_vehicule_regroupe_quel_que_soit_le_stockage_du_code():
    """catv arrive en catégorie, parfois relu en décimal ou cadré par des espaces."""
    codes = pd.Series(pd.Categorical(["7", "7.0", " 7", "36", "1", "14"]))

    familles = fe.famille_vehicule(codes)

    assert modalites(familles) == [
        "Voiture", "Voiture", "Voiture", "Quad", "Vélo ou EDP", "Poids lourd",
    ]


def test_famille_vehicule_laisse_manquant_un_code_imprevu():
    """Un code inconnu ne doit pas se cacher dans « Autre », modalité réelle du BAAC."""
    familles = fe.famille_vehicule(pd.Series(["7", "77", None]))

    assert modalites(familles) == ["Voiture", None, None]
    # Le code 99 est « Autre véhicule » dans la notice : lui, est bien classé.
    assert fe.famille_vehicule(pd.Series(["99"]))[0] == "Autre ou indéterminé"


def test_familles_vehicule_couvrent_les_codes_catv_sans_doublon():
    """Un code catv ne peut pas appartenir à deux familles à la fois."""
    codes = [code for liste in fe.FAMILLES_VEHICULE.values() for code in liste]

    assert len(codes) == len(set(codes))


def test_tranches_horaires_couvrent_les_24_heures_une_seule_fois():
    """Aucune heure ne doit être oubliée ni rangée dans deux tranches."""
    couvertes = [h for valeurs in fe.TRANCHES_HORAIRES.values() for h in valeurs]

    assert sorted(couvertes) == list(range(24))


# Fonction utilitaire des deux tests suivants : deux tables minimales enrichies.
def _tables_enrichies():
    accidents = pd.DataFrame({
        "heure": pd.Series([8, 3], dtype="Int64"),
        "jour_semaine": pd.Series([5, 0], dtype="Int64"),
        "date": pd.to_datetime(["2025-07-14", "2025-07-15"]),
    })
    usagers = pd.DataFrame({
        "age": [30.0, None],
        "catv": pd.Categorical(["7", "1"]),
        "heure": pd.Series([8, 3], dtype="Int64"),
        "jour_semaine": pd.Series([5, 0], dtype="Int64"),
        "date": pd.to_datetime(["2025-07-14", "2025-07-15"]),
    })
    return fe.enrichir_accidents(accidents), fe.enrichir_usagers(usagers)


def test_enrichir_ajoute_les_variables_sans_toucher_aux_lignes():
    """L'enrichissement n'ajoute ni ne supprime aucune ligne."""
    accidents, usagers = _tables_enrichies()

    assert len(accidents) == 2 and len(usagers) == 2
    assert accidents["est_weekend"].tolist() == [True, False]
    assert accidents["est_jour_ferie"].tolist() == [True, False]
    assert modalites(usagers["tranche_age"]) == ["25-34", None]
    assert modalites(usagers["famille_vehicule"]) == ["Voiture", "Vélo ou EDP"]


def test_verifier_variables_detecte_une_tranche_desynchronisee():
    """Une tranche d'âge perdue alors que l'âge est renseigné doit lever."""
    accidents, usagers = _tables_enrichies()
    # L'âge reste renseigné, mais sa tranche est effacée : le lien est rompu.
    usagers.loc[0, "tranche_age"] = None

    with pytest.raises(AssertionError, match="tranche_age"):
        fe.verifier_variables(accidents, usagers)
