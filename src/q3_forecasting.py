"""
q3_forecasting.py — Requête temporelle Q3 du projet BAAC : prévision mensuelle.

Question métier traitée (fiche Q3, docs/decisions.md) :
    « Combien d'accidents corporels faut-il attendre chaque mois de 2026 en
      France, et avec quelle marge d'incertitude ? »

Démarche (fiche Q3, §5) :
    A. construire la série mensuelle et les indicatrices de confinement
    B. décomposer, tester la stationnarité (ADF), lire ACF et PACF
    C. point de comparaison : prévision naïve saisonnière
    D. SARIMA de période 12, ordre choisi par AIC sur 2019-2024
    E. évaluer sur 2025 et en validation glissante (2023, 2024)
    F. réentraîner sur 2019-2025 et prévoir 2026

Pilote : Richard — Copilote : Clément (cf. docs/repartition.md)

Usage : python -m src.q3_forecasting
"""

import sys
from pathlib import Path

# Permet aussi de résoudre src lorsque le fichier de test est lancé directement.
racine_projet = Path(__file__).resolve().parents[1]
if str(racine_projet) not in sys.path:
    sys.path.insert(0, str(racine_projet))

import itertools
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tools.sm_exceptions import (
    ConvergenceWarning,
    EstimationWarning,
    InterpolationWarning,
)
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tsa.stattools import acf, adfuller, kpss, pacf

from src.data_loading import get_path, load_config
from src.evaluation import comparer, couverture, mesurer_prevision

# =====================================================================
# PARAMÈTRES — choix de la fiche Q3, retenus le 26/11
# =====================================================================

# Territoire de la série : France entière, et non la métropole de D-003.
# D-003 écarte les DOM et COM pour les CARTES et le clustering (Q4), parce
# qu'ils écrasent l'échelle et faussent les distances. Une série temporelle
# n'a pas ce problème : un accident à La Réunion compte comme un autre.
# Valeurs possibles : "france_entiere" | "metropole".
TERRITOIRE = "france_entiere"

# Fiche Q3, §4, option C — une indicatrice PAR mois de confinement.
# Une indicatrice unique pour les quatre mois forcerait un même effet, alors
# que l'écart au même mois des autres années va de −32 % (mai) à −73 % (avril).
# Ces indicatrices valent 0 en 2026 : on suppose qu'il n'y aura pas de
# nouveau confinement. Juin et décembre 2020 (−18 %, −10 %) et le début 2021
# restent atypiques mais NE sont PAS corrigés : c'est dit dans les limites.
MOIS_CONFINEMENT = ["2020-03", "2020-04", "2020-05", "2020-11"]

# Période saisonnière : 12 mois.
PERIODE = 12

# Fiche Q3, §6 — dernière année utilisée pour CHOISIR le modèle. 2025 est
# réservée au test final : si elle servait aussi au diagnostic (étape B) ou à
# la grille AIC (étape D), le score obtenu sur 2025 serait optimiste.
DERNIERE_ANNEE_SELECTION = 2024

# Fiche Q3, §6 — années prévues pour évaluer les modèles. Chacune est prévue
# avec les SEULES années antérieures (validation glissante), puis 2025 sert de
# test final. 2021 et 2022 ne sont pas utilisées : la prévision naïve de 2021
# reposerait sur 2020, et SARIMA n'aurait que deux ans d'historique.
ANNEES_VALIDATION = [2023, 2024]
ANNEE_TEST = 2025

# Nombre de retards lus sur l'ACF et la PACF : deux cycles annuels, pour voir
# les pics aux retards 12 et 24.
NB_RETARDS = 24

# Étape D — différenciation FIXÉE par le diagnostic de l'étape B : d = 0, D = 1.
# Elle n'entre pas dans la grille : l'AIC ne se compare qu'entre modèles de
# même différenciation (fiche §5), parce que différencier change les données
# dont on calcule la vraisemblance.
DIFFERENCIATION = 0
DIFFERENCIATION_SAISONNIERE = 1

# Grille des ordres ARMA autour du candidat de l'étape B, SARIMA(1,0,0)(0,1,1).
# 3 × 3 × 2 × 2 = 36 modèles. Au-delà de 2, on ajouterait des paramètres que
# 72 mois ne permettent pas d'estimer correctement.
GRILLE = {"p": [0, 1, 2], "q": [0, 1, 2], "P": [0, 1], "Q": [0, 1]}

# Pas de constante : avec D = 1, une constante ajouterait une tendance
# linéaire au niveau de la série, que la décomposition (étape B) ne montre
# pas. Mesuré le 26/11 : la constante dégrade l'AIC des meilleurs modèles.
TENDANCE = "n"

# Itérations de l'optimiseur. Avec le défaut de statsmodels (50), 56 des 72
# premiers modèles essayés le 26/11 ne convergeaient pas ; avec 1 000, tous
# convergent. Un modèle non convergé a des coefficients et un AIC faux.
MAX_ITERATIONS = 1000

# Un coefficient MA de valeur absolue ≥ 0,99 est à la FRONTIÈRE de
# l'inversibilité : l'estimation est instable et ses écarts-types ne valent
# rien. Constaté le 26/11 sur SARIMA(1,0,0)(0,1,1) : MA saisonnier = −1,0000.
SEUIL_FRONTIERE = 0.99

# Test de Ljung-Box sur les résidus (fiche §5, point 6) : H0 = « les résidus
# ne sont pas autocorrélés ». On veut p > 0,05 aux retards 12 et 24.
RETARDS_LJUNG_BOX = [12, 24]
SEUIL_LJUNG_BOX = 0.05

# Étape E — niveau de l'intervalle de prévision (fiche §6 : intervalle à 95 %).
NIVEAU_INTERVALLE = 0.95

# Étape F — années exclues du profil saisonnier PUBLIÉ (fiche §3 et §7) :
# 2020 et 2021 sont perturbées par la crise sanitaire et déformeraient le
# « mois type ». Le modèle, lui, est estimé sur toute la série.
ANNEES_HORS_PROFIL = [2020, 2021]

NOMS_MOIS = dict(enumerate(
    ["janv.", "févr.", "mars", "avr.", "mai", "juin",
     "juil.", "août", "sept.", "oct.", "nov.", "déc."],
    start=1,
))

# =====================================================================


# Fonction : charger les accidents nécessaires à la série
# Input  : config (dict) — configuration du projet
# Output : DataFrame — colonnes date et dep, une ligne par accident
# Note   : seules deux colonnes sont lues ; la table complète n'est pas utile ici.
def charger_accidents(config):
    chemin = Path(get_path(config, "processed")) / "accidents.parquet"
    if not chemin.exists():
        raise FileNotFoundError(
            f"{chemin} absent. Exécutez python -m src.data_cleaning pour "
            "régénérer les tables nettoyées."
        )
    return pd.read_parquet(chemin, columns=["Num_Acc", "date", "dep"])


# Fonction : restreindre les accidents au territoire étudié
# Input  : accidents (DataFrame) — avec une colonne dep
#          territoire (str) — "france_entiere" ou "metropole"
# Output : DataFrame — les accidents du territoire
# Note   : un département de métropole a un code à 2 caractères (01 à 95, 2A,
#          2B) ; les DOM et COM ont un code à 3 chiffres (971, 976, 988…).
def filtrer_territoire(accidents, territoire=TERRITOIRE):
    if territoire == "france_entiere":
        return accidents
    if territoire == "metropole":
        return accidents.loc[accidents["dep"].astype(str).str.len() == 2]
    raise ValueError(
        f"Territoire inconnu : {territoire!r}. Attendu : 'france_entiere' ou 'metropole'."
    )


# Fonction : compter les accidents par mois
# Input  : accidents (DataFrame) — avec une colonne date
#          frequence (str) — fréquence pandas, "MS" pour « début de mois »
#          annees (list[int]) — années attendues, pour vérifier la couverture
# Output : Series — nombre d'accidents par mois, indexée par le 1er du mois,
#          avec une fréquence déclarée (statsmodels en a besoin pour prévoir)
# Note   : un mois absent n'est PAS remplacé par 0. Dans ce jeu de données, un
#          mois sans aucun accident corporel est impossible : un trou signale
#          un fichier manquant au chargement, et doit arrêter le calcul plutôt
#          que fausser la série en silence.
def construire_serie(accidents, frequence, annees):
    serie = accidents.set_index("date").resample(frequence).size()
    serie.name = "accidents"

    attendus = pd.date_range(
        f"{min(annees)}-01-01", f"{max(annees)}-12-01", freq=frequence
    )
    manquants = attendus.difference(serie.index[serie > 0])
    if len(manquants):
        raise ValueError(
            f"{len(manquants)} mois sans accident dans la série, ce qui signale "
            f"un fichier manquant : {[d.strftime('%Y-%m') for d in manquants]}"
        )
    en_trop = serie.index.difference(attendus)
    if len(en_trop):
        raise ValueError(
            f"Mois hors du périmètre {min(annees)}-{max(annees)} : "
            f"{[d.strftime('%Y-%m') for d in en_trop]}"
        )
    return serie.asfreq(frequence)


# Fonction : créer les indicatrices des mois de confinement
# Input  : index (DatetimeIndex) — mois de la série (ou de la période à prévoir)
#          mois_confinement (list[str]) — mois au format "AAAA-MM"
# Output : DataFrame — une colonne par mois de confinement, 1 ce mois-là et 0
#          ailleurs ; sur 2026, toutes les colonnes valent 0
def variables_confinement(index, mois_confinement=MOIS_CONFINEMENT):
    mois = index.strftime("%Y-%m")
    return pd.DataFrame(
        {f"confinement_{m}": (mois == m).astype(int) for m in mois_confinement},
        index=index,
    )


# Fonction : vérifier la cohérence de la série et de ses indicatrices
# Input  : serie (Series), accidents (DataFrame) — la table d'origine filtrée
#          exogenes (DataFrame) — sortie de variables_confinement
# Output : None — lève une AssertionError au premier problème détecté
def verifier_serie(serie, accidents, exogenes):
    # Aucun accident perdu ni compté deux fois entre la table et la série.
    assert serie.sum() == len(accidents), (
        f"la série compte {serie.sum()} accidents pour {len(accidents)} en table"
    )
    # Un seul accident par Num_Acc : sinon, la série compterait des doublons.
    assert accidents["Num_Acc"].is_unique, "Num_Acc en double dans la table"
    # Chaque indicatrice repère exactement un mois de la série.
    assert (exogenes.sum() == 1).all(), (
        f"indicatrices mal placées : {exogenes.sum().to_dict()}"
    )
    print(f"\n  contrôles de la série : OK ({len(serie)} mois, "
          f"{serie.sum()} accidents, {exogenes.shape[1]} indicatrices)")


# Fonction : exécuter l'étape A (série et indicatrices)
# Input  : config (dict)
# Output : tuple (Series, DataFrame) — la série et ses indicatrices
def preparer_serie(config):
    accidents = filtrer_territoire(charger_accidents(config))
    serie = construire_serie(
        accidents,
        config["analysis"]["forecasting"]["frequency"],
        config["scope"]["years"],
    )
    exogenes = variables_confinement(serie.index)
    verifier_serie(serie, accidents, exogenes)
    return serie, exogenes


# ---------------------------------------------------------------------
# Étape B — diagnostic : décomposition, stationnarité, autocorrélations
# ---------------------------------------------------------------------

# Fonction : garder la période servant à choisir le modèle
# Input  : serie (Series), exogenes (DataFrame)
#          derniere_annee (int) — dernière année incluse
# Output : tuple (Series, DataFrame) — les deux, coupés au 31 décembre
def periode_selection(serie, exogenes, derniere_annee=DERNIERE_ANNEE_SELECTION):
    fin = str(derniere_annee)
    return serie.loc[:fin], exogenes.loc[:fin]


# Fonction : décomposer la série en tendance, saisonnalité et résidu
# Input  : serie (Series), periode (int)
# Output : DataFrame — colonnes observe, tendance, saison, residu
#          (observe = tendance + saison + residu)
# Note   : STL en version ROBUSTE plutôt que seasonal_decompose. La version
#          classique calcule la saisonnalité par une moyenne : avril 2020 (−73 %)
#          tirerait vers le bas le profil d'avril de TOUTES les années. La
#          version robuste donne un poids quasi nul aux points aberrants, qui
#          restent alors dans le résidu, là où on doit les voir.
#          Décomposition additive : l'amplitude saisonnière ne grandit pas
#          avec le niveau, qui est à peu près stable.
def decomposer(serie, periode=PERIODE):
    stl = STL(serie, period=periode, robust=True).fit()
    return pd.DataFrame({
        "observe": serie,
        "tendance": stl.trend,
        "saison": stl.seasonal,
        "residu": stl.resid,
    })


# Fonction : retirer de la série l'effet estimé des confinements
# Input  : serie (Series), exogenes (DataFrame) — indicatrices de confinement
#          periode (int)
# Output : Series — la série sans l'effet des mois de confinement
# Note   : SERT AU DIAGNOSTIC SEULEMENT (tests et ACF). Avril 2020 ferait sinon
#          croire à une rupture de niveau et fausserait le test ADF comme les
#          autocorrélations. L'effet est estimé par une régression sur les
#          indicatrices ET les mois de l'année : sans les mois, on attribuerait
#          au confinement une part de la saisonnalité normale.
#          Le modèle final (étape D) estime ces effets lui-même.
def corriger_confinement(serie, exogenes, periode=PERIODE):
    mois = pd.get_dummies(
        serie.index.month, prefix="mois", drop_first=True, dtype=int
    ).set_index(serie.index)
    explicatives = sm.add_constant(pd.concat([exogenes, mois], axis=1))
    effets = sm.OLS(serie, explicatives).fit().params[exogenes.columns]
    return serie - exogenes.mul(effets, axis=1).sum(axis=1)


# Fonction : tester la stationnarité de la série et de ses différences
# Input  : serie (Series), periode (int)
# Output : DataFrame — par transformation : p-valeurs ADF et KPSS, verdict
# Note   : les deux tests ont des hypothèses OPPOSÉES, d'où l'intérêt de les
#          croiser. ADF : H0 = « non stationnaire » (on veut p < 0,05).
#          KPSS : H0 = « stationnaire » (on veut p > 0,05). Une série n'est
#          déclarée stationnaire que si les deux concordent.
#          KPSS n'a de table que jusqu'à p = 0,10 : au-delà, il renvoie 0,10
#          avec un avertissement, qu'on traduit par « ≥ 0,10 ».
def tester_stationnarite(serie, periode=PERIODE):
    transformations = {
        "série": serie,
        f"différence saisonnière ({periode})": serie.diff(periode),
        "différences saisonnière + simple": serie.diff(periode).diff(),
    }
    lignes = []
    for nom, valeurs in transformations.items():
        valeurs = valeurs.dropna()
        # result_object=False : on garde le tuple (statistique, p-valeur, …).
        # statsmodels 0.15 (version figée) prévient que le défaut changera.
        p_adf = adfuller(valeurs, autolag="AIC", result_object=False)[1]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", InterpolationWarning)
            p_kpss = kpss(
                valeurs, regression="c", nlags="auto", result_object=False
            )[1]
        lignes.append({
            "transformation": nom,
            "mois": len(valeurs),
            "p_adf": round(p_adf, 3),
            "p_kpss": round(p_kpss, 3),
            "stationnaire": bool(p_adf < 0.05 and p_kpss > 0.05),
        })
    return pd.DataFrame(lignes)


# Fonction : calculer l'ACF et la PACF d'une série
# Input  : serie (Series), nb_retards (int)
# Output : DataFrame — par retard : acf, pacf, et la borne de significativité
#          à 95 % (± 1,96 / √n), au-delà de laquelle un pic est réel
def autocorrelations(serie, nb_retards=NB_RETARDS):
    valeurs = serie.dropna()
    return pd.DataFrame({
        "retard": range(1, nb_retards + 1),
        "acf": acf(valeurs, nlags=nb_retards)[1:],
        "pacf": pacf(valeurs, nlags=nb_retards)[1:],
        "borne": 1.96 / np.sqrt(len(valeurs)),
    })


# ---------------------------------------------------------------------
# Étape C — point de comparaison : la prévision naïve saisonnière
# ---------------------------------------------------------------------

# Fonction : prévoir une année par « le même mois de l'année précédente »
# Input  : serie (Series) — série mensuelle complète
#          annee (int) — année à prévoir
#          periode (int)
# Output : Series — 12 valeurs prévues, indexées par les mois de `annee`
# Note   : c'est le modèle à battre. S'il fait aussi bien que SARIMA, le
#          modèle complexe n'apporte rien et on retient le naïf (fiche §6).
#          Seule l'année `annee - 1` est utilisée : aucune donnée de l'année
#          prévue n'entre dans la prévision.
def prevision_naive_saisonniere(serie, annee, periode=PERIODE):
    precedente = serie.loc[str(annee - 1)]
    if len(precedente) != periode:
        raise ValueError(
            f"{annee - 1} n'a que {len(precedente)} mois : la prévision naïve "
            f"de {annee} demande une année complète."
        )
    # Dates de l'année prévue obtenues en décalant celles de l'année précédente :
    # elles gardent ainsi l'unité de stockage de la série (cf. evaluation._aligner).
    cible = precedente.index + pd.DateOffset(years=1)
    return pd.Series(precedente.to_numpy(), index=cible, name="naif_saisonnier")


# Fonction : évaluer la prévision naïve sur les années de validation et de test
# Input  : serie (Series)
#          annees (list[int]) — années prévues, chacune séparément
# Output : DataFrame — MAE, RMSE, MAPE par année, plus la moyenne des années
#          de validation (critère de la règle de décision, fiche §6)
def evaluer_naive(serie, annees=(*ANNEES_VALIDATION, ANNEE_TEST)):
    scores = {}
    for annee in annees:
        prevu = prevision_naive_saisonniere(serie, annee)
        scores[("naïf saisonnier", str(annee))] = mesurer_prevision(
            serie.loc[str(annee)], prevu
        )
    tableau = comparer(scores)
    validation = [str(a) for a in annees if a in ANNEES_VALIDATION]
    if validation:
        moyenne = tableau.xs("naïf saisonnier").loc[validation].mean()
        tableau.loc[("naïf saisonnier", "moyenne validation"), :] = moyenne
    return tableau


# ---------------------------------------------------------------------
# Étape D — SARIMA : grille d'ordres choisie par AIC, contrôle des résidus
# ---------------------------------------------------------------------

# Fonction : ajuster un SARIMA avec les indicatrices de confinement
# Input  : serie (Series), exogenes (DataFrame) — mêmes dates que serie
#          ordre (tuple) — (p, d, q) ; ordre_saisonnier (tuple) — (P, D, Q, s)
#          tendance (str), max_iterations (int)
# Output : résultat statsmodels, avec deux attributs ajoutés :
#          converge (bool) et a_la_frontiere (bool)
# Note   : modèle de régression à erreurs SARIMA. Les indicatrices agissent
#          sur le NIVEAU de la série, et SARIMA modélise ce qui reste. Leur
#          coefficient se lit donc directement : « en avril 2020, X accidents
#          de moins qu'attendu » (fiche §7).
#          Les EstimationWarning de démarrage (« Using zeros as starting
#          parameters ») sont normaux et sans effet : ils sont masqués. Les
#          ConvergenceWarning, eux, sont gardés dans l'attribut converge.
def ajuster_sarima(
    serie,
    exogenes,
    ordre,
    ordre_saisonnier,
    tendance=TENDANCE,
    max_iterations=MAX_ITERATIONS,
):
    with warnings.catch_warnings(record=True) as avertissements:
        warnings.simplefilter("always")
        warnings.simplefilter("ignore", EstimationWarning)
        resultat = SARIMAX(
            serie,
            exog=exogenes,
            order=ordre,
            seasonal_order=ordre_saisonnier,
            trend=tendance,
        ).fit(disp=False, maxiter=max_iterations)
    resultat.converge = not any(
        issubclass(a.category, ConvergenceWarning) for a in avertissements
    )
    coefficients_ma = resultat.params.filter(like="ma.")
    resultat.a_la_frontiere = bool((coefficients_ma.abs() >= SEUIL_FRONTIERE).any())
    return resultat


# Fonction : tester l'autocorrélation des résidus (Ljung-Box)
# Input  : resultat (résultat statsmodels), retards (list[int])
# Output : DataFrame — par retard : statistique et p-valeur
# Note   : les 12 premiers résidus sont écartés : avec D = 1, le modèle n'a
#          pas encore d'année précédente à soustraire, et ces résidus valent
#          presque la série elle-même. model_df retire du nombre de degrés de
#          liberté les paramètres ARMA estimés, comme le veut le test.
def tester_residus(resultat, retards=RETARDS_LJUNG_BOX):
    ordre = resultat.model.order
    saisonnier = resultat.model.seasonal_order
    nb_parametres = ordre[0] + ordre[2] + saisonnier[0] + saisonnier[2]
    debut = saisonnier[1] * saisonnier[3] + ordre[1]
    test = acorr_ljungbox(
        resultat.resid.iloc[debut:], lags=retards, model_df=nb_parametres
    )
    return test.rename(columns={"lb_stat": "statistique", "lb_pvalue": "p_valeur"})


# Fonction : estimer tous les modèles de la grille et les classer par AIC
# Input  : serie (Series), exogenes (DataFrame), grille (dict)
#          d (int), D (int), periode (int)
# Output : DataFrame — par modèle : ordre, AIC, BIC, convergence, frontière,
#          p-valeurs de Ljung-Box ; trié par AIC croissant
def grille_sarima(
    serie,
    exogenes,
    grille=GRILLE,
    d=DIFFERENCIATION,
    D=DIFFERENCIATION_SAISONNIERE,
    periode=PERIODE,
):
    lignes = []
    for p, q, P, Q in itertools.product(grille["p"], grille["q"], grille["P"], grille["Q"]):
        resultat = ajuster_sarima(serie, exogenes, (p, d, q), (P, D, Q, periode))
        residus = tester_residus(resultat)
        lignes.append({
            "modele": f"SARIMA({p},{d},{q})({P},{D},{Q}){periode}",
            "ordre": (p, d, q),
            "ordre_saisonnier": (P, D, Q, periode),
            "aic": resultat.aic,
            "bic": resultat.bic,
            "converge": resultat.converge,
            "a_la_frontiere": resultat.a_la_frontiere,
            **{f"ljung_box_{r}": residus.loc[r, "p_valeur"] for r in residus.index},
        })
    return pd.DataFrame(lignes).sort_values("aic").reset_index(drop=True)


# Fonction : retenir le meilleur modèle VALIDE de la grille
# Input  : grille (DataFrame) — sortie de grille_sarima
# Output : Series — la ligne du modèle retenu
# Note   : « valide » = convergé, pas à la frontière, et résidus sans
#          autocorrélation (Ljung-Box p > 0,05 à tous les retards). Parmi
#          eux, le plus faible AIC. Un AIC bas sur un modèle invalide ne
#          prouve rien : ses coefficients ne sont pas fiables.
def choisir_modele(grille):
    colonnes_lb = [c for c in grille.columns if c.startswith("ljung_box_")]
    valides = grille.loc[
        grille["converge"]
        & ~grille["a_la_frontiere"]
        & (grille[colonnes_lb] > SEUIL_LJUNG_BOX).all(axis=1)
    ]
    if valides.empty:
        raise ValueError("Aucun modèle valide dans la grille : élargir la grille ou revoir d et D.")
    return valides.iloc[0]


# ---------------------------------------------------------------------
# Étape E — évaluation hors échantillon et règle de décision
# ---------------------------------------------------------------------

# Fonction : prévoir une année avec SARIMA, estimé sur les seules années antérieures
# Input  : serie (Series), exogenes (DataFrame) — série complète et indicatrices
#          ordre, ordre_saisonnier (tuple) — l'ordre retenu à l'étape D
#          annee (int) — année prévue ; niveau (float) — niveau de l'intervalle
# Output : DataFrame — 12 lignes : prevision, bas, haut
# Note   : les COEFFICIENTS sont réestimés à chaque fois sur les années
#          antérieures. L'ORDRE, lui, a été choisi sur 2019-2024 : la
#          validation de 2023 et 2024 est donc légèrement optimiste, et c'est
#          2025, jamais vue, qui fait foi (fiche §6).
def prevoir_sarima(serie, exogenes, ordre, ordre_saisonnier, annee, niveau=NIVEAU_INTERVALLE):
    fin = str(annee - 1)
    resultat = ajuster_sarima(serie.loc[:fin], exogenes.loc[:fin], ordre, ordre_saisonnier)
    futur = exogenes.loc[str(annee)]
    prevision = resultat.get_forecast(steps=len(futur), exog=futur)
    intervalle = prevision.conf_int(alpha=1 - niveau)
    return pd.DataFrame(
        {
            "prevision": prevision.predicted_mean.to_numpy(),
            "bas": intervalle.iloc[:, 0].to_numpy(),
            "haut": intervalle.iloc[:, 1].to_numpy(),
        },
        index=futur.index,
    )


# Fonction : évaluer SARIMA et la prévision naïve sur les mêmes années
# Input  : serie (Series), exogenes (DataFrame), ordre, ordre_saisonnier (tuple)
#          annees (list[int])
# Output : tuple (DataFrame, dict) — tableau comparatif (MAE, RMSE, MAPE et
#          couverture de l'intervalle par modèle et par année) et les
#          prévisions SARIMA de chaque année, pour les tracer
def evaluer_modeles(
    serie,
    exogenes,
    ordre,
    ordre_saisonnier,
    annees=(*ANNEES_VALIDATION, ANNEE_TEST),
):
    nom_sarima = (
        f"SARIMA({','.join(map(str, ordre))})"
        f"({','.join(map(str, ordre_saisonnier[:3]))}){ordre_saisonnier[3]}"
    )
    scores, previsions = {}, {}
    for annee in annees:
        reel = serie.loc[str(annee)]
        prevu = prevoir_sarima(serie, exogenes, ordre, ordre_saisonnier, annee)
        previsions[annee] = prevu
        scores[(nom_sarima, str(annee))] = {
            **mesurer_prevision(reel, prevu["prevision"]),
            "couverture 95 % (%)": couverture(reel, prevu["bas"], prevu["haut"]),
        }
        scores[("naïf saisonnier", str(annee))] = mesurer_prevision(
            reel, prevision_naive_saisonniere(serie, annee)
        )
    tableau = comparer(scores).sort_index(level=["modèle", "période"])
    validation = [str(a) for a in annees if a in ANNEES_VALIDATION]
    for modele in tableau.index.get_level_values("modèle").unique():
        tableau.loc[(modele, "moyenne validation"), :] = (
            tableau.xs(modele).loc[validation].mean()
        )
    return tableau.sort_index(level=["modèle", "période"]), previsions


# Fonction : appliquer la règle de décision de la fiche (§6)
# Input  : tableau (DataFrame) — sortie de evaluer_modeles
#          annee_test (int)
# Output : dict — modele_retenu, et les MAE comparées qui justifient le choix
# Note   : SARIMA n'est retenu que s'il bat le naïf sur DEUX critères : la MAE
#          de l'année de test ET la MAE moyenne de validation. Gagner sur un
#          seul pourrait être de la chance ; sinon, on garde le plus simple.
def appliquer_regle(tableau, annee_test=ANNEE_TEST):
    mae = tableau["MAE"]
    modeles = mae.index.get_level_values("modèle").unique()
    sarima = next(m for m in modeles if m.startswith("SARIMA"))
    naif = "naïf saisonnier"
    gagne_test = mae[(sarima, str(annee_test))] < mae[(naif, str(annee_test))]
    gagne_validation = (
        mae[(sarima, "moyenne validation")] < mae[(naif, "moyenne validation")]
    )
    return {
        "modele_retenu": sarima if gagne_test and gagne_validation else naif,
        "gagne_test": bool(gagne_test),
        "gagne_validation": bool(gagne_validation),
        "mae_test": {sarima: mae[(sarima, str(annee_test))], naif: mae[(naif, str(annee_test))]},
        "mae_validation": {
            sarima: mae[(sarima, "moyenne validation")],
            naif: mae[(naif, "moyenne validation")],
        },
    }


# ---------------------------------------------------------------------
# Étape F — réestimation sur 2019-2025 et prévision de 2026
# ---------------------------------------------------------------------

# Fonction : créer les indicatrices des mois à prévoir
# Input  : serie (Series) — pour la date de départ ; horizon (int) — mois
#          exogenes (DataFrame) — pour reprendre les mêmes colonnes
# Output : DataFrame — indicatrices à 0 sur les mois futurs (aucun confinement
#          supposé), indexées dans l'unité de stockage de la série
def exogenes_futures(serie, horizon, exogenes):
    dernier = serie.index[-1]
    index = pd.DatetimeIndex(
        [dernier + pd.DateOffset(months=m) for m in range(1, horizon + 1)],
        freq=serie.index.freq,
    )
    return variables_confinement(index)[exogenes.columns]


# Fonction : prévoir les mois qui suivent la série
# Input  : serie (Series), exogenes (DataFrame), ordre, ordre_saisonnier (tuple)
#          horizon (int), modele (str) — "sarima" ou "naif", niveau (float)
# Output : tuple (DataFrame, résultat | None) — prévision (prevision, bas,
#          haut) et le modèle ajusté sur TOUTE la série, pour lire ses
#          coefficients ; None pour le naïf, qui n'a pas d'intervalle
def prevoir_futur(
    serie,
    exogenes,
    ordre,
    ordre_saisonnier,
    horizon,
    modele="sarima",
    niveau=NIVEAU_INTERVALLE,
):
    futur = exogenes_futures(serie, horizon, exogenes)
    if modele == "naif":
        annee = futur.index[0].year
        prevu = prevision_naive_saisonniere(serie, annee)
        return pd.DataFrame(
            {"prevision": prevu.to_numpy(), "bas": np.nan, "haut": np.nan},
            index=futur.index,
        ), None
    resultat = ajuster_sarima(serie, exogenes, ordre, ordre_saisonnier)
    prevision = resultat.get_forecast(steps=horizon, exog=futur)
    intervalle = prevision.conf_int(alpha=1 - niveau)
    return pd.DataFrame(
        {
            "prevision": prevision.predicted_mean.to_numpy(),
            "bas": intervalle.iloc[:, 0].to_numpy(),
            "haut": intervalle.iloc[:, 1].to_numpy(),
        },
        index=futur.index,
    ), resultat


# Fonction : lire l'effet estimé de chaque mois de confinement
# Input  : resultat (résultat statsmodels), niveau (float)
# Output : DataFrame — par mois : effet (accidents), bornes de l'intervalle,
#          p-valeur et effet en % du niveau attendu sans confinement
# Note   : l'effet est en NOMBRE d'accidents, parce que les indicatrices
#          agissent sur le niveau (modèle de régression). Le pourcentage le
#          rapporte à ce qu'on aurait attendu : observé − effet.
def effets_confinement(resultat, serie, niveau=NIVEAU_INTERVALLE):
    colonnes = [c for c in resultat.params.index if c.startswith("confinement_")]
    intervalle = resultat.conf_int(alpha=1 - niveau).loc[colonnes]
    effets = pd.DataFrame({
        "effet": resultat.params[colonnes],
        "bas": intervalle.iloc[:, 0],
        "haut": intervalle.iloc[:, 1],
        "p_valeur": resultat.pvalues[colonnes],
    })
    effets.index = [c.removeprefix("confinement_") for c in colonnes]
    observe = serie.loc[pd.to_datetime(effets.index)].to_numpy()
    effets["effet_pct"] = 100 * effets["effet"] / (observe - effets["effet"])
    return effets


# Fonction : calculer le profil saisonnier « mois type »
# Input  : serie (Series), annees_exclues (list[int])
# Output : DataFrame — par mois civil (1 à 12) : moyenne d'accidents et écart
#          en % à la moyenne des 12 mois
# Note   : indicateur de la fiche §7 (« juin compte 15 % d'accidents de plus
#          qu'un mois moyen »). Calculé SANS 2020 et 2021, qui déformeraient
#          le mois type ; le modèle, lui, utilise toutes les années.
def profil_saisonnier(serie, annees_exclues=ANNEES_HORS_PROFIL):
    retenue = serie.loc[~serie.index.year.isin(annees_exclues)]
    moyenne = retenue.groupby(retenue.index.month).mean()
    profil = pd.DataFrame({
        "mois": moyenne.index,
        "accidents_moyens": moyenne.to_numpy(),
        "ecart_pct": (100 * (moyenne / moyenne.mean() - 1)).to_numpy(),
    })
    profil["libelle"] = profil["mois"].map(NOMS_MOIS)
    return profil


# ---------------------------------------------------------------------
# Requête complète
# ---------------------------------------------------------------------

# Fonction : exécuter toute la requête Q3, étapes A à F
# Input  : config (dict)
# Output : dict — toutes les sorties intermédiaires, pour le notebook et le
#          dashboard (série, diagnostic, grille, évaluation, décision,
#          prévision 2026, effets des confinements, profil saisonnier)
def executer_q3(config):
    serie, exogenes = preparer_serie(config)
    serie_sel, exogenes_sel = periode_selection(serie, exogenes)

    corrigee = corriger_confinement(serie_sel, exogenes_sel)
    grille = grille_sarima(serie_sel, exogenes_sel)
    retenu = choisir_modele(grille)
    ordre, saisonnier = retenu["ordre"], retenu["ordre_saisonnier"]

    evaluation, previsions_test = evaluer_modeles(serie, exogenes, ordre, saisonnier)
    decision = appliquer_regle(evaluation)

    horizon = config["analysis"]["forecasting"]["horizon"]
    modele = "naif" if decision["modele_retenu"].startswith("naïf") else "sarima"
    prevision, ajuste = prevoir_futur(serie, exogenes, ordre, saisonnier, horizon, modele)
    # Les effets des confinements se lisent sur le SARIMA ajusté sur toute la
    # série, même si le naïf était retenu pour prévoir (il n'en estime aucun).
    if ajuste is None:
        ajuste = ajuster_sarima(serie, exogenes, ordre, saisonnier)

    return {
        "serie": serie,
        "exogenes": exogenes,
        "decomposition": decomposer(serie_sel),
        "stationnarite": tester_stationnarite(corrigee),
        "autocorrelations": autocorrelations(corrigee.diff(PERIODE)),
        "grille": grille,
        "modele_retenu": retenu,
        "evaluation": evaluation,
        "previsions_test": previsions_test,
        "decision": decision,
        "prevision": prevision,
        "modele_final": ajuste,
        "residus": tester_residus(ajuste),
        "effets_confinement": effets_confinement(ajuste, serie),
        "profil": profil_saisonnier(serie),
    }


# Fonction : vérifier la cohérence des résultats de Q3
# Input  : resultat (dict) — sortie de executer_q3
# Output : None — lève une AssertionError au premier problème détecté
def verifier_q3(resultat):
    prevision, serie = resultat["prevision"], resultat["serie"]

    # La prévision commence le mois qui suit la série, sans trou ni recouvrement.
    attendu = serie.index[-1] + pd.DateOffset(months=1)
    assert prevision.index[0] == attendu, f"la prévision commence en {prevision.index[0]}"
    assert len(prevision) == 12, f"{len(prevision)} mois prévus au lieu de 12"

    # Des accidents ne peuvent pas être négatifs ; l'intervalle encadre la prévision.
    assert (prevision["prevision"] > 0).all(), "prévision négative"
    if prevision["bas"].notna().all():
        assert (prevision["bas"] <= prevision["prevision"]).all()
        assert (prevision["prevision"] <= prevision["haut"]).all()

    # Le modèle final est valide selon les mêmes critères que la grille.
    modele = resultat["modele_final"]
    assert modele.converge, "le modèle final n'a pas convergé"
    assert not modele.a_la_frontiere, "le modèle final est à la frontière"
    assert (resultat["residus"]["p_valeur"] > SEUIL_LJUNG_BOX).all(), (
        "résidus du modèle final autocorrélés"
    )

    # Le profil saisonnier est centré : ses écarts se compensent sur l'année.
    assert abs(resultat["profil"]["ecart_pct"].sum()) < 1e-9

    print(f"\n  contrôles de Q3 : OK (modèle {resultat['decision']['modele_retenu']}, "
          f"{len(prevision)} mois prévus à partir de {prevision.index[0]:%Y-%m})")


# Fonction : écrire les résultats de Q3 pour le dashboard
# Input  : resultat (dict), config (dict)
# Output : dict — {nom: Path} des fichiers écrits
# Note   : dans data/final/, comme Q2 : petites tables (quelques dizaines de
#          lignes) destinées au dashboard (D-024, CONTRIBUTING §7).
def ecrire_resultats(resultat, config):
    dossier = Path(get_path(config, "final"))
    historique = resultat["serie"].rename("accidents").to_frame()
    tables = {
        "q3_serie_mensuelle": historique.rename_axis("mois").reset_index(),
        "q3_prevision_2026": resultat["prevision"].rename_axis("mois").reset_index(),
        "q3_evaluation": resultat["evaluation"].reset_index(),
        "q3_profil_saisonnier": resultat["profil"],
        "q3_effets_confinement": resultat["effets_confinement"].rename_axis("mois").reset_index(),
    }
    chemins = {}
    for nom, table in tables.items():
        chemin = dossier / f"{nom}.csv"
        # lineterminator="\n" : sous Windows, pandas écrirait des fins de ligne
        # CRLF, alors que le dépôt impose LF (.gitattributes). Chaque exécution
        # ferait alors apparaître ces fichiers comme modifiés sans changement.
        table.to_csv(
            chemin, index=False, encoding="utf-8", float_format="%.4f",
            lineterminator="\n",
        )
        print(f"  écrit {chemin.name:<30} {len(table):>4} lignes  "
              f"{chemin.stat().st_size / 1024:6.1f} Ko")
        chemins[nom] = chemin
    return chemins


# Exécution directe (python -m src.q3_forecasting).
if __name__ == "__main__":
    cfg = load_config("config/config.yaml")

    print("=" * 70)
    print(f"Q3 PRÉVISION — {TERRITOIRE}, sélection sur 2019-{DERNIERE_ANNEE_SELECTION}, "
          f"test sur {ANNEE_TEST}")
    print("=" * 70)
    sortie = executer_q3(cfg)
    serie = sortie["serie"]
    print(f"\n  A. série : {len(serie)} mois, {serie.sum()} accidents, "
          f"de {serie.index[0]:%Y-%m} à {serie.index[-1]:%Y-%m}")

    print("\n  B. stationnarité de la série corrigée des confinements :")
    print(sortie["stationnarite"].to_string(index=False))

    grille = sortie["grille"]
    print(f"\n  D. grille : {len(grille)} modèles, {grille['converge'].sum()} convergés, "
          f"{grille['a_la_frontiere'].sum()} à la frontière")
    print(f"     modèle retenu : {sortie['modele_retenu']['modele']} "
          f"(AIC {sortie['modele_retenu']['aic']:.2f})")

    print("\n  E. évaluation hors échantillon :")
    print(sortie["evaluation"].round(1).to_string())
    decision = sortie["decision"]
    print(f"\n     règle de décision → {decision['modele_retenu']} "
          f"(meilleur en test : {decision['gagne_test']}, "
          f"en validation : {decision['gagne_validation']})")

    print("\n  F. prévision 2026 :")
    print(sortie["prevision"].round(0).to_string())
    print(f"     total 2026 : {sortie['prevision']['prevision'].sum():.0f} accidents")
    print("\n     effets des confinements (modèle sur 2019-2025) :")
    print(sortie["effets_confinement"].round(3).to_string())
    print("\n     profil saisonnier (hors 2020-2021) :")
    print(sortie["profil"].set_index("libelle")["ecart_pct"].round(1).to_string())

    verifier_q3(sortie)
    print("\nÉcriture dans data/final/ :")
    ecrire_resultats(sortie, cfg)
