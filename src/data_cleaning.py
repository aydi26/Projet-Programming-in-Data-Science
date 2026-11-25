"""
data_cleaning.py — Nettoyage et prétraitement des données BAAC (étape 5).

Rôle de ce module : transformer les 4 tables **brutes** lues par data_loading.py
(toutes les colonnes en texte, aucune interprétation) en **2 tables propres,
typées et jointes**, écrites en Parquet dans data/processed/ :

    accidents  — 1 ligne par accident  (CARACTÉRISTIQUES + LIEUX réduite)
    usagers    — 1 ligne par personne  (USAGERS + VÉHICULES + contexte accident)

Principes respectés (cf. docs/architecture.md) :
  - data/raw/ n'est JAMAIS modifié : on produit de nouveaux fichiers ;
  - aucun paramètre en dur hors du bloc « PARAMÈTRES » ci-dessous ;
  - aucune ligne n'est supprimée sans que le module l'annonce et le justifie ;
  - les valeurs invraisemblables deviennent **manquantes**, elles ne font pas
    disparaître la ligne entière.

Pilote : Adrian — Copilote : Richard (cf. docs/repartition.md)

⚠️ STATUT DES RÈGLES APPLIQUÉES ICI
Le §11 du notebook 02 (Clément) a formulé 9 propositions en précisant :
« Statut : propositions non validées. Les décisions retenues devront être
consignées dans docs/decisions.md avant l'étape 5. »
Elles y sont désormais consignées en **D-009 à D-017**, avec les mesures et une
recommandation chiffrée, mais elles restent **à valider en séance le 26/11**.
C'est pourquoi chaque règle contestable est un PARAMÈTRE isolé ci-dessous :
retenir une autre option ne demande que de changer une valeur.

Usage : python -m src.data_cleaning
"""

import sys
import unicodedata
from pathlib import Path

# Permet aussi de résoudre src lorsque le fichier de test est lancé directement.
racine_projet = Path(__file__).resolve().parents[1]
if str(racine_projet) not in sys.path:
    sys.path.insert(0, str(racine_projet))

import pandas as pd

from src.data_loading import TABLES, get_path, load_all, load_config

# =====================================================================
# PARAMÈTRES — à valider en séance le 26/11 (cf. docs/decisions.md)
# =====================================================================

# D-011 — Grain de LIEUX. "premiere_voie" garde la 1re voie listée par accident
# et conserve le nombre de voies dans nb_voies_accident. Alternatives discutées
# dans D-011 : voie principale par règle métier, ou agrégation des voies.
REGLE_GRAIN_LIEUX = "premiere_voie"

# D-013 — Critères de vraisemblance. Hors de ces bornes, la valeur devient
# manquante ; la ligne est CONSERVÉE. Bornes volontairement larges : elles ne
# touchent que 609 valeurs au total (272 + 146 + 191).
VMA_BORNES = (5, 130)        # km/h : plage des vitesses réglementaires françaises
LARROUT_MAX = 50.0           # mètres : largeur de chaussée au-delà de laquelle c'est impossible
AGE_MAX = 110                # ans : au-delà, l'année de naissance est jugée fausse

# D-014 — Fenêtre de latitude couvrant tous les territoires français, de la
# Nouvelle-Calédonie (−22°) au nord de la France (51°), avec une marge.
LATITUDE_BORNES = (-25, 55)
# Facteur de rapprochement au-delà duquel on conclut à une inversion lat/long.
FACTEUR_INVERSION = 10

# D-018 — Code de gravité « tué » de la notice BAAC. Isolé ici parce que c'est lui
# qui définit nb_tues, accident_mortel et est_tue : les trois variables de mortalité
# du projet dépendent de cette seule valeur.
GRAV_TUE = 2

# D-017 — Colonnes écartées des tables nettoyées, avec leur justification.
# Les fichiers source restent intacts dans data/raw/.
COLONNES_ECARTEES = {
    "adr": "adresse en texte libre (136 993 modalités) ; on travaille sur lat/long",
    "voie": "texte libre mêlant noms de rue et numéros, >14 000 modalités par an",
    "v1": "indice de route, inexploitable comme catégorie",
    "v2": "indice de route, 91,5 % de non renseigné",
}

# =====================================================================

# Colonnes ajoutées par data_loading.py, qui ne viennent pas des fichiers.
# (Même raisonnement structurel que dans le notebook 01 : on ne déduit jamais
# la nature d'une colonne du nom de son dtype, qui change selon la version de
# pandas — "object" jusqu'à pandas 2, "str" depuis pandas 3.)
COLONNES_AJOUTEES = ("annee_fichier",)

# Variables dont les valeurs sont des nombres réels à mesurer, et non des codes.
MESURES = {
    "caracteristiques": ["jour", "mois", "an", "lat", "long"],
    "lieux": ["nbv", "lartpc", "larrout", "vma", "pr", "pr1"],
    "vehicules": ["occutc"],
    "usagers": ["an_nais"],
}

# Identifiants à nettoyer avant toute jointure (espaces insécables U+00A0).
IDENTIFIANTS = {
    "caracteristiques": ["Num_Acc"],
    "lieux": ["Num_Acc"],
    "vehicules": ["Num_Acc", "id_vehicule", "num_veh"],
    "usagers": ["Num_Acc", "id_vehicule", "num_veh", "id_usager"],
}


# Fonction : récupérer les codes « non renseigné » depuis la configuration
# Input  : config (dict) — configuration issue de load_config
# Output : set[str] — les codes, convertis en texte (les tables sont en texte)
# Note   : le code 0 n'y figure PAS, car c'est une modalité réelle pour vosp,
#          infra, obs et obsm (cf. D-009 et docs/dataset.md §6, Q1).
def codes_manquants(config):
    return {str(code) for code in config["missing_values"]}


# Fonction : repérer les valeurs non renseignées d'une colonne
# Input  : serie (Series) — colonne lue en texte
#          codes (set)    — codes signifiant « non renseigné »
# Output : Series de booléens — True là où la valeur est non renseignée
# Note   : il faut les DEUX mécanismes. isin() ne voit pas les NaN créés par la
#          concaténation des années (id_usager, absent en 2019-2020), et isna()
#          ne voit pas les codes. Cf. D-009.
def est_non_renseigne(serie, codes):
    return serie.isna() | serie.isin(codes)


# Fonction : retirer tous les caractères blancs d'une colonne d'identifiants
# Input  : serie (Series) — colonne d'identifiants lue en texte
# Output : Series — les mêmes identifiants, sans aucun caractère blanc
# Note   : les 4 tables écrivent les identifiants avec des espaces insécables
#          U+00A0 comme séparateurs de milliers ("138 306 524"). Mesuré : 653 712
#          valeurs dans vehicules.id_vehicule, 871 534 dans usagers.id_vehicule,
#          633 262 dans usagers.id_usager. Sans ce nettoyage les jointures
#          échouent. \s couvre U+00A0 en Python 3 sur des chaînes. Cf. D-010.
def retirer_espaces(serie):
    return serie.str.replace(r"\s+", "", regex=True)


# Fonction : normaliser le code département en code INSEE stable
# Input  : serie (Series) — colonne dep lue en texte
# Output : Series — codes sur au moins 2 caractères
# Note   : dep s'écrit "1" en 2019 et "01" de 2020 à 2025, d'où 116 modalités
#          au lieu d'une centaine. zfill(2) complète "1" en "01" et laisse
#          intacts "01", "2A", "2B" et les codes à 3 chiffres (971 à 988),
#          puisque zfill ne raccourcit jamais. Cf. D-010.
def normaliser_departement(serie):
    return serie.str.zfill(2)


# Fonction : convertir une colonne texte en nombres
# Input  : serie (Series) — colonne lue en texte
#          codes (set)    — codes signifiant « non renseigné »
# Output : Series de flottants — NaN pour les valeurs manquantes ou illisibles
# Note   : la virgule décimale est remplacée par un point : lat, long, lartpc et
#          larrout sont écrits "48,8962100" dans les fichiers (dataset.md Q7).
#          Les blancs (dont l'espace insécable U+00A0) sont retirés AVANT : pr et
#          pr1 écrivent les milliers "1 000", "3 900". Sans cela, ~1 790 valeurs
#          valides de pr/pr1 devenaient manquantes (constaté le 20/11, notebook 03).
#          Restent illisibles, donc manquants : "(1)" dans pr/pr1 (un -1 au format
#          comptable d'Excel, 2019-2022) et "#VALEURMULTI"/"#ERREUR" dans nbv.
def en_nombre(serie, codes):
    propre = serie.where(~est_non_renseigne(serie, codes))
    texte = propre.str.replace(r"\s+", "", regex=True).str.replace(",", ".", regex=False)
    return pd.to_numeric(texte, errors="coerce")


# Fonction : convertir une colonne de codes en catégorie, codes manquants exclus
# Input  : serie (Series) — colonne de codes lue en texte
#          codes (set)    — codes signifiant « non renseigné »
# Output : Series de type category — les valeurs manquantes valent NaN
# Note   : le type category économise la mémoire et conserve la liste des
#          modalités, ce que le CSV perd à chaque relecture.
def en_categorie(serie, codes):
    return serie.where(~est_non_renseigne(serie, codes)).astype("category")


# Fonction : tester l'égalité à un code, quel que soit le stockage de la colonne
# Input  : serie (Series) — colonne de codes (texte, catégorie ou nombre)
#          code          — le code attendu, écrit comme dans la notice BAAC
# Output : Series de booléens numpy — jamais de valeur manquante : un code non
#          renseigné répond False
# Note   : trois pièges, et il faut les traiter tous les trois.
#          1) les fichiers écrivent les négatifs alignés à droite (" -1") ;
#          2) une colonne d'entiers contenant des manquants est relue en décimal
#             par pandas, donc le code 2 peut arriver sous la forme "2.0" ;
#          3) le dtype du résultat d'une comparaison dépend de la version de
#             pandas ("boolean" en 2, "bool[pyarrow]" en 3). On force le booléen
#             numpy pour que les tables produites aient le même type partout.
#          Un seul passage par cette fonction garantit que nb_tues et est_tue ne
#          peuvent pas diverger : ils comptent la même chose de la même façon.
def est_code(serie, code):
    texte = (
        serie.astype("string")
        .str.strip()
        .str.replace(r"^(-?\d+)\.0$", r"\1", regex=True)
    )
    return (texte == str(code)).fillna(False).astype(bool)


# Fonction : borner une mesure et compter ce qui a été écarté
# Input  : serie (Series)  — mesure déjà convertie en nombres
#          mini, maxi      — bornes acceptées (None pour ne pas borner d'un côté)
# Output : tuple (Series, int) — la mesure bornée, et le nombre de valeurs
#                                devenues manquantes
# Note   : on rend la valeur manquante, on ne supprime JAMAIS la ligne : les
#          autres colonnes de cette ligne restent exploitables. Cf. D-013.
def borner_mesure(serie, mini=None, maxi=None):
    valide = serie.notna()
    if mini is not None:
        valide &= serie >= mini
    if maxi is not None:
        valide &= serie <= maxi
    ecartees = int((serie.notna() & ~valide).sum())
    return serie.where(valide), ecartees


# Fonction : construire la date et l'heure exactes de l'accident
# Input  : caracteristiques (DataFrame) — table avec jour, mois, an et hrmn
# Output : DataFrame — la table enrichie de date_heure, date, heure et jour_semaine
# Note   : hrmn est au format "HH:MM" sur les 382 721 accidents du périmètre
#          (vérifié : 0 valeur non conforme). On ne reconstruit donc pas à la
#          main, on concatène et on laisse pandas analyser.
def construire_horodatage(caracteristiques):
    df = caracteristiques
    texte = (
        df["an"].astype("Int64").astype(str)
        + "-" + df["mois"].astype("Int64").astype(str).str.zfill(2)
        + "-" + df["jour"].astype("Int64").astype(str).str.zfill(2)
        + " " + df["hrmn"]
    )
    df["date_heure"] = pd.to_datetime(texte, format="%Y-%m-%d %H:%M", errors="coerce")
    df["date"] = df["date_heure"].dt.normalize()
    df["heure"] = df["date_heure"].dt.hour.astype("Int64")
    # day_of_week et non dayofweek : ce dernier est déprécié depuis pandas 3.
    df["jour_semaine"] = df["date_heure"].dt.day_of_week.astype("Int64")  # 0 = lundi
    return df.drop(columns=["hrmn"])


# Fonction : signaler les coordonnées suspectes, sans les corriger
# Input  : caracteristiques (DataFrame) — table avec dep, lat et long numériques
# Output : DataFrame — la table enrichie de coordonnees_suspectes (booléen)
# Note   : deux contrôles complémentaires, car le premier seul est insuffisant.
#          1) latitude hors de la fenêtre des territoires français ;
#          2) point incohérent avec son propre département : on compare l'écart
#             au centre du département (sa MÉDIANE, robuste aux aberrants) à
#             l'écart qu'on obtiendrait en échangeant lat et long.
#          Mesuré : 4 accidents échouent au contrôle 1, et 10 au contrôle 2 —
#          dont 8 que le contrôle 1 ne voit pas (Mayotte, Haute-Corse).
#          On NE corrige PAS : échanger automatiquement réparerait 10 lignes
#          mais risquerait d'en abîmer d'autres. Cf. D-014.
def marquer_coordonnees_suspectes(caracteristiques):
    df = caracteristiques
    lat, lon = df["lat"], df["long"]

    hors_fenetre = lat.notna() & ~lat.between(*LATITUDE_BORNES)

    centres = df.groupby("dep", observed=True)[["lat", "long"]].median()
    centre_lat = centres["lat"].reindex(df["dep"]).to_numpy()
    centre_lon = centres["long"].reindex(df["dep"]).to_numpy()
    ecart = (lat - centre_lat).abs() + (lon - centre_lon).abs()
    ecart_inverse = (lon - centre_lat).abs() + (lat - centre_lon).abs()
    inversion = lat.notna() & (ecart_inverse < ecart / FACTEUR_INVERSION)

    df["coordonnees_suspectes"] = hors_fenetre | inversion
    print(f"  coordonnées suspectes : {int(hors_fenetre.sum())} hors fenêtre, "
          f"{int(inversion.sum())} inversions probables → "
          f"{int(df['coordonnees_suspectes'].sum())} signalées (non corrigées)")
    return df


# Fonction : reconstruire l'identifiant d'usager absent en 2019 et 2020
# Input  : usagers (DataFrame) — table usagers, identifiants déjà nettoyés
# Output : DataFrame — la table avec id_usager complété et id_usager_reconstruit
# Note   : id_usager n'existe pas dans les fichiers 2019 et 2020 (238 272 lignes).
#          Le couple (Num_Acc, num_veh) ne suffit PAS à identifier une personne :
#          il compte jusqu'à 65 usagers pour un même véhicule (un autocar). On y
#          ajoute donc un rang stable, calculé dans l'ordre du fichier. La
#          colonne id_usager_reconstruit garde la trace de ce qui est fabriqué.
def reconstruire_id_usager(usagers):
    df = usagers
    absent = df["id_usager"].isna() | (df["id_usager"] == "")
    rang = df.groupby(["Num_Acc", "num_veh"], observed=True).cumcount().add(1).astype(str)
    fabrique = df["Num_Acc"] + "-" + df["num_veh"] + "-" + rang
    df["id_usager"] = df["id_usager"].where(~absent, fabrique)
    df["id_usager_reconstruit"] = absent
    print(f"  id_usager reconstruit pour {int(absent.sum())} usagers (2019-2020)")
    return df


# Fonction : ramener LIEUX à une ligne par accident
# Input  : lieux (DataFrame) — table LIEUX nettoyée
#          regle (str)       — règle de réduction (cf. REGLE_GRAIN_LIEUX)
# Output : DataFrame — 1 ligne par Num_Acc, avec nb_voies_accident
# Note   : LIEUX compte 430 628 lignes pour 382 721 accidents. Elle a exactement
#          1 ligne par accident de 2019 à 2022, puis environ 1,29 à partir de
#          2023 (une ligne par voie aux intersections). Sans réduction, toute
#          jointure gonfle les comptages de 29 % à partir de 2023.
#          "premiere_voie" garde la première voie listée — ce qui SUPPOSE que
#          c'est la voie principale de l'accident. L'hypothèse est assumée et
#          documentée en D-011 ; le nombre de voies est conservé pour ne rien
#          perdre.
def reduire_lieux_au_grain_accident(lieux, regle=REGLE_GRAIN_LIEUX):
    if regle != "premiere_voie":
        raise ValueError(
            f"Règle de grain inconnue : {regle!r}. "
            "Seule 'premiere_voie' est implémentée ; les options B et C sont "
            "décrites dans D-011 et restent à trancher en séance."
        )
    nb_voies = lieux.groupby("Num_Acc", observed=True).size().rename("nb_voies_accident")
    reduite = lieux.drop_duplicates(subset="Num_Acc", keep="first").copy()
    reduite = reduite.merge(nb_voies, on="Num_Acc", how="left")
    print(f"  LIEUX réduite : {len(lieux)} lignes → {len(reduite)} accidents "
          f"(max {int(nb_voies.max())} voies pour un accident)")
    return reduite


# Fonction : nettoyer une table brute (identifiants, types, bornes)
# Input  : nom (str)       — nom de la table ("caracteristiques", "lieux"…)
#          df (DataFrame)  — la table brute, toutes colonnes en texte
#          codes (set)     — codes signifiant « non renseigné »
# Output : DataFrame — table nettoyée et typée
# Note   : l'ordre des opérations compte. On nettoie les identifiants AVANT tout
#          le reste (sinon les jointures échouent), puis on normalise dep, puis
#          on convertit les mesures en nombres, et seulement ensuite on borne.
def nettoyer_table(nom, df, codes):
    df = df.copy()
    print(f"\n{nom.upper()} — {len(df)} lignes x {df.shape[1]} colonnes")

    for colonne in IDENTIFIANTS[nom]:
        df[colonne] = retirer_espaces(df[colonne])

    if "dep" in df.columns:
        avant = df["dep"].nunique()
        df["dep"] = normaliser_departement(df["dep"])
        print(f"  dep normalisé : {avant} → {df['dep'].nunique()} modalités")

    for colonne in MESURES[nom]:
        df[colonne] = en_nombre(df[colonne], codes)

    # Tout ce qui reste en texte et n'est ni identifiant ni mesure est un code.
    deja_traite = set(IDENTIFIANTS[nom]) | set(MESURES[nom]) | set(COLONNES_AJOUTEES)
    for colonne in df.columns:
        if colonne in deja_traite or colonne in COLONNES_ECARTEES or colonne == "hrmn":
            continue
        df[colonne] = en_categorie(df[colonne], codes)

    if nom == "lieux":
        df["vma"], n_vma = borner_mesure(df["vma"], *VMA_BORNES)
        df["larrout"], n_lar = borner_mesure(df["larrout"], maxi=LARROUT_MAX)
        print(f"  vma hors {list(VMA_BORNES)} → manquante : {n_vma} valeurs")
        print(f"  larrout > {LARROUT_MAX} m → manquante : {n_lar} valeurs")

    ecartees = [c for c in COLONNES_ECARTEES if c in df.columns]
    if ecartees:
        df = df.drop(columns=ecartees)
        for colonne in ecartees:
            print(f"  colonne écartée — {colonne} : {COLONNES_ECARTEES[colonne]}")
    return df


# Fonction : construire la table « accidents », 1 ligne par accident
# Input  : propres (dict) — les 4 tables nettoyées
# Output : DataFrame — CARACTÉRISTIQUES + LIEUX réduite + compteurs dérivés
# Note   : la jointure est contrôlée par validate="one_to_one" : si LIEUX n'avait
#          pas été réduite au bon grain, pandas lèverait une erreur au lieu de
#          multiplier silencieusement les lignes.
def construire_table_accidents(propres):
    accidents = construire_horodatage(propres["caracteristiques"].copy())
    accidents = marquer_coordonnees_suspectes(accidents)

    lieux = reduire_lieux_au_grain_accident(propres["lieux"])
    accidents = accidents.merge(
        lieux.drop(columns=["annee_fichier"]),
        on="Num_Acc", how="left", validate="one_to_one",
    )

    usagers, vehicules = propres["usagers"], propres["vehicules"]
    compteurs = pd.DataFrame({
        "nb_vehicules": vehicules.groupby("Num_Acc", observed=True).size(),
        "nb_usagers": usagers.groupby("Num_Acc", observed=True).size(),
        "nb_tues": usagers.assign(_t=est_code(usagers["grav"], GRAV_TUE))
                          .groupby("Num_Acc", observed=True)["_t"].sum(),
    })
    accidents = accidents.merge(compteurs, on="Num_Acc", how="left", validate="one_to_one")

    # Un accident sans usager référencé compte 0 tué, pas un tué inconnu : la
    # jointure à gauche a introduit des manquants qu'on ramène à 0 tout de suite.
    # Les types sont forcés pour ne pas dépendre de la version de pandas (cf. D-018).
    accidents["nb_tues"] = accidents["nb_tues"].fillna(0).astype("int64")
    # Un accident est mortel dès qu'au moins une personne impliquée est tuée.
    accidents["accident_mortel"] = (accidents["nb_tues"] > 0).astype(bool)

    # D-012 : on signale les véhicules sans usager, on ne les supprime pas.
    # Le rattachement se fait sur id_vehicule, seule clé unique (cf. Q18).
    sans_usager = ~vehicules["id_vehicule"].isin(set(usagers["id_vehicule"]))
    orphelins = (
        vehicules.loc[sans_usager, "Num_Acc"]
        .value_counts()
        .rename("nb_vehicules_sans_usager")
    )
    accidents = accidents.merge(orphelins, left_on="Num_Acc", right_index=True, how="left")
    accidents["nb_vehicules_sans_usager"] = (
        accidents["nb_vehicules_sans_usager"].fillna(0).astype("Int64")
    )
    print(f"\n  accidents : {len(accidents)} lignes, "
          f"{int(accidents['accident_mortel'].sum())} mortels "
          f"({100 * accidents['accident_mortel'].mean():.1f} %)")
    return accidents


# Fonction : construire la table « usagers » enrichie, 1 ligne par personne
# Input  : propres (dict)       — les 4 tables nettoyées
#          accidents (DataFrame) — la table accidents déjà construite
# Output : DataFrame — USAGERS + caractéristiques du véhicule + contexte accident
# Note   : la jointure usagers → véhicules se fait sur **id_vehicule**, et non
#          sur le couple (Num_Acc, num_veh) auquel on pourrait penser. Mesuré :
#          id_vehicule est unique dans VÉHICULES (653 712 valeurs distinctes pour
#          653 712 lignes) et couvre 100 % des usagers sans aucun orphelin, alors
#          que (Num_Acc, num_veh) présente 112 lignes en collision — 106 en 2019,
#          4 en 2022, 2 en 2024. Joindre sur ce couple multiplierait donc des
#          lignes d'usagers. Cf. Q18 de docs/dataset.md.
#          L'âge est calculé puis borné : au-delà de AGE_MAX ans, l'année de
#          naissance est jugée fausse et l'âge devient manquant (ligne conservée).
def construire_table_usagers(propres, accidents):
    usagers = reconstruire_id_usager(propres["usagers"].copy())

    colonnes_vehicule = ["id_vehicule", "catv", "obs", "obsm", "choc", "manv", "motor"]
    usagers = usagers.merge(
        propres["vehicules"][colonnes_vehicule],
        on="id_vehicule", how="left", validate="many_to_one",
    )

    contexte = ["Num_Acc", "date", "date_heure", "heure", "jour_semaine", "dep",
                "agg", "lum", "atm", "catr", "vma", "accident_mortel",
                "coordonnees_suspectes", "lat", "long"]
    usagers = usagers.merge(
        accidents[contexte], on="Num_Acc", how="left", validate="many_to_one",
    )

    usagers["age"] = usagers["date"].dt.year - usagers["an_nais"]
    usagers["age"], n_age = borner_mesure(usagers["age"], mini=0, maxi=AGE_MAX)
    print(f"  âge hors [0 ; {AGE_MAX}] → manquant : {n_age} valeurs")

    # D-018 — gravité non renseignée (419 usagers, code " -1") → est_tue vaut False,
    # exactement comme pour nb_tues et accident_mortel, via la même fonction.
    # Ce choix rend est_tue utilisable comme cible binaire sans valeur manquante,
    # mais il ne convient PAS tel quel à un taux de mortalité : au dénominateur, il
    # faut d'abord filtrer sur grav renseignée, sinon les 419 gravités inconnues
    # comptent comme des survivants (cf. notebook 04 et docs/decisions.md D-018).
    usagers["est_tue"] = est_code(usagers["grav"], GRAV_TUE)
    print(f"  usagers : {len(usagers)} lignes, {int(usagers['est_tue'].sum())} tués")
    return usagers


# Fonction : vérifier la cohérence des tables produites
# Input  : accidents (DataFrame), usagers (DataFrame)
#          brutes (dict) — les 4 tables brutes, pour comparer les volumes
# Output : None — lève une AssertionError au premier problème détecté
# Note   : ces contrôles sont le filet de sécurité du module. Ils vérifient que
#          rien n'a été perdu ni multiplié en silence, et que les variables
#          dérivées sont plausibles. Les tests unitaires de ce module sont le
#          fichier tests/test_data_cleaning.py, piloté par Oussama.
def verifier_coherence(accidents, usagers, brutes):
    assert len(accidents) == len(brutes["caracteristiques"]), (
        f"accidents : {len(accidents)} lignes au lieu de "
        f"{len(brutes['caracteristiques'])} — la jointure a changé le nombre d'accidents"
    )
    assert accidents["Num_Acc"].is_unique, "accidents : Num_Acc n'est pas unique"
    assert len(usagers) == len(brutes["usagers"]), (
        f"usagers : {len(usagers)} lignes au lieu de {len(brutes['usagers'])}"
    )
    assert usagers["id_usager"].notna().all(), "usagers : id_usager incomplet"

    manquantes = accidents["date_heure"].isna().sum()
    assert manquantes == 0, f"accidents : {manquantes} dates illisibles"

    age = usagers["age"].dropna()
    assert age.between(0, AGE_MAX).all(), "usagers : âge hors bornes après nettoyage"
    vma = accidents["vma"].dropna()
    assert vma.between(*VMA_BORNES).all(), "accidents : vma hors bornes après nettoyage"

    # Le nombre de tués doit se retrouver à l'identique dans les deux tables.
    # ATTENTION : nb_tues et est_tue passent tous deux par est_code(). Les comparer
    # entre eux ne prouverait donc rien — ils ne peuvent pas diverger par
    # construction. Le contrôle utile est le troisième terme : un comptage refait
    # DIRECTEMENT sur le texte brut, sans réutiliser est_code(). Si un jour la
    # normalisation des codes se casse, c'est cette comparaison qui le dira, et
    # c'est elle qui aurait rattrapé un "2" devenu "2.0" ou " 2" en silence.
    tues_accidents = int(accidents["nb_tues"].sum())
    tues_usagers = int(usagers["est_tue"].sum())
    tues_brut = int(
        brutes["usagers"]["grav"].astype("string").str.strip().eq(str(GRAV_TUE)).sum()
    )
    assert tues_accidents == tues_usagers == tues_brut, (
        f"incohérence sur le nombre de tués : {tues_accidents} côté accidents, "
        f"{tues_usagers} côté usagers, {tues_brut} comptés directement dans les "
        f"fichiers bruts — la normalisation du code gravité est en cause"
    )
    print(f"\n  contrôles de cohérence : OK ({tues_usagers} tués recoupés sur les "
          f"fichiers bruts, {len(accidents)} accidents, {len(usagers)} usagers)")


# Fonction : écrire les tables nettoyées en Parquet
# Input  : tables (dict)  — {nom: DataFrame} à écrire
#          config (dict)  — configuration, pour le chemin data/processed
# Output : dict — {nom: Path} des fichiers écrits
# Note   : Parquet conserve les types (dates, catégories), contrairement au CSV
#          qu'il faudrait retyper à chaque relecture. Ces fichiers ne sont pas
#          versionnés : ils se régénèrent par ce module.
def ecrire_parquet(tables, config):
    dossier = get_path(config, "processed")
    chemins = {}
    for nom, df in tables.items():
        chemin = Path(dossier) / f"{nom}.parquet"
        df.to_parquet(chemin, index=False)
        taille = chemin.stat().st_size / 1_048_576
        print(f"  écrit {chemin.name:<20} {len(df):>8} lignes  {taille:6.1f} Mo")
        chemins[nom] = chemin
    return chemins


# Fonction : exécuter tout le nettoyage, du brut aux tables propres
# Input  : config (dict)  — configuration issue de load_config
#          brutes (dict)  — les 4 tables brutes ; chargées si None
# Output : dict — {"accidents": DataFrame, "usagers": DataFrame}
def nettoyer(config, brutes=None):
    if brutes is None:
        brutes = load_all(config)
    codes = codes_manquants(config)

    print("=" * 70)
    print("NETTOYAGE — règles D-009 à D-017 (propositions, à valider le 26/11)")
    print("=" * 70)
    propres = {nom: nettoyer_table(nom, brutes[nom], codes) for nom in TABLES}

    print("\n" + "-" * 70)
    accidents = construire_table_accidents(propres)
    usagers = construire_table_usagers(propres, accidents)

    verifier_coherence(accidents, usagers, brutes)
    return {"accidents": accidents, "usagers": usagers}


# Exécution directe (python -m src.data_cleaning) : pipeline complet.
if __name__ == "__main__":
    cfg = load_config("config/config.yaml")
    resultat = nettoyer(cfg)
    print("\nÉcriture dans data/processed/ :")
    ecrire_parquet(resultat, cfg)
