"""
Tests du nettoyage des données BAAC.

Pilote : Oussama — Copilote : Clément.
Ces tests utilisent des données synthétiques et ne nécessitent aucun téléchargement.
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

racine_projet = Path(__file__).resolve().parents[1]
if str(racine_projet) not in sys.path:
    sys.path.insert(0, str(racine_projet))

from src import data_cleaning


def test_codes_manquants_retient_les_codes_configures():
    """Les codes textuels sont normalisés sans inclure le code réel 0."""
    config = {"missing_values": [-1, "N/A", "", "."]}

    codes = data_cleaning.codes_manquants(config)

    assert codes == {"-1", "N/A", "", "."}
    assert "0" not in codes


@pytest.mark.parametrize(
    ("serie", "codes", "attendu"),
    [
        (pd.Series(["0", "-1", "N/A"]), {"-1", "N/A"}, [False, True, True]),
        (pd.Series(["59", None, ""]), {"", "-1"}, [False, True, True]),
    ],
)
def test_est_non_renseigne_combine_nan_et_codes(serie, codes, attendu):
    """Les NaN et les codes sont traités comme deux mécanismes complémentaires."""
    resultat = data_cleaning.est_non_renseigne(serie, codes)

    assert resultat.tolist() == attendu


def test_retirer_espaces_nettoie_tous_identifiants():
    """Les espaces insécables ne doivent pas casser les clés de jointure."""
    serie = pd.Series(["2025\u00a000000001", " 2025 00000002 ", "202500000003"])

    resultat = data_cleaning.retirer_espaces(serie)

    assert resultat.tolist() == [
        "202500000001",
        "202500000002",
        "202500000003",
    ]


def test_normaliser_departement_preserve_codes_specials():
    """Les départements 1 à 9 passent sur deux chiffres; 2A/2B/971 restent lisibles."""
    serie = pd.Series(["1", "01", "2A", "971", "988"])

    resultat = data_cleaning.normaliser_departement(serie)

    assert resultat.tolist() == ["01", "01", "2A", "971", "988"]


def test_en_nombre_convertit_decimal_et_espaces():
    """Les décimales à virgule, espaces et valeurs manquantes sont normalisés."""
    serie = pd.Series(["48,8566", "1 000", "-1", "#ERREUR"])

    resultat = data_cleaning.en_nombre(serie, {"-1"})

    assert resultat.iloc[:2].tolist() == [48.8566, 1000.0]
    assert pd.isna(resultat.iloc[2])
    assert pd.isna(resultat.iloc[3])


@pytest.mark.parametrize(
    ("serie", "mini", "maxi", "attendu", "ecartees"),
    [
        (pd.Series([1.0, 5.0, 10.0, None]), 5.0, 8.0, [None, 5.0, None, None], 2),
        (pd.Series([40.0, 50.0, 60.0]), None, 50.0, [40.0, 50.0, None], 1),
    ],
)
def test_borner_mesure_rend_aberrantes_manquantes(
    serie, mini, maxi, attendu, ecartees
):
    """Le bornage invalide une valeur sans supprimer la ligne."""
    resultat, nombre_ecartes = data_cleaning.borner_mesure(
        serie, mini=mini, maxi=maxi
    )

    assert nombre_ecartes == ecartees
    assert resultat.dropna().tolist() == [
        valeur for valeur in attendu if valeur is not None
    ]
    assert resultat.isna().sum() == attendu.count(None)


def test_reduire_lieux_conserve_nb_voies():
    """Lieux peut avoir plusieurs lignes par accident, mais accidents reste au grain unique."""
    lieux = pd.DataFrame(
        {
            "Num_Acc": ["A", "A", "B"],
            "voie": ["1", "2", "1"],
            "vma": [50.0, 30.0, 70.0],
        }
    )

    resultat = data_cleaning.reduire_lieux_au_grain_accident(lieux)

    assert resultat["Num_Acc"].tolist() == ["A", "B"]
    assert resultat["nb_voies_accident"].tolist() == [2, 1]
    assert resultat["Num_Acc"].is_unique


def test_construire_horodatage_rejete_invalides():
    """Une date incohérente devient manquante et les composantes dérivées restent cohérentes."""
    caracteristiques = pd.DataFrame(
        {
            "jour": [29, 10],
            "mois": [2, 12],
            "an": [2025, 2025],
            "hrmn": ["08:30", "23:45"],
        }
    )

    resultat = data_cleaning.construire_horodatage(caracteristiques)

    assert pd.isna(resultat.loc[0, "date_heure"])
    assert resultat.loc[1, "heure"] == 23
    assert "hrmn" not in resultat.columns


def test_reduire_lieux_refuse_regle_inconnue():
    """Une nouvelle règle de grain doit échouer explicitement tant qu'elle n'est pas implémentée."""
    with pytest.raises(ValueError, match="Règle de grain inconnue"):
        data_cleaning.reduire_lieux_au_grain_accident(
            pd.DataFrame({"Num_Acc": ["A"]}),
            regle="fusion_des_voies",
        )


# Les fichiers BAAC alignent les négatifs à droite (" -1") et pandas relit une
# colonne d'entiers trouée en décimal ("2.0") : le code gravité peut donc arriver
# sous trois écritures. Un seul de ces cas non traité suffit à faire tomber le
# nombre de tués à zéro en silence.
@pytest.mark.parametrize("ecriture", ["2", " 2", "2.0"])
def test_est_code_reconnait_le_code_quelle_que_soit_son_ecriture(ecriture):
    """Le code gravité est reconnu malgré les espaces et la relecture en décimal."""
    serie = pd.Series([ecriture, "4", None], dtype="string")

    resultat = data_cleaning.est_code(serie, data_cleaning.GRAV_TUE)

    assert resultat.dtype == bool
    assert resultat.tolist() == [True, False, False]


def test_est_code_accepte_les_categories_et_les_nombres():
    """grav sort du nettoyage en catégorie ; une colonne numérique doit marcher aussi."""
    categorie = data_cleaning.est_code(pd.Series(pd.Categorical(["2", "4"])), 2)
    nombre = data_cleaning.est_code(pd.Series([2.0, 4.0]), 2)

    assert categorie.tolist() == [True, False]
    assert nombre.tolist() == [True, False]


def test_est_tue_vaut_false_quand_gravite_non_renseignee():
    """est_tue est un booléen sans manquant, même si la gravité est inconnue."""
    propres = {
        "usagers": pd.DataFrame({
            "Num_Acc": ["1", "1", "1"],
            "num_veh": ["A01", "A01", "A01"],
            "id_vehicule": ["v1", "v1", "v1"],
            "id_usager": ["u1", "u2", "u3"],
            "grav": pd.Categorical(["2", "4", None]),
            "an_nais": [1980.0, 1990.0, 2000.0],
        }),
        "vehicules": pd.DataFrame({
            "id_vehicule": ["v1"], "catv": ["7"], "obs": ["0"], "obsm": ["0"],
            "choc": ["1"], "manv": ["1"], "motor": ["1"],
        }),
    }
    accidents = pd.DataFrame({
        "Num_Acc": ["1"], "date": pd.to_datetime(["2022-05-01"]),
        "date_heure": pd.to_datetime(["2022-05-01 10:00"]), "heure": [10],
        "jour_semaine": [6], "dep": ["75"], "agg": ["2"], "lum": ["1"],
        "atm": ["1"], "catr": ["4"], "vma": [50.0], "accident_mortel": [True],
        "coordonnees_suspectes": [False], "lat": [48.85], "long": [2.35],
    })

    usagers = data_cleaning.construire_table_usagers(propres, accidents)

    assert usagers["est_tue"].dtype == bool
    assert usagers["est_tue"].tolist() == [True, False, False]


def test_verifier_coherence_detecte_une_normalisation_du_code_gravite_cassee(monkeypatch):
    """Le contrôle recoupe les tués sur les fichiers bruts, pas sur lui-même.

    nb_tues et est_tue passent tous deux par est_code() : les comparer entre eux
    ne peut rien détecter. On simule donc une normalisation cassée et on vérifie
    que le troisième terme — le comptage direct sur le brut — lève bien.
    """
    brutes = {
        "caracteristiques": pd.DataFrame({"Num_Acc": ["1", "2"]}),
        "usagers": pd.DataFrame({"grav": ["2", "4"]}),
    }
    accidents = pd.DataFrame({
        "Num_Acc": ["1", "2"],
        "date_heure": pd.to_datetime(["2022-05-01 10:00", "2022-05-02 11:00"]),
        "nb_tues": [0, 0],
        "vma": [50.0, 50.0],
    })
    usagers = pd.DataFrame({
        "id_usager": ["u1", "u2"],
        "est_tue": [False, False],
        "age": [40.0, 50.0],
    })

    # Cohérents entre eux (0 tué de part et d'autre), faux face au brut (1 tué).
    with pytest.raises(AssertionError, match="normalisation du code gravité"):
        data_cleaning.verifier_coherence(accidents, usagers, brutes)
