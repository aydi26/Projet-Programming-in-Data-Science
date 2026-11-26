"""
Tests de la requête temporelle Q3 (prévision mensuelle).

Pilote : Richard — Copilote : Clément.
Ces tests utilisent des données synthétiques et ne nécessitent aucun téléchargement.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

racine_projet = Path(__file__).resolve().parents[1]
if str(racine_projet) not in sys.path:
    sys.path.insert(0, str(racine_projet))

from src import q3_forecasting as q3


# Fonction : fabriquer une table d'accidents synthétique
# Input  : dates (list[str]) — une date par accident
#          deps (list[str] | None) — départements, "75" par défaut
# Output : DataFrame — colonnes Num_Acc, date et dep
def accidents_fictifs(dates, deps=None):
    return pd.DataFrame({
        "Num_Acc": [f"A{i}" for i in range(len(dates))],
        "date": pd.to_datetime(dates),
        "dep": deps or ["75"] * len(dates),
    })


def test_construire_serie_compte_les_accidents_par_mois():
    """Chaque accident est compté une fois, dans son mois, indexé au 1er du mois."""
    accidents = accidents_fictifs(
        [f"2024-{m:02d}-15" for m in range(1, 13)] + ["2024-03-02", "2024-03-31"]
    )

    serie = q3.construire_serie(accidents, "MS", [2024])

    assert len(serie) == 12
    assert serie.index[0] == pd.Timestamp("2024-01-01")
    assert serie.index.freqstr == "MS"
    assert serie[pd.Timestamp("2024-03-01")] == 3
    assert serie.sum() == len(accidents)


def test_construire_serie_refuse_un_mois_manquant():
    """Un trou signale un fichier manquant : il ne doit pas devenir un 0 silencieux."""
    accidents = accidents_fictifs(
        [f"2024-{m:02d}-15" for m in range(1, 13) if m != 7]
    )

    with pytest.raises(ValueError, match="2024-07"):
        q3.construire_serie(accidents, "MS", [2024])


def test_construire_serie_refuse_un_mois_hors_perimetre():
    """Un accident hors des années attendues est signalé, pas absorbé."""
    accidents = accidents_fictifs(
        [f"2024-{m:02d}-15" for m in range(1, 13)] + ["2025-01-10"]
    )

    with pytest.raises(ValueError, match="2025-01"):
        q3.construire_serie(accidents, "MS", [2024])


def test_variables_confinement_isole_chaque_mois():
    """Une colonne par mois de confinement, à 1 ce mois-là seulement, à 0 en 2026."""
    index = pd.date_range("2020-01-01", "2026-12-01", freq="MS")

    exogenes = q3.variables_confinement(index)

    assert list(exogenes.columns) == [
        "confinement_2020-03", "confinement_2020-04",
        "confinement_2020-05", "confinement_2020-11",
    ]
    assert (exogenes.sum() == 1).all()
    assert exogenes.loc["2020-04-01", "confinement_2020-04"] == 1
    assert exogenes.loc["2020-04-01", "confinement_2020-03"] == 0
    assert exogenes.loc["2026"].to_numpy().sum() == 0


def test_filtrer_territoire_distingue_metropole_et_outre_mer():
    """La métropole garde les codes à 2 caractères, Corse comprise."""
    accidents = accidents_fictifs(
        ["2024-01-01"] * 4, deps=["75", "2A", "971", "988"]
    )

    metropole = q3.filtrer_territoire(accidents, "metropole")

    assert metropole["dep"].tolist() == ["75", "2A"]
    assert len(q3.filtrer_territoire(accidents, "france_entiere")) == 4
    with pytest.raises(ValueError):
        q3.filtrer_territoire(accidents, "europe")


# Fonction : fabriquer une série mensuelle synthétique
# Input  : valeurs (array-like), debut (str)
# Output : Series — indexée au 1er du mois, fréquence MS
def serie_fictive(valeurs, debut="2019-01-01"):
    index = pd.date_range(debut, periods=len(valeurs), freq="MS")
    return pd.Series(np.asarray(valeurs, dtype=float), index=index, name="accidents")


def test_periode_selection_exclut_l_annee_de_test():
    """2025 sert au test final : elle ne doit pas entrer dans le diagnostic."""
    serie = serie_fictive(range(84))
    exogenes = q3.variables_confinement(serie.index)

    serie_sel, exogenes_sel = q3.periode_selection(serie, exogenes, 2024)

    assert serie_sel.index[-1] == pd.Timestamp("2024-12-01")
    assert len(serie_sel) == len(exogenes_sel) == 72


def test_corriger_confinement_retire_exactement_le_choc():
    """Un choc injecté sur un mois de confinement est retiré, le reste intact."""
    saison = np.tile(np.arange(12) * 10.0, 7)
    propre = serie_fictive(4000 + saison)
    choquee = propre.copy()
    choquee["2020-04-01"] -= 3000

    corrigee = q3.corriger_confinement(choquee, q3.variables_confinement(propre.index))

    assert np.allclose(corrigee, propre)


def test_tester_stationnarite_distingue_bruit_et_marche_aleatoire():
    """Un bruit blanc est stationnaire ; une marche aléatoire ne l'est pas.

    500 points et non 120 : sur 120 points, la règle « ADF et KPSS d'accord »
    déclare stationnaire environ 3,5 % des marches aléatoires (mesuré sur 200
    tirages). C'est le risque normal d'un test, mais un test unitaire ne doit
    pas dépendre de la chance du tirage.
    """
    generateur = np.random.default_rng(42)
    bruit = serie_fictive(generateur.normal(size=500))
    marche = serie_fictive(generateur.normal(size=500).cumsum())

    assert q3.tester_stationnarite(bruit)["stationnaire"].iloc[0]
    assert not q3.tester_stationnarite(marche)["stationnaire"].iloc[0]


def test_autocorrelations_repere_le_pic_saisonnier():
    """Une saisonnalité pure de période 12 donne un pic d'ACF au retard 12."""
    serie = serie_fictive(np.tile([0, 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1], 7))

    retards = q3.autocorrelations(serie).set_index("retard")

    assert retards.loc[12, "acf"] > retards.loc[12, "borne"]
    assert retards["borne"].nunique() == 1


def test_prevision_naive_reprend_le_meme_mois_de_l_annee_precedente():
    """Prévoir 2024 = recopier 2023 mois par mois, sur les dates de 2024."""
    serie = serie_fictive(list(range(1, 13)) + list(range(101, 113)), debut="2023-01-01")

    prevu = q3.prevision_naive_saisonniere(serie, 2024)

    assert prevu.index[0] == pd.Timestamp("2024-01-01")
    assert prevu.tolist() == list(range(1, 13))


def test_prevision_naive_n_utilise_pas_l_annee_prevue():
    """Modifier l'année prévue ne doit rien changer à sa prévision."""
    serie = serie_fictive(range(24), debut="2023-01-01")
    modifiee = serie.copy()
    modifiee.loc["2024"] = 10_000

    assert q3.prevision_naive_saisonniere(serie, 2024).equals(
        q3.prevision_naive_saisonniere(modifiee, 2024)
    )


def test_prevision_naive_refuse_une_annee_precedente_incomplete():
    serie = serie_fictive(range(18), debut="2023-07-01")

    with pytest.raises(ValueError, match="2023"):
        q3.prevision_naive_saisonniere(serie, 2024)


# Fonction : fabriquer une série saisonnière bruitée et ses indicatrices
# Input  : graine (int)
# Output : tuple (Series, DataFrame) — 72 mois de 2019 à 2024
def serie_saisonniere(graine=0):
    generateur = np.random.default_rng(graine)
    saison = np.tile([-500, -800, -250, -250, 200, 750, 500, -250, 450, 400, 0, -150], 6)
    serie = serie_fictive(4500 + saison + generateur.normal(0, 150, size=72))
    return serie, q3.variables_confinement(serie.index)


def test_ajuster_sarima_signale_convergence_et_frontiere():
    """Les deux attributs ajoutés existent et sont des booléens."""
    serie, exogenes = serie_saisonniere()

    resultat = q3.ajuster_sarima(serie, exogenes, (1, 0, 0), (0, 1, 0, 12))

    assert resultat.converge is True
    assert resultat.a_la_frontiere is False


def test_tester_residus_ecarte_la_premiere_annee_et_donne_deux_retards():
    serie, exogenes = serie_saisonniere()
    resultat = q3.ajuster_sarima(serie, exogenes, (1, 0, 0), (0, 1, 0, 12))

    residus = q3.tester_residus(resultat)

    assert list(residus.index) == [12, 24]
    assert residus["p_valeur"].between(0, 1).all()


def test_choisir_modele_ecarte_les_modeles_invalides_malgre_leur_aic():
    """Le meilleur AIC est ignoré s'il est non convergé, à la frontière ou mal ajusté."""
    grille = pd.DataFrame({
        "modele": ["non convergé", "frontière", "résidus corrélés", "valide", "valide 2"],
        "aic": [800, 801, 802, 810, 820],
        "converge": [False, True, True, True, True],
        "a_la_frontiere": [False, True, False, False, False],
        "ljung_box_12": [0.5, 0.5, 0.01, 0.5, 0.5],
        "ljung_box_24": [0.5, 0.5, 0.5, 0.5, 0.5],
    })

    assert q3.choisir_modele(grille)["modele"] == "valide"


def test_choisir_modele_refuse_une_grille_sans_modele_valide():
    grille = pd.DataFrame({
        "modele": ["m"], "aic": [800], "converge": [False],
        "a_la_frontiere": [False], "ljung_box_12": [0.5], "ljung_box_24": [0.5],
    })

    with pytest.raises(ValueError, match="Aucun modèle valide"):
        q3.choisir_modele(grille)


def test_grille_sarima_classe_les_modeles_par_aic():
    serie, exogenes = serie_saisonniere()
    petite = {"p": [0, 1], "q": [0], "P": [0], "Q": [0]}

    grille = q3.grille_sarima(serie, exogenes, grille=petite)

    assert len(grille) == 2
    assert grille["aic"].is_monotonic_increasing
    assert grille["modele"].str.startswith("SARIMA(").all()


def test_prevoir_sarima_n_utilise_pas_l_annee_prevue():
    """Modifier l'année prévue ne change pas sa prévision : pas de fuite."""
    serie, _ = serie_saisonniere()
    exogenes = q3.variables_confinement(serie.index)
    modifiee = serie.copy()
    modifiee.loc["2024"] += 5000

    a = q3.prevoir_sarima(serie, exogenes, (1, 0, 0), (1, 1, 0, 12), 2024)
    b = q3.prevoir_sarima(modifiee, exogenes, (1, 0, 0), (1, 1, 0, 12), 2024)

    assert np.allclose(a.to_numpy(), b.to_numpy())
    assert (a["bas"] <= a["prevision"]).all() and (a["prevision"] <= a["haut"]).all()


def test_ajuster_sarima_retrouve_l_effet_d_un_confinement_injecte():
    """Un choc de −3 000 accidents en avril 2020 est estimé à ± 10 % près."""
    serie, exogenes = serie_saisonniere()
    serie.loc["2020-04-01"] -= 3000

    resultat = q3.ajuster_sarima(serie, exogenes, (0, 0, 0), (1, 1, 0, 12))
    effets = q3.effets_confinement(resultat, serie)

    assert effets.loc["2020-04", "effet"] == pytest.approx(-3000, rel=0.10)
    assert abs(effets.loc["2020-03", "effet"]) < 600


def test_appliquer_regle_exige_de_gagner_en_test_et_en_validation():
    """SARIMA meilleur en test mais pas en validation : on garde le naïf."""
    index = pd.MultiIndex.from_tuples(
        [("SARIMA(1,0,0)(1,1,0)12", "2025"), ("SARIMA(1,0,0)(1,1,0)12", "moyenne validation"),
         ("naïf saisonnier", "2025"), ("naïf saisonnier", "moyenne validation")],
        names=["modèle", "période"],
    )
    gagne_partout = pd.DataFrame({"MAE": [100, 200, 150, 250]}, index=index)
    gagne_test_seul = pd.DataFrame({"MAE": [100, 300, 150, 250]}, index=index)

    assert q3.appliquer_regle(gagne_partout)["modele_retenu"].startswith("SARIMA")
    assert q3.appliquer_regle(gagne_test_seul)["modele_retenu"] == "naïf saisonnier"


def test_exogenes_futures_sont_nulles_et_suivent_la_serie():
    serie = serie_fictive(range(84))
    exogenes = q3.variables_confinement(serie.index)

    futures = q3.exogenes_futures(serie, 12, exogenes)

    assert futures.index[0] == pd.Timestamp("2026-01-01")
    assert len(futures) == 12
    assert futures.to_numpy().sum() == 0
    assert list(futures.columns) == list(exogenes.columns)


def test_profil_saisonnier_exclut_2020_2021_et_reste_centre():
    """Une année 2020 aberrante ne doit pas déformer le mois type."""
    valeurs = np.tile([100.0] * 6 + [200.0] * 6, 7)
    serie = serie_fictive(valeurs)
    serie.loc["2020"] = 10_000

    profil = q3.profil_saisonnier(serie)

    assert profil["ecart_pct"].sum() == pytest.approx(0)
    assert profil.loc[0, "ecart_pct"] == pytest.approx(-100 / 3)    # 100 vs moyenne 150
    assert profil["libelle"].tolist()[:2] == ["janv.", "févr."]


def test_ecrire_resultats_ecrit_des_fins_de_ligne_lf(tmp_path):
    """Le dépôt impose LF (.gitattributes) : un CSV en CRLF paraîtrait modifié à chaque exécution."""
    config = {"_root": tmp_path, "paths": {"final": "data/final"}}
    serie = serie_fictive([100.0, 200.0])
    index = pd.MultiIndex.from_tuples([("naïf", "2025")], names=["modèle", "période"])
    resultat = {
        "serie": serie,
        "prevision": pd.DataFrame({"prevision": [1.0], "bas": [0.5], "haut": [1.5]},
                                  index=pd.DatetimeIndex(["2026-01-01"])),
        "evaluation": pd.DataFrame({"MAE": [1.0]}, index=index),
        "profil": pd.DataFrame({"mois": [1], "ecart_pct": [0.0]}),
        "effets_confinement": pd.DataFrame({"effet": [-3000.0]}, index=["2020-04"]),
    }

    chemins = q3.ecrire_resultats(resultat, config)

    assert len(chemins) == 5
    for chemin in chemins.values():
        assert b"\r\n" not in chemin.read_bytes()
