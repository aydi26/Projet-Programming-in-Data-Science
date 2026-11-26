"""
q2_frequent_patterns.py — Requête de motifs fréquents Q2 du projet BAAC.

Question métier traitée :
    « Quelles combinaisons de circonstances accompagnent les accidents mortels,
      et lesquelles sont propres à la mortalité plutôt que simplement
      fréquentes ? »

⚠️ CETTE QUESTION EST UNE HYPOTHÈSE, pas une décision d'équipe. L'étape 8 (les
4 fiches de requête) n'était pas rédigée le 26/11 au matin. Le module est écrit
pour que la reformuler ne coûte qu'un changement de PARAMÈTRES : la cible comme
les variables mises en items sont isolées ci-dessous.

Pourquoi des règles **vers une cible** et non des motifs fréquents bruts : un
Apriori lancé sur tous les accidents redécouvre la distribution marginale. Les
motifs les plus fréquents sont « plein jour + en agglomération » parce que c'est
là que se produisent la plupart des accidents, ce qui n'apprend rien. On cherche
donc les règles dont le conséquent est la mortalité, et on les classe par
**lift** : combien de fois la combinaison multiplie le risque de base.

Pilote : Adrian — Copilote : Oussama (cf. docs/repartition.md)

⚠️ STATUT DES RÈGLES APPLIQUÉES ICI
Les choix de modélisation sont **D-025 à D-027**, consignés dans
docs/decisions.md et à valider en séance.

Usage : python -m src.q2_frequent_patterns
"""

import sys
from pathlib import Path

# Permet aussi de résoudre src lorsque le fichier de test est lancé directement.
racine_projet = Path(__file__).resolve().parents[1]
if str(racine_projet) not in sys.path:
    sys.path.insert(0, str(racine_projet))

import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules, fpgrowth

from src.data_loading import get_path, load_config
from src.visualization import LIBELLES, libeller

# =====================================================================
# PARAMÈTRES — propositions D-025 à D-027, à valider en séance
# =====================================================================

# D-025 — Variables mises en items, et nom lisible de leur famille.
# {colonne: famille}. Chaque modalité devient un item « Famille=Modalité ».
# Toutes ces colonnes ont moins de 0,5 % de non renseigné (mesuré le 26/11), ce
# qui évite des items fantômes. On s'arrête à 8 familles : au-delà, le nombre de
# règles explose sans gagner en lisibilité, et les règles longues ne sont plus
# interprétables.
# ÉCARTÉES volontairement : circ (6,0 % de manquant), int, prof, plan, vosp,
# infra, situ — redondantes avec catr et agg, ou trop fines.
VARIABLES_ITEMS = {
    "lum": "Luminosité",
    "atm": "Météo",
    "agg": "Zone",
    "catr": "Route",
    "surf": "Chaussée",
    "col": "Collision",
}

# Variables déjà dérivées (étape 9) ajoutées telles quelles aux items.
ITEMS_DERIVES = {"tranche_horaire": "Horaire"}
ITEMS_BOOLEENS = {"est_weekend": "Week-end"}

# D-026 — Cible des règles. « Mortel=Oui » plutôt que la gravité détaillée :
# le grain est l'accident, où seule la présence d'au moins un tué est définie.
COLONNE_CIBLE = "accident_mortel"
ITEM_CIBLE = "Mortel=Oui"

# D-027 — Seuil de support. Ce n'est PAS un réglage cosmétique, et c'est le
# paramètre le plus piégeux de Q2.
# La cible a un support de 0,0575 (5,75 % des accidents sont mortels). Aucune
# règle vers la mortalité ne peut donc dépasser ce support : tout seuil au-delà
# en retourne ZÉRO, sans erreur, et l'analyse paraît vide. Mesuré le 26/11 :
#   support 0,05  →   0 règle vers la mortalité   ← un choix « rond » et l'analyse est morte
#   support 0,03  →   1
#   support 0,02  →   5
#   support 0,01  →  77
#   support 0,005 → 223
# 0,01 retenu : une règle doit couvrir au moins 1 % des accidents, soit 3 827
# cas, pour être exploitable ; et 77 règles restent lisibles.
SUPPORT_MINIMAL = 0.01

# Confiance minimale nulle À DESSEIN : on veut aussi les combinaisons dont la
# mortalité est INFÉRIEURE à la base (lift < 1). « Plein jour + en
# agglomération » à 2,6 % contre 5,75 % de base est un résultat, pas un déchet.
# Le tri se fait sur le lift, pas sur la confiance.
CONFIANCE_MINIMALE = 0.0

# "fpgrowth" ou "apriori". Les deux donnent les mêmes itemsets ; fpgrowth est
# nettement plus rapide sur 382 721 transactions. apriori reste disponible parce
# que c'est l'algorithme nommé par le sujet.
ALGORITHME = "fpgrowth"

# =====================================================================

ALGORITHMES = {"fpgrowth": fpgrowth, "apriori": apriori}

# libeller() rend ce libellé pour une valeur manquante. Un non renseigné n'est
# pas une circonstance : il ne doit pas devenir un item.
NON_RENSEIGNE = "Non renseigné"


# Fonction : vérifier la présence des colonnes requises
# Input  : frame (DataFrame), colonnes (iterable[str])
# Output : None — lève une erreur explicite si une colonne manque
def _exiger_colonnes(frame, colonnes):
    manquantes = sorted(set(colonnes) - set(frame.columns))
    if manquantes:
        raise KeyError(
            f"Colonnes absentes de la table des accidents : {manquantes}. "
            "Exécutez python -m src.feature_engineering pour les variables dérivées."
        )


# Fonction : encoder les accidents en transactions booléennes
# Input  : accidents (DataFrame) — table enrichie par feature_engineering.py
# Output : DataFrame de booléens — une ligne par accident, une colonne par item
#          « Famille=Modalité », la dernière étant la cible
# Note   : une valeur manquante ne produit AUCUN item pour cette famille, et
#          c'est le comportement correct : la transaction est simplement plus
#          courte. La remplacer par « Non renseigné » créerait un item qui se
#          retrouverait dans les règles comme s'il décrivait une circonstance.
#          Le type bool est exigé par mlxtend, qui avertit sinon.
def construire_transactions(accidents):
    _exiger_colonnes(
        accidents,
        [*VARIABLES_ITEMS, *ITEMS_DERIVES, *ITEMS_BOOLEENS, COLONNE_CIBLE],
    )
    items = {}

    for colonne, famille in VARIABLES_ITEMS.items():
        libelles = libeller(accidents[colonne], LIBELLES[colonne])
        for modalite in sorted(libelles.dropna().unique()):
            if modalite == NON_RENSEIGNE:
                continue
            items[f"{famille}={modalite}"] = (libelles == modalite).to_numpy(dtype=bool)

    for colonne, famille in ITEMS_DERIVES.items():
        valeurs = accidents[colonne]
        for modalite in valeurs.cat.categories:
            items[f"{famille}={modalite}"] = (valeurs == modalite).to_numpy(dtype=bool)

    for colonne, famille in ITEMS_BOOLEENS.items():
        items[f"{famille}=Oui"] = accidents[colonne].to_numpy(dtype=bool)

    items[ITEM_CIBLE] = accidents[COLONNE_CIBLE].to_numpy(dtype=bool)
    transactions = pd.DataFrame(items, index=accidents.index)
    print(f"  transactions : {len(transactions)} accidents x "
          f"{transactions.shape[1]} items "
          f"({transactions.to_numpy().nbytes / 1e6:.1f} Mo)")
    return transactions


# Fonction : mesurer l'effet du seuil de support sur le nombre de résultats
# Input  : transactions (DataFrame booléen), supports (iterable[float])
# Output : DataFrame — par seuil : nombre minimal d'accidents MORTELS qu'une
#          règle doit couvrir, nombre d'itemsets, de règles, et de règles vers
#          la cible
# Note   : c'est la justification chiffrée du seuil (étape 10). Sans elle, le
#          choix de SUPPORT_MINIMAL serait arbitraire — et un seuil au-dessus du
#          support de la cible rend zéro règle sans prévenir.
#          Le support d'une règle vers la cible est celui de « circonstances ET
#          mortel » : seuil × nombre d'accidents est donc un minimum d'accidents
#          MORTELS, pas d'accidents tout court (corrigé le 26/11, la colonne
#          s'appelait « accidents_couverts »).
def balayer_support(transactions, supports=(0.05, 0.03, 0.02, 0.01, 0.005)):
    lignes = []
    for seuil in supports:
        motifs = extraire_motifs(transactions, support_minimal=seuil, bavard=False)
        regles = extraire_regles(motifs)
        lignes.append({
            "support_minimal": seuil,
            "accidents_mortels_minimum": int(round(seuil * len(transactions))),
            "itemsets": len(motifs),
            "regles": len(regles),
            "regles_vers_cible": len(regles_vers_cible(regles)),
        })
    return pd.DataFrame(lignes)


# Fonction : extraire les itemsets fréquents
# Input  : transactions (DataFrame booléen), support_minimal (float),
#          algorithme (str) — "fpgrowth" ou "apriori", bavard (bool)
# Output : DataFrame — colonnes support et itemsets (frozenset de libellés)
def extraire_motifs(
    transactions,
    support_minimal=SUPPORT_MINIMAL,
    algorithme=ALGORITHME,
    bavard=True,
):
    if not 0 < support_minimal <= 1:
        raise ValueError("support_minimal doit être dans ]0 ; 1].")
    if algorithme not in ALGORITHMES:
        raise ValueError(
            f"Algorithme inconnu : {algorithme!r}. Attendu : {sorted(ALGORITHMES)}."
        )

    support_cible = float(transactions[ITEM_CIBLE].mean())
    if support_minimal > support_cible:
        raise ValueError(
            f"support_minimal={support_minimal} dépasse le support de la cible "
            f"{ITEM_CIBLE} ({support_cible:.4f}) : aucune règle vers la cible ne "
            "peut exister. Baissez le seuil."
        )

    motifs = ALGORITHMES[algorithme](
        transactions, min_support=support_minimal, use_colnames=True
    )
    if bavard:
        print(f"  {algorithme} au support {support_minimal} : {len(motifs)} itemsets")
    return motifs


# Fonction : dériver les règles d'association des itemsets fréquents
# Input  : motifs (DataFrame) — sortie de extraire_motifs
#          confiance_minimale (float)
# Output : DataFrame — règles avec support, confiance et lift ; vide si les
#          itemsets ne permettent aucune règle
def extraire_regles(motifs, confiance_minimale=CONFIANCE_MINIMALE):
    if motifs.empty:
        return pd.DataFrame(
            columns=["antecedents", "consequents", "support", "confidence", "lift"]
        )
    return association_rules(
        motifs, metric="confidence", min_threshold=confiance_minimale
    )


# Fonction : ne garder que les règles qui concluent sur la cible
# Input  : regles (DataFrame) — sortie de extraire_regles
#          item_cible (str)
# Output : DataFrame — règles triées par lift décroissant, avec une colonne
#          lisible « circonstances » et l'effectif d'accidents concernés
# Note   : on ne garde que les règles dont le conséquent est EXACTEMENT la
#          cible. Une règle « A → cible + B » ne répond pas à la question.
def regles_vers_cible(regles, item_cible=ITEM_CIBLE):
    if regles.empty:
        return regles.assign(circonstances=[], nb_circonstances=[])
    vers_cible = regles.loc[regles["consequents"] == frozenset({item_cible})].copy()
    if vers_cible.empty:
        return vers_cible.assign(circonstances=None, nb_circonstances=None)
    vers_cible["circonstances"] = [
        " + ".join(sorted(antecedent)) for antecedent in vers_cible["antecedents"]
    ]
    vers_cible["nb_circonstances"] = vers_cible["antecedents"].map(len)
    return vers_cible.sort_values("lift", ascending=False).reset_index(drop=True)


# Fonction : exécuter toute la requête Q2
# Input  : accidents (DataFrame) — table enrichie
#          support_minimal (float), algorithme (str)
# Output : dict — {"transactions", "motifs", "regles", "balayage"}
def executer_q2(
    accidents,
    support_minimal=SUPPORT_MINIMAL,
    algorithme=ALGORITHME,
):
    transactions = construire_transactions(accidents)
    motifs = extraire_motifs(transactions, support_minimal, algorithme)
    regles = regles_vers_cible(extraire_regles(motifs))

    # Un effectif d'accidents parle, un support de 0,0106 ne parle à personne.
    # DEUX effectifs, parce qu'un seul serait ambigu (corrigé le 26/11 : une
    # colonne unique « accidents » valait en fait les accidents MORTELS, et se
    # lisait comme le total) :
    #   accidents_concernes — accidents qui présentent les circonstances
    #                         (support de l'antécédent × nombre d'accidents) ;
    #   accidents_mortels   — parmi eux, ceux qui sont mortels
    #                         (support de la règle × nombre d'accidents).
    # Leur rapport est la confiance, ce que verifier_q2() contrôle.
    if not regles.empty:
        regles["accidents_concernes"] = (
            (regles["antecedent support"] * len(transactions)).round().astype("int64")
        )
        regles["accidents_mortels"] = (
            (regles["support"] * len(transactions)).round().astype("int64")
        )

    base = 100 * float(transactions[ITEM_CIBLE].mean())
    print(f"  {len(regles)} règles vers {ITEM_CIBLE} (mortalité de base {base:.2f} %)")
    if not regles.empty:
        haut, bas = regles.iloc[0], regles.iloc[-1]
        print(f"    + aggravant : {haut.circonstances} → "
              f"{100 * haut.confidence:.1f} % (lift {haut.lift:.2f})")
        print(f"    - protecteur : {bas.circonstances} → "
              f"{100 * bas.confidence:.1f} % (lift {bas.lift:.2f})")
    return {
        "transactions": transactions,
        "motifs": motifs,
        "regles": regles,
        "balayage": balayer_support(transactions),
    }


# Fonction : vérifier la cohérence des résultats de Q2
# Input  : resultat (dict) — sortie de executer_q2
# Output : None — lève une AssertionError au premier problème détecté
def verifier_q2(resultat):
    transactions, regles = resultat["transactions"], resultat["regles"]

    # Les transactions sont booléennes : mlxtend ne garantit rien sinon.
    assert all(transactions.dtypes == bool), "les transactions ne sont pas booléennes"

    # Aucun item « Non renseigné » n'a pu se glisser dans les circonstances.
    fautifs = [item for item in transactions.columns if NON_RENSEIGNE in item]
    assert not fautifs, f"des non-renseignés sont devenus des items : {fautifs}"

    if regles.empty:
        return

    # Le lift est, par définition, la confiance divisée par le support de la cible.
    support_cible = float(transactions[ITEM_CIBLE].mean())
    ecart = (regles["lift"] - regles["confidence"] / support_cible).abs().max()
    assert ecart < 1e-9, f"lift incohérent avec la confiance (écart {ecart})"

    # La cible ne peut pas figurer dans ses propres antécédents.
    assert not regles["antecedents"].map(lambda a: ITEM_CIBLE in a).any(), (
        "la cible apparaît dans les antécédents d'une règle"
    )

    # Les deux effectifs sont cohérents : les mortels sont une partie des
    # accidents concernés, et leur rapport redonne la confiance (à l'arrondi
    # à l'unité près des deux effectifs).
    if {"accidents_concernes", "accidents_mortels"}.issubset(regles.columns):
        assert (regles["accidents_mortels"] <= regles["accidents_concernes"]).all(), (
            "plus d'accidents mortels que d'accidents concernés"
        )
        taux = regles["accidents_mortels"] / regles["accidents_concernes"]
        ecart = (taux - regles["confidence"]).abs().max()
        assert ecart < 1e-3, f"effectifs incohérents avec la confiance (écart {ecart})"

    print(f"\n  contrôles de Q2 : OK ({len(regles)} règles, lift de "
          f"{regles['lift'].min():.2f} à {regles['lift'].max():.2f})")


# Fonction : écrire les résultats de Q2 pour le dashboard
# Input  : resultat (dict), config (dict)
# Output : dict — {nom: Path} des fichiers écrits
# Note   : destination data/final/ et non data/processed/, conformément à
#          D-024 : ces tables sont petites (quelques dizaines de lignes) et
#          servent au dashboard, ce qui est exactement ce que CONTRIBUTING §7
#          décrit pour data/final/.
def ecrire_resultats(resultat, config):
    dossier = Path(get_path(config, "final"))
    chemins = {}
    colonnes = [
        "circonstances", "nb_circonstances", "accidents_concernes", "accidents_mortels",
        "support", "confidence", "lift",
    ]
    tables = {
        "q2_regles_mortalite": resultat["regles"].reindex(columns=colonnes),
        "q2_balayage_support": resultat["balayage"],
    }
    for nom, table in tables.items():
        chemin = dossier / f"{nom}.csv"
        # lineterminator="\n" : sous Windows, pandas écrirait des fins de ligne
        # CRLF, alors que le dépôt impose LF (.gitattributes). Chaque exécution
        # ferait alors apparaître ces fichiers comme modifiés sans changement.
        table.to_csv(chemin, index=False, encoding="utf-8", lineterminator="\n")
        taille = chemin.stat().st_size / 1024
        print(f"  écrit {chemin.name:<28} {len(table):>4} lignes  {taille:6.1f} Ko")
        chemins[nom] = chemin
    return chemins


# Exécution directe (python -m src.q2_frequent_patterns).
if __name__ == "__main__":
    cfg = load_config("config/config.yaml")
    chemin = Path(get_path(cfg, "processed")) / "accidents_features.parquet"
    if not chemin.exists():
        raise FileNotFoundError(
            f"{chemin} absent. Exécutez python -m src.data_cleaning puis "
            "python -m src.feature_engineering."
        )

    print("=" * 70)
    print("Q2 MOTIFS FRÉQUENTS — règles D-025 à D-027 (propositions, à valider)")
    print("=" * 70)
    sortie = executer_q2(pd.read_parquet(chemin))
    verifier_q2(sortie)
    print("\nEffet du seuil de support :")
    print(sortie["balayage"].to_string(index=False))
    print("\nÉcriture dans data/final/ :")
    ecrire_resultats(sortie, cfg)
