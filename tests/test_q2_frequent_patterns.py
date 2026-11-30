"""
Tests de la requête de motifs fréquents Q2.

Pilote : Adrian — Copilote : Oussama.
Ces tests utilisent des données synthétiques et ne nécessitent aucun téléchargement.
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

racine_projet = Path(__file__).resolve().parents[1]
if str(racine_projet) not in sys.path:
    sys.path.insert(0, str(racine_projet))

from src import q2_frequent_patterns as q2

# mlxtend calcule une métrique « certainty » pour toutes les règles, dont le
# dénominateur s'annule sur les tables minuscules de ces tests. np.where protège
# bien le résultat, mais la division est évaluée avant, d'où l'avertissement.
# Filtré ici seulement : la métrique n'est pas utilisée par Q2, et la justesse du
# lift est vérifiée par une assertion propre (test ci-dessous et verifier_q2).
pytestmark = pytest.mark.filterwarnings(
    "ignore:invalid value encountered in divide:RuntimeWarning"
)


# Fonction : fabriquer une table d'accidents minimale mais complète
# Input  : n_mortels (int) — nombre d'accidents mortels parmi les 10 lignes
#          atm_manquant (bool) — rend la météo manquante sur la 1re ligne
# Output : DataFrame — les 8 colonnes que construire_transactions() attend
# Note   : 10 lignes suffisent, les seuils de support des tests étant réglés en
#          conséquence. Les codes sont ceux de la notice BAAC.
def accidents_synthetiques(n_mortels=5, atm_manquant=False):
    n = 10
    frame = pd.DataFrame({
        "lum": pd.Categorical(["1"] * 5 + ["3"] * 5),
        "atm": pd.Categorical(["1"] * n),
        "agg": pd.Categorical(["2"] * 5 + ["1"] * 5),
        "catr": pd.Categorical(["4"] * 5 + ["3"] * 5),
        "surf": pd.Categorical(["1"] * n),
        "col": pd.Categorical(["6"] * n),
        "tranche_horaire": pd.Categorical(
            ["Milieu de journée (10h-15h)"] * 5 + ["Nuit (22h-05h)"] * 5,
            categories=["Milieu de journée (10h-15h)", "Nuit (22h-05h)"],
            ordered=True,
        ),
        "est_weekend": [False] * 7 + [True] * 3,
        "accident_mortel": [False] * (n - n_mortels) + [True] * n_mortels,
    })
    if atm_manquant:
        frame.loc[0, "atm"] = None
    return frame


def test_construire_transactions_produit_des_booleens_et_des_items_lisibles():
    """mlxtend exige des booléens, et les items doivent se lire sans la notice."""
    transactions = q2.construire_transactions(accidents_synthetiques())

    assert all(transactions.dtypes == bool)
    assert "Luminosité=Plein jour" in transactions.columns
    assert "Zone=Hors agglomération" in transactions.columns
    assert "Horaire=Nuit (22h-05h)" in transactions.columns
    assert "Week-end=Oui" in transactions.columns
    assert q2.ITEM_CIBLE in transactions.columns
    assert len(transactions) == 10


def test_une_valeur_manquante_ne_produit_aucun_item():
    """Un non-renseigné raccourcit la transaction ; il ne devient pas une circonstance."""
    transactions = q2.construire_transactions(accidents_synthetiques(atm_manquant=True))

    assert not [item for item in transactions.columns if "Non renseigné" in item]
    # La ligne 0 n'a plus d'item de météo du tout, les autres gardent le leur.
    meteo = [item for item in transactions.columns if item.startswith("Météo=")]
    assert transactions.loc[0, meteo].sum() == 0
    assert transactions.loc[1, meteo].sum() == 1


def test_extraire_motifs_refuse_un_support_au_dessus_de_celui_de_la_cible():
    """Le piège de Q2 : un seuil trop haut rend zéro règle, en silence."""
    # Cible à 20 % : un seuil de 50 % ne peut produire aucune règle vers elle.
    transactions = q2.construire_transactions(accidents_synthetiques(n_mortels=2))

    with pytest.raises(ValueError, match="dépasse le support de la cible"):
        q2.extraire_motifs(transactions, support_minimal=0.5)


def test_extraire_motifs_refuse_un_support_ou_un_algorithme_invalide():
    """Un paramètre hors domaine échoue explicitement."""
    transactions = q2.construire_transactions(accidents_synthetiques())

    with pytest.raises(ValueError, match="support_minimal"):
        q2.extraire_motifs(transactions, support_minimal=0)
    with pytest.raises(ValueError, match="Algorithme inconnu"):
        q2.extraire_motifs(transactions, algorithme="eclat")


def test_apriori_et_fpgrowth_donnent_les_memes_itemsets():
    """Le sujet nomme Apriori ; fpgrowth est retenu pour la vitesse, pas pour le résultat."""
    transactions = q2.construire_transactions(accidents_synthetiques())

    par_apriori = q2.extraire_motifs(transactions, 0.2, "apriori", bavard=False)
    par_fpgrowth = q2.extraire_motifs(transactions, 0.2, "fpgrowth", bavard=False)

    def comparable(motifs):
        return sorted(
            (round(support, 10), tuple(sorted(itemset)))
            for support, itemset in zip(motifs["support"], motifs["itemsets"])
        )

    assert comparable(par_apriori) == comparable(par_fpgrowth)


def test_regles_vers_cible_ne_garde_que_le_consequent_cible_et_trie_par_lift():
    """Une règle « A → cible + B » ne répond pas à la question posée."""
    transactions = q2.construire_transactions(accidents_synthetiques())
    motifs = q2.extraire_motifs(transactions, 0.2, bavard=False)

    regles = q2.regles_vers_cible(q2.extraire_regles(motifs))

    assert not regles.empty
    assert (regles["consequents"] == frozenset({q2.ITEM_CIBLE})).all()
    assert regles["lift"].is_monotonic_decreasing
    assert regles["circonstances"].str.contains(q2.ITEM_CIBLE).sum() == 0


def test_le_lift_vaut_la_confiance_divisee_par_le_support_de_la_cible():
    """Définition du lift : c'est le facteur multiplicatif sur le risque de base."""
    transactions = q2.construire_transactions(accidents_synthetiques())
    motifs = q2.extraire_motifs(transactions, 0.2, bavard=False)
    regles = q2.regles_vers_cible(q2.extraire_regles(motifs))

    base = transactions[q2.ITEM_CIBLE].mean()

    assert ((regles["lift"] - regles["confidence"] / base).abs() < 1e-9).all()


def test_extraire_regles_sur_des_motifs_vides_ne_plante_pas():
    """Un seuil trop haut ne doit pas faire tomber le pipeline sur une exception."""
    vides = pd.DataFrame(columns=["support", "itemsets"])

    regles = q2.extraire_regles(vides)

    assert regles.empty
    assert q2.regles_vers_cible(regles).empty


def test_balayer_support_montre_l_effondrement_du_nombre_de_regles():
    """La justification du seuil (étape 10) : le nombre de règles doit décroître."""
    transactions = q2.construire_transactions(accidents_synthetiques())

    balayage = q2.balayer_support(transactions, supports=(0.2, 0.3, 0.4))

    assert list(balayage["support_minimal"]) == [0.2, 0.3, 0.4]
    assert balayage["itemsets"].is_monotonic_decreasing
    assert list(balayage["accidents_mortels_minimum"]) == [2, 3, 4]


def test_verifier_q2_detecte_un_item_non_renseigne():
    """Le contrôle doit refuser qu'un non-renseigné soit traité en circonstance."""
    resultat = q2.executer_q2(accidents_synthetiques(), support_minimal=0.2)
    resultat["transactions"]["Météo=Non renseigné"] = False

    with pytest.raises(AssertionError, match="non-renseignés"):
        q2.verifier_q2(resultat)


def test_executer_q2_enchaine_tout_et_passe_ses_controles():
    """Le pipeline complet tourne et se contrôle lui-même."""
    resultat = q2.executer_q2(accidents_synthetiques(), support_minimal=0.2)

    assert set(resultat) == {"transactions", "motifs", "regles", "balayage"}
    q2.verifier_q2(resultat)


def test_les_effectifs_distinguent_accidents_concernes_et_mortels():
    """accidents_mortels / accidents_concernes redonne la confiance de la règle.

    Avant le 26/11, une colonne unique « accidents » valait les accidents MORTELS
    et se lisait comme le total des accidents présentant les circonstances.
    """
    accidents = accidents_synthetiques()
    resultat = q2.executer_q2(accidents, support_minimal=0.2)
    regles = resultat["regles"]

    assert "accidents" not in regles.columns
    regle = regles.iloc[0]
    antecedent = list(regles.loc[0, "antecedents"])
    transactions = resultat["transactions"]
    presentes = transactions[antecedent].all(axis=1)
    assert regle["accidents_concernes"] == presentes.sum()
    assert regle["accidents_mortels"] == (presentes & transactions[q2.ITEM_CIBLE]).sum()
    assert regle["accidents_mortels"] / regle["accidents_concernes"] == pytest.approx(
        regle["confidence"]
    )


def test_verifier_q2_detecte_des_effectifs_incoherents():
    resultat = q2.executer_q2(accidents_synthetiques(), support_minimal=0.2)
    resultat["regles"]["accidents_mortels"] = resultat["regles"]["accidents_concernes"] + 1

    with pytest.raises(AssertionError, match="mortels"):
        q2.verifier_q2(resultat)


def test_ecrire_resultats_ecrit_des_fins_de_ligne_lf(tmp_path):
    """Le dépôt impose LF (.gitattributes) : un CSV en CRLF paraîtrait modifié à chaque exécution."""
    config = {"_root": tmp_path, "paths": {"final": "data/final"}}
    resultat = {
        "regles": pd.DataFrame({
            "circonstances": ["A + B", "C"], "nb_circonstances": [2, 1],
            "accidents_concernes": [50, 50], "accidents_mortels": [10, 5],
            "support": [0.1, 0.05], "confidence": [0.2, 0.1], "lift": [2.0, 1.0],
        }),
        "balayage": pd.DataFrame({"support_minimal": [0.01], "regles": [3]}),
    }

    chemins = q2.ecrire_resultats(resultat, config)

    for chemin in chemins.values():
        assert b"\r\n" not in chemin.read_bytes()


# Fonction : vérifier que config.yaml reprend les seuils de Q2
# Input  : aucun — lit config/config.yaml
# Output : aucun (assertions)
# Note   : le module lit ses constantes, la configuration les documente (D-033).
#          Ce test empêche les deux sources de diverger.
def test_config_reprend_les_seuils_de_q2():
    from src.data_loading import load_config

    config = load_config(racine_projet / "config" / "config.yaml")
    seuils = config["analysis"]["pattern_mining"]

    assert seuils["min_support"] == q2.SUPPORT_MINIMAL
    assert seuils["min_confidence"] == q2.CONFIANCE_MINIMALE
