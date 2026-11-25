"""
feature_engineering.py — Variables dérivées communes aux 4 requêtes (étape 9).

Rôle de ce module : partir des 2 tables propres écrites par data_cleaning.py et
ajouter les variables dont **plusieurs** requêtes ont besoin :

    accidents_features  — 1 ligne par accident  + tranche horaire, week-end, férié
    usagers_features    — 1 ligne par personne  + les mêmes, + tranche d'âge et
                           catégorie de véhicule regroupée

Principes respectés (cf. docs/architecture.md) :
  - les variables **communes** vivent ici ; celles qui ne servent qu'à une seule
    requête vivent dans son module `q*_*.py` (cf. docs/repartition.md). C'est
    pourquoi on ne trouvera PAS ici l'encodage en transactions d'Apriori (Q2), la
    série mensuelle (Q3) ni les coordonnées en radians (Q4) ;
  - aucune ligne n'est supprimée : une variable indisponible vaut manquant ;
  - aucun paramètre en dur hors du bloc « PARAMÈTRES » ci-dessous ;
  - chaque variable créée a une définition écrite et un contrôle de cohérence
    (critère de fin de l'étape 9).

Pilote : Adrian — Copilote : Oussama (cf. docs/repartition.md)

⚠️ STATUT DES RÈGLES APPLIQUÉES ICI
Les découpages proposés sont **D-020 à D-023**, consignés dans docs/decisions.md
et **à valider en séance**. Chacun est un PARAMÈTRE isolé : en changer un ne
demande que de modifier une valeur et de relancer ce module.

Usage : python -m src.feature_engineering
"""

import sys
from pathlib import Path

# Permet aussi de résoudre src lorsque le fichier de test est lancé directement.
racine_projet = Path(__file__).resolve().parents[1]
if str(racine_projet) not in sys.path:
    sys.path.insert(0, str(racine_projet))

import pandas as pd

from src.data_cleaning import ecrire_parquet
from src.data_loading import get_path, load_config

# =====================================================================
# PARAMÈTRES — propositions D-020 à D-023, à valider en séance
# =====================================================================

# D-020 — Tranches d'âge. Exactement celles du constat 12 du notebook 04 : si les
# requêtes en retenaient d'autres, l'EDA et les résultats ne parleraient plus des
# mêmes groupes. Bornes fermées à droite, la première incluant 0.
# La borne haute vaut AGE_MAX de data_cleaning.py (110 ans).
TRANCHES_AGE = [0, 17, 24, 34, 44, 54, 64, 74, 110]
LIBELLES_AGE = ["0-17", "18-24", "25-34", "35-44", "45-54", "55-64", "65-74", "75-110"]

# D-021 — Tranches horaires. Découpage lu dans les données, et non repris d'une
# convention : le taux d'accidents mortels par heure (382 721 accidents) montre
# quatre régimes nets, mesurés le 25/11.
#   22h-05h  7,4 % à 12,1 % de mortels — le plus meurtrier, le moins fréquenté
#   06h-09h  8,5 % puis chute à 4,2 %  — montée du trafic, mortalité qui s'effondre
#   10h-15h  4,5 % à 5,8 %             — plateau de journée
#   16h-19h  4,6 % à 5,4 %             — pointe du soir, pic de VOLUME (17h)
#   20h-21h  5,6 % puis 6,5 %          — la mortalité remonte, le trafic baisse
# Le contraste vaut d'être retenu : 12,1 % à 3h contre 4,2 % à 8h, soit presque
# trois fois plus meurtrier par accident.
TRANCHES_HORAIRES = {
    "Nuit (22h-05h)": [22, 23, 0, 1, 2, 3, 4, 5],
    "Pointe du matin (06h-09h)": [6, 7, 8, 9],
    "Milieu de journée (10h-15h)": [10, 11, 12, 13, 14, 15],
    "Pointe du soir (16h-19h)": [16, 17, 18, 19],
    "Soirée (20h-21h)": [20, 21],
}

# D-022 — Week-end = samedi et dimanche. Mesuré : 7,05 % d'accidents mortels le
# week-end contre 5,29 % en semaine. Le vendredi, souvent rattaché au week-end
# par convention, reste du côté semaine (5,62 %, contre 6,79 % samedi et 7,36 %
# dimanche) : les données ne justifient pas de l'y mettre.
# 0 = lundi (convention pandas, celle de la colonne jour_semaine).
JOURS_WEEKEND = (5, 6)

# D-023 — Regroupement des catégories de véhicule. Les 32 codes catv présents
# dans 2019-2025 sont trop fins pour la fouille de motifs (Q2) comme pour une
# agrégation lisible (Q1). Les familles suivent le mode de déplacement et le
# niveau de protection, qui est ce qui pèse sur la gravité.
# Les quads restent à part : le constat 14 du notebook 04 leur donne le taux de
# tués le plus élevé (7,98 %), les noyer dans « deux-roues » effacerait ce signal.
FAMILLES_VEHICULE = {
    "Vélo ou EDP": [1, 50, 60, 80],
    "Deux ou trois-roues motorisé": [2, 30, 31, 32, 33, 34, 41, 42, 43],
    "Quad": [35, 36],
    "Voiture": [3, 7],
    "Utilitaire": [10],
    "Poids lourd": [13, 14, 15, 16, 17],
    "Transport en commun": [37, 38, 39, 40],
    "Engin spécial ou agricole": [20, 21],
    "Autre ou indéterminé": [0, 99],
}

# =====================================================================

# Jours fériés légaux français, hors particularités d'Alsace-Moselle (Vendredi
# saint, 26 décembre) et d'outre-mer (jours d'abolition de l'esclavage), que le
# BAAC ne permet pas de rattacher au lieu de l'accident de façon fiable.
FERIES_FIXES = ((1, 1), (5, 1), (5, 8), (7, 14), (8, 15), (11, 1), (11, 11), (12, 25))

# Décalages en jours par rapport au dimanche de Pâques.
FERIES_MOBILES = {"Lundi de Pâques": 1, "Ascension": 39, "Lundi de Pentecôte": 50}


# Fonction : calculer la date du dimanche de Pâques
# Input  : annee (int)
# Output : Timestamp — le dimanche de Pâques de cette année
# Note   : algorithme de Butcher (comput ecclésiastique grégorien). On le calcule
#          au lieu de tabuler les dates, et surtout au lieu d'ajouter une
#          dépendance : `requirements.txt` impose d'annoncer toute nouvelle
#          bibliothèque avant de l'ajouter (cf. docs/repartition.md).
#          Trois des onze jours fériés français en dépendent.
def paques(annee):
    a = annee % 19
    b, c = annee // 100, annee % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    lune = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * lune) // 451
    mois = (h + lune - 7 * m + 114) // 31
    jour = ((h + lune - 7 * m + 114) % 31) + 1
    return pd.Timestamp(year=annee, month=mois, day=jour)


# Fonction : lister les jours fériés légaux d'un ensemble d'années
# Input  : annees (iterable[int])
# Output : dict — {Timestamp: nom du jour férié}
def jours_feries(annees):
    feries = {}
    for annee in sorted(set(int(a) for a in annees)):
        for mois, jour in FERIES_FIXES:
            feries[pd.Timestamp(year=annee, month=mois, day=jour)] = "Férié fixe"
        dimanche = paques(annee)
        for nom, decalage in FERIES_MOBILES.items():
            feries[dimanche + pd.Timedelta(days=decalage)] = nom
    return feries


# Fonction : repérer les accidents survenus un jour férié
# Input  : dates (Series) — colonne de dates (datetime), heure non significative
# Output : Series de booléens numpy — jamais de valeur manquante
# Note   : les jours fériés ne sont calculés que pour les années présentes, ce
#          qui évite de dépendre du périmètre temporel retenu (D-002).
def est_jour_ferie(dates):
    jours = pd.to_datetime(dates).dt.normalize()
    feries = set(jours_feries(jours.dropna().dt.year.unique()))
    return jours.isin(feries).fillna(False).astype(bool)


# Fonction : repérer les accidents du week-end
# Input  : jour_semaine (Series) — 0 = lundi (convention pandas)
# Output : Series de booléens numpy — un jour inconnu répond False
def est_weekend(jour_semaine):
    return jour_semaine.isin(JOURS_WEEKEND).fillna(False).astype(bool)


# Fonction : découper l'âge en tranches
# Input  : age (Series) — âge en années, déjà borné par data_cleaning.py
# Output : Series catégorielle ORDONNÉE — manquant si l'âge est manquant
# Note   : le type ordonné garantit que tout groupby et tout graphique range les
#          tranches de la plus jeune à la plus âgée, sans avoir à le redire.
def tranche_age(age):
    return pd.cut(
        age,
        bins=TRANCHES_AGE,
        labels=LIBELLES_AGE,
        include_lowest=True,
        ordered=True,
    )


# Fonction : découper l'heure en tranches horaires
# Input  : heure (Series) — heure entière de 0 à 23
# Output : Series catégorielle ORDONNÉE — manquant si l'heure est manquante
# Note   : on ne passe pas par pd.cut : la tranche de nuit enjambe minuit
#          (22h-05h) et n'est donc pas un intervalle de valeurs croissantes.
def tranche_horaire(heure):
    correspondance = {
        valeur: nom for nom, valeurs in TRANCHES_HORAIRES.items() for valeur in valeurs
    }
    inconnues = set(pd.to_numeric(heure, errors="coerce").dropna().astype(int)) - set(
        correspondance
    )
    if inconnues:
        raise ValueError(f"Heures hors de TRANCHES_HORAIRES : {sorted(inconnues)}")
    return pd.Categorical(
        pd.to_numeric(heure, errors="coerce").map(correspondance),
        categories=list(TRANCHES_HORAIRES),
        ordered=True,
    )


# Fonction : regrouper les codes catv en familles de véhicules
# Input  : catv (Series) — codes catv (catégorie, texte ou nombre)
# Output : Series catégorielle — manquant si le code est manquant ou inconnu
# Note   : un code absent de FAMILLES_VEHICULE devient manquant et n'est PAS
#          rangé en « Autre » : « Autre ou indéterminé » est une modalité réelle
#          du BAAC (codes 0 et 99), y verser les codes imprévus les rendrait
#          invisibles. Le contrôle de cohérence compte ces cas.
def famille_vehicule(catv):
    codes = (
        catv.astype("string")
        .str.strip()
        .str.replace(r"^(-?\d+)\.0$", r"\1", regex=True)
    )
    correspondance = {
        str(code): famille
        for famille, codes_famille in FAMILLES_VEHICULE.items()
        for code in codes_famille
    }
    return pd.Categorical(
        codes.map(correspondance),
        categories=list(FAMILLES_VEHICULE),
    )


# Fonction : ajouter les variables communes à la table des accidents
# Input  : accidents (DataFrame) — table écrite par data_cleaning.py
# Output : DataFrame — la table enrichie de tranche_horaire, est_weekend,
#          est_jour_ferie
def enrichir_accidents(accidents):
    df = accidents.copy()
    df["tranche_horaire"] = tranche_horaire(df["heure"])
    df["est_weekend"] = est_weekend(df["jour_semaine"])
    df["est_jour_ferie"] = est_jour_ferie(df["date"])
    print(f"  accidents : {len(df)} lignes, "
          f"{int(df['est_weekend'].sum())} le week-end, "
          f"{int(df['est_jour_ferie'].sum())} un jour férié")
    return df


# Fonction : ajouter les variables communes à la table des usagers
# Input  : usagers (DataFrame) — table écrite par data_cleaning.py
# Output : DataFrame — la table enrichie de tranche_age, famille_vehicule,
#          tranche_horaire, est_weekend, est_jour_ferie
def enrichir_usagers(usagers):
    df = usagers.copy()
    df["tranche_age"] = tranche_age(df["age"])
    df["famille_vehicule"] = famille_vehicule(df["catv"])
    df["tranche_horaire"] = tranche_horaire(df["heure"])
    df["est_weekend"] = est_weekend(df["jour_semaine"])
    df["est_jour_ferie"] = est_jour_ferie(df["date"])
    sans_famille = int(df["catv"].notna().sum() - df["famille_vehicule"].notna().sum())
    print(f"  usagers : {len(df)} lignes, "
          f"{int(df['tranche_age'].notna().sum())} âges classés, "
          f"{sans_famille} codes catv hors familles")
    return df


# Fonction : vérifier la cohérence des variables créées
# Input  : accidents (DataFrame), usagers (DataFrame) — tables enrichies
# Output : None — lève une AssertionError au premier problème détecté
# Note   : critère de fin de l'étape 9. Chaque contrôle porte sur une variable
#          créée ici, et vérifie qu'elle n'a ni perdu ni inventé de lignes.
def verifier_variables(accidents, usagers):
    # Les indicateurs booléens ne doivent jamais valoir manquant.
    for table, nom in ((accidents, "accidents"), (usagers, "usagers")):
        for colonne in ("est_weekend", "est_jour_ferie"):
            assert table[colonne].dtype == bool, (
                f"{nom}.{colonne} : type {table[colonne].dtype} au lieu de bool"
            )

    # Une tranche manque exactement là où la mesure d'origine manque.
    assert (usagers["tranche_age"].isna() == usagers["age"].isna()).all(), (
        "tranche_age : des âges renseignés sont sans tranche, ou l'inverse"
    )
    assert (
        accidents["tranche_horaire"].isna() == accidents["heure"].isna()
    ).all(), "tranche_horaire : des heures renseignées sont sans tranche"

    # Aucun âge négatif ni aberrant n'a survécu au découpage.
    ages = usagers.loc[usagers["tranche_age"].notna(), "age"]
    assert ages.between(TRANCHES_AGE[0], TRANCHES_AGE[-1]).all(), (
        "tranche_age : un âge classé est hors des bornes"
    )

    # Les 24 heures sont couvertes une fois et une seule.
    couvertes = [heure for valeurs in TRANCHES_HORAIRES.values() for heure in valeurs]
    assert sorted(couvertes) == list(range(24)), (
        f"TRANCHES_HORAIRES couvre {sorted(couvertes)} au lieu des 24 heures"
    )

    # Un code catv ne peut pas appartenir à deux familles.
    codes = [code for liste in FAMILLES_VEHICULE.values() for code in liste]
    assert len(codes) == len(set(codes)), "FAMILLES_VEHICULE : un code catv est répété"

    # Le week-end et les fériés doivent rester plausibles : ni vides, ni partout.
    part_weekend = accidents["est_weekend"].mean()
    assert 0.20 < part_weekend < 0.35, (
        f"est_weekend : {100 * part_weekend:.1f} % des accidents, attendu ~26 %"
    )
    part_feries = accidents["est_jour_ferie"].mean()
    assert 0.01 < part_feries < 0.06, (
        f"est_jour_ferie : {100 * part_feries:.1f} % des accidents, attendu ~3 %"
    )

    print(f"\n  contrôles des variables : OK ({len(TRANCHES_HORAIRES)} tranches "
          f"horaires, {len(LIBELLES_AGE)} tranches d'âge, "
          f"{len(FAMILLES_VEHICULE)} familles de véhicule)")


# Fonction : construire les tables enrichies depuis data/processed/
# Input  : config (dict) — configuration issue de load_config
# Output : dict — {"accidents_features": DataFrame, "usagers_features": DataFrame}
def construire(config):
    dossier = get_path(config, "processed")
    print("=" * 70)
    print("VARIABLES DÉRIVÉES — règles D-020 à D-023 (propositions, à valider)")
    print("=" * 70)

    accidents = enrichir_accidents(pd.read_parquet(Path(dossier) / "accidents.parquet"))
    usagers = enrichir_usagers(pd.read_parquet(Path(dossier) / "usagers.parquet"))
    verifier_variables(accidents, usagers)
    return {"accidents_features": accidents, "usagers_features": usagers}


# Exécution directe (python -m src.feature_engineering).
if __name__ == "__main__":
    cfg = load_config("config/config.yaml")
    resultat = construire(cfg)
    print("\nÉcriture dans data/processed/ :")
    ecrire_parquet(resultat, cfg)
