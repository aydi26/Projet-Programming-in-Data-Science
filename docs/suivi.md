# Suivi du projet

> Mis à jour par le **coordinateur de la semaine** à la fin de chaque séance. Le détail des tâches vit dans **GitHub Issues / Projects** ; ce fichier en est la synthèse.

**Dernière mise à jour** : 30/11/2026 — **D-031 validée en séance : Q4 reste sur HDBSCAN.** Situation au 28/11 : étapes 2 à 7 terminées ; **les 4 requêtes sont faites** (Q4 : PR #41) et branchées sur le dashboard (PR #40, #42) ; README réécrit, checklist de conformité mise à jour ; Q4 passée à HDBSCAN par Richard en l'absence de Clément (D-031, proposée) ; restent la validation de la fiche Q4 et de D-031 en séance (30/11), D-005 chez Clément, **le passage du dépôt en public** et le gel du code le 02/12
**Phase en cours** : P4 — Modéliser. Séance du 26/11 tenue : D-003 à D-030 validées (sauf D-005), **chef d'équipe Richard, rendu le 08/12/2026** (cf. `comptes_rendus/2026-11-26_seance-02.md`)

## Avancement par étape

| # | Étape | Statut | Jalon |
|---|---|---|---|
| 1 | Contexte et objectifs | 🟢 Terminé | J1 |
| 2 | Identification et récupération des données | 🟢 Terminé : dataset validé par l'enseignant (D-001), périmètre 2019-2025 (D-002), `data_loading.py` + 20 tests (PR #15, #16) | J1 ✅* |
| 3 | Exploration initiale | 🟢 Terminé : notebook 01, tâche 1 du sujet (PR #17 à #19) | J2 ✅ |
| 4 | Qualité des données | 🟢 Terminé : notebook 02 (PR #20) | J2 ✅ |
| 5 | Nettoyage et prétraitement | 🟢 Terminé, règles validées le 26/11 (D-009 à D-017) : `data_cleaning.py` (PR #21), notebook 03 (PR #22), `test_data_cleaning.py` (11 tests) | J2 ✅ |
| 6 | EDA approfondie | 🟢 Terminé : notebook 04 (14 graphiques, 14 constats chiffrés) — PR #24 | J3 |
| 7 | Visualisation et tendances | 🟡 En cours : `src/visualization.py` tient les 14 figures du notebook 04 (PR #24) ; le dashboard l'utilise depuis le 26/11 (5 vues de synthèse ajoutées) | J3 |
| 8 | Problématiques métier | 🟡 Fiches **Q1** (d'après le travail d'Oussama), **Q2** (PR #35) et **Q3** (PR #29 à #31) rédigées au même format en 10 sections, précédées d'un **socle commun** aux 4 requêtes (`decisions.md`). Fiche Q3 validée (D-028 à D-030) ; fiche **Q4** rédigée par Clément (PR #41), 🟡 proposée. Restent à trancher : 5 points du §10 de Q1, 4 de Q2 et 5 de Q4 | J3 |
| 9 | Feature Engineering | 🟡 Variables **communes** faites : `src/feature_engineering.py` + 20 tests + dictionnaire (`dataset.md` §5.5). Reste les encodages propres à chaque requête, dans les modules `q*` | J4 |
| 10 | Préparation à la modélisation | 🟡 Fait pour Q2 : seuil de support justifié par balayage (D-027). Fait pour Q3 : découpage chronologique, avec choix du modèle sur 2019-2024, validation glissante sur 2023-2024 et test sur 2025 (D-029, D-030). Fait pour Q4 : métropole, 4 coordonnées suspectes exclues, 4 réglages DBSCAN mesurés sur les 361 589 accidents, échantillonnage écarté mesures à l'appui (fiche Q4 §3) | J4 |
| 11 | Les 4 requêtes (+ ML éventuel) | 🟡 **Q1** (PR #27), **Q2** (PR #28, effectifs corrigés en PR #33) et **Q3** (PR #32) faites, ainsi que **Q4** (PR #41, Clément) : DBSCAN haversine, 4 313 clusters, 37,2 % de bruit. Le 28/11, Richard la passe à **HDBSCAN** en l'absence de Clément (D-031, ✅ validée le 30/11) : 653 clusters, 33,0 % de bruit, silhouette +0,52 | J4 |
| 12 | Évaluation | 🟡 `src/evaluation.py` créé (MAE, RMSE, MAPE, couverture d'intervalle, tableau comparatif, PR #32). Q3 est évaluée contre une prévision naïve saisonnière. Q4 : silhouette haversine, silhouette de référence (étiquettes permutées) et part de bruit (PR #41). Reste Q2 (règles non triviales) | J4 |
| 13 | Interprétation | 🟡 Synthèse proposée le 28/11 (`interpretation.md`) : fil rouge « volume ≠ gravité », 5 messages clés avec leur limite, limites communes, plan des slides. À valider en séance le 30/11 ; message Q4 réécrit pour HDBSCAN le 28/11 (la mortalité croît avec l'étendue des clusters) | J4 |
| 14 | Restitution et livrables | ⚪ À faire | J5 |

Légende : ⚪ À faire · 🟡 En cours · 🟢 Terminé · 🔴 Bloqué

**Tests** : **214 tests** passent le 28/11 dans l'environnement figé de Richard, dont les 14 tests d'environnement (D-005), 23 pour le dashboard, 17 pour Q4 (10 ajoutés par Richard pour HDBSCAN, l'étendue des clusters et le cache) et 5 pour l'assemblage du notebook final. Une **CI GitHub Actions** (`.github/workflows/tests.yml`) relance à chaque PR tous les tests hors environnement et hors chargement réseau : nettoyage, visualisation, variables dérivées, Q1 à Q4, évaluation et dashboard, sous les versions figées.

## Prochaines actions

| Action | Responsable | Échéance |
|---|---|---|
| ~~Committer le notebook 04 (EDA) sur une branche, puis ouvrir une PR~~ | Richard (+ Oussama) | ✅ 25/11 (PR #24) |
| ~~`src/visualization.py` : reprendre les graphiques de l'EDA sous forme de fonctions réutilisables (étape 7)~~ | Clément (+ Adrian) | ✅ 25/11 (PR #24) |
| ~~Corriger `est_tue` (valeurs NA → `False`) dans `data_cleaning.py`~~ → consigné en **D-018** | Adrian (+ Richard) | ✅ 25/11 |
| **Relire PR #24** : `visualization.py` est piloté par Clément, qui doit valider le renommage `tracer_taux_mortel` → `tracer_taux` et les ajouts `compter_modalites` / `GABARIT` | Clément | 26/11 |
| ~~Relire la correction d'`en_nombre()` (espaces insécables) dans `data_cleaning.py`~~ → **correcte**, les espaces insécables et les virgules décimales sont bien traités. Trois non-renseignés déguisés chiffrés et versés dans **D-009** : `(1)` vaut 54 073 valeurs de `pr` et 54 819 de `pr1` (12,6 % des lignes), `#VALEURMULTI`/`#ERREUR` 129 de `nbv` | Adrian (+ Richard) | ✅ 25/11 |
| ~~**Écrire la fonction de chargement INSEE dans `src/data_loading.py`**~~ → faite et fusionnée avec Q1 (PR #27). Le **bonus +1** est donc acquis côté code ; reste à décider du sort des 7 départements sans population (ligne suivante) | Oussama (+ Adrian) | ✅ 26/11 |
| **Valider la fiche Q1** : 5 points à trancher (§10), dont les **7 territoires sans population INSEE** (975, 976, 977, 978, 986, 987, 988 — 4 635 accidents, 1,21 %). Option B proposée et déjà appliquée : gardés en volume et en gravité, taux pour 100 000 laissé manquant | Tous | séance |
| ~~**Q1 : mise en conformité avec Q2 et Q3**~~ → `verifier_q1()` (totaux conservés), export `data/final/q1_departements.csv` et `q1_tranches_horaires.csv`, exécution directe, chemin lu dans la config, 4 tests ; conclusion du notebook 05 corrigée (en volume, milieu de journée et pointe du soir sont au coude à coude ; par heure, la pointe du soir l'emporte). Résultats inchangés | Richard (+ Oussama) | ✅ 26/11 |
| **Relancer le notebook 03** dans l'environnement figé : `nb_tues` et `accident_mortel` sont passés en types numpy (D-018), les dtypes affichés dans ses sorties sont périmés | Richard | 26/11 |
| ~~Trouver une **source officielle INSEE** des populations par département et renseigner son URL dans `config.yaml` (bonus +1)~~ → URL vérifiée le 25/11 par Adrian : l'archive répond, `donnees_departements.csv` existe, `;`/UTF-8, colonnes `DEP` (déjà sur 2 caractères, donc joignable avec `dep`) et `PMUN`, 100 départements. Tout ce que décrit le commentaire est exact | Oussama (+ Adrian) | ✅ 25/11 |
| Passer `pytest tests/test_environment.py` dans un `.venv` installé depuis `requirements.txt`, et consigner le résultat dans D-005. **Inclut les deux nouveaux pins `numexpr` et `bottleneck`, non validés**. ✅ Fait par Richard le 26/11 (3.14.1, 14/14) ; ✅ Oussama (3.14.8, 14/14 le 21/11, revalidé le 25/11 avec les deux pins), résultat qu'il avait consigné sur sa branche, reporté dans D-005 le 26/11. Si le chemin du dépôt est long, créer le venv **hors du dépôt** (voir le piège Windows dans D-005) | Clément | 27/11 |
| ~~Ajouter l'en-tête `# Fonction / # Input / # Output` aux fonctions du notebook 02~~ | Clément | ✅ 25/11 |
| Décider comment les 14 figures du notebook 04 arrivent dans le livrable : elles sont au format `plotly_mimetype` et **ne s'affichent ni sur GitHub ni dans un export nbconvert simple** (export HTML avec plotly.js, ou PNG dans `reports/figures/` via `kaleido`) | Oussama (+ Clément) | 27/11 |
| **Analyser la mortalité des piétons séparément** (66 794 usagers), exclus du constat 14 par D-019 faute de dénominateur d'exposition | à attribuer le 26/11 | — |
| ~~`src/feature_engineering.py` : variables **communes** (tranche d'âge, tranche horaire, week-end, férié, famille de véhicule)~~ → D-020 à D-024 | Adrian (+ Oussama) | ✅ 25/11 (PR #25) |
| ~~**Q2 motifs fréquents**~~ → `src/q2_frequent_patterns.py` + notebook 06 + tests (PR #28), puis **fiche Q2** au format de celle de Q3 (PR #35). La question du §1 reste **posée en hypothèse** : à confirmer ou reformuler en séance | Adrian (+ Oussama) | ✅ 26/11 |
| **Valider la fiche Q2** : 4 points restent à trancher (§10 de la fiche ; le seuil l'a été par D-027), dont l'ajout de `vma` aux items et le sort de `pattern_mining` dans `config.yaml` | Tous | séance |
| ~~**Rédiger la fiche Q4**~~ → rédigée au format des trois autres, avec ses mesures (PR #41) | Clément (+ Richard) | ✅ 27/11 |
| ~~**Q4 clustering spatial**~~ → `src/q4_spatial_clustering.py` + notebook 08 + 7 tests, métriques dans `evaluation.py` et carte dans `visualization.py` (7 tests de plus) (PR #41). Reproductible : relancer le module ne modifie aucun fichier | Clément (+ Richard) | ✅ 27/11 |
| **Valider la fiche Q4 en séance (§10)** : le code a été fusionné avant la validation, et `config.yaml` porte encore `[À VALIDER]`. Point principal : **silhouette négative** (−0,076) et **un cluster de 95 493 accidents** autour de Paris (42 % des accidents en cluster). Mesures complémentaires ajoutées au §10 de la fiche : silhouette de +0,30 sur les 126 clusters d'au moins 100 accidents ; **HDBSCAN** (`min_cluster_size=100`) : 653 clusters, 33,0 % de bruit, plus grand cluster 10 034 accidents, **silhouette +0,52**, mais 39 min par exécution. Deux options à trancher : garder DBSCAN avec un seuil d'affichage, ou passer à HDBSCAN avant le gel. **Le 28/11, Richard propose HDBSCAN (D-031) et l'applique** (voir ligne suivante). ✅ **30/11 : HDBSCAN validé en séance (D-031)** | Les 4 | 30/11 |
| ~~**Q4 en HDBSCAN**~~ → réalisé par Richard le 28/11 pour Clément, indisponible, en le créditant : option `method` dans `q4_spatial_clustering.py` (DBSCAN reproduit à l'octet près), mesure de l'étendue des clusters, tests, notebook 08 réexécuté, `data/final/q4_*.csv` régénérés, fiche Q4 et `interpretation.md` (message 5) mis à jour. **Résultat clé** : les clusters les plus mortels sont des zones étendues (rayon médian 5,2 km contre 0,6 km), pas des points noirs. **À faire** : prévenir Clément, qui présentera Q4 | Richard (pour Clément) | ✅ 28/11 |
| ~~**Q2 : corriger les effectifs des règles**~~ → la colonne `accidents` valait les accidents **mortels** de chaque règle et se lisait comme le total (règle de tête : « 4 041 accidents » pour 24 783 accidents concernés, dont 4 041 mortels). Remplacée par `accidents_concernes` et `accidents_mortels`, contrôlés par `verifier_q2()`. Résultats inchangés ; notebook 06, D-027 et CSV mis à jour (PR #33) | Richard (+ Adrian) | ✅ 26/11 |
| ~~**Q3 prévision**~~ → `src/q3_forecasting.py` + notebook 07 + 23 tests, `src/evaluation.py` + 7 tests (PR #32). SARIMA(0,0,1)(1,1,0)₁₂ avec 4 indicatrices de confinement. Il bat la prévision naïve en validation (MAE 230 contre 292) et en test 2025 (151 contre 166). **Prévision 2026 : 54 814 accidents** (D-028 à D-030) | Richard (+ Clément) | ✅ 26/11 |
| **Relire Q3 et valider D-028 à D-030**, dont le choix de la France entière pour la série (écart assumé avec D-003) | Clément | 27/11 |
| **Valider le passage de `forecasting.frequency` de `"M"` à `"MS"`** dans `config.yaml` : pandas 3.1.1 refuse `"M"` (D-028) | Oussama | 27/11 |
| **Q3 : l'intervalle à 95 % est trop large** (couverture de 100 % sur les 36 mois testés). Pistes : indicatrices pour les autres mois atypiques de 2020-2021, ou nombre de jours ouvrés et fériés par mois comme régresseur (`jours_feries()` existe déjà). Publié tel quel en attendant, et signalé dans le notebook 07 | Richard (+ Clément) | à décider |
| **Lancer le notebook 07 dans l'environnement figé** (noyau « Python (baac, versions figées) » chez Richard) : avec d'autres versions de numpy et scipy, la grille choisit un autre modèle à 0,6 point d'AIC près (D-029) | Tous | permanent |
| ~~**CSV de `data/final/` en fins de ligne LF**~~ → sous Windows, Q2 et Q3 les écrivaient en CRLF et chaque exécution les faisait apparaître modifiés (PR #33) | Richard | ✅ 26/11 |
| **Renseigner `min_support` et `min_confidence` dans `config.yaml`** : toujours à `null`. Q2 utilise ses propres paramètres (D-027, support 0,01, justifié par un balayage) ; il faut soit reporter ces valeurs dans la config, soit retirer les clés pour éviter deux sources de vérité | Adrian (+ Oussama) | 27/11 |
| **Ajouter la vitesse (`vma`) aux items de Q2 ?** C'est probablement le facteur sous-jacent de plusieurs règles, et son absence explique l'artefact « Chaussée=Normale » parmi les règles les plus mortelles (D-026). L'ajouter demande de la discrétiser, donc une décision | Adrian (+ Oussama) | à décider |
| ~~**Fusionner le dashboard**~~ → `dashboard/app.py` repris de la base d'Oussama (onglets, en-tête, export HTML) et **branché par Richard sur `data/final/`** : il ne recalcule plus rien. La version de `oussama_project_tasks` refaisait Q2 (apriori sur 50 000 accidents), Q3 (un autre SARIMA) et Q4 (son propre DBSCAN), avec des résultats différents de ceux validés. 6 onglets (vue d'ensemble, Q1 à Q4, méthodologie), filtres sur Q1, Q2 et Q3, contrôle de cohérence des totaux, export HTML autonome ; 22 tests. **Reste : Oussama relit la PR et doit savoir le présenter** | Richard (base : Oussama) | ✅ 26/11 |
| ~~**Q4 dans le dashboard**~~ → contrat respecté par la PR #41. L'onglet Q4 trace désormais la carte du notebook 08 (`tracer_clusters_q4`), avec un filtre « accidents minimum par cluster » (100 par défaut : sous ce seuil, 2 881 clusters de moins de 10 accidents écrasaient l'échelle de couleur), les métriques de `q4_evaluation.csv`, une phrase dans la vue d'ensemble et un contrôle de cohérence Q4 / Q1 | Richard | ✅ 27/11 |
| Corriger la feuille de route (étape 9) ou rejeter **D-024** : elle annonce les tables enrichies dans `data/final/`, qui est versionné — 48 Mo de Parquet régénérable dans le dépôt | Clément | 26/11 |
| ~~Préparer l'ordre du jour de la **séance commune du 26/11**~~ | Coordinateur S2 (Clément) | ✅ 25/11 |
| ~~🤝 **Séance du 26/11**~~ → tenue à 4 : D-003, D-004 et D-007 à D-030 validées telles que proposées ; **D-006 : chef d'équipe Richard, rendu le 08/12/2026** ; D-005 reste ouverte (Clément, Oussama). Fiches Q1, Q2 et Q4 encore à rédiger (cf. `comptes_rendus/2026-11-26_seance-02.md`) | Tous | ✅ 26/11 |
| ~~**Recaler le calendrier sur le rendu du 08/12**~~ → fait (`organisation_equipe.md` §4, `repartition.md` §5.2) : **Q4 et dashboard dans `main` le 30/11**, 🔒 **gel du code le 02/12** (J4), livrables prêts et démos blanches le **06/12** (J5), **dépôt DVLC le 07/12**, 08/12 en secours. ML optionnel abandonné sauf avance | Richard (+ Clément) | ✅ 26/11 |
| ~~**Assembler le notebook final**~~ → `scripts/assembler_notebook.py` génère `deliverables/Richard_kuete_notebook.ipynb` depuis `src/` (D-004) : membres et dépôt, imports, 181 fonctions avec en-tête, explications des indicateurs, bloc `main` qui exécute tout (description T1, nettoyage, exploration, Q1 à Q4) et lance le dashboard. Cache des étiquettes HDBSCAN pour que la **démo** tienne en 2 à 3 min au lieu d'une heure. **Reste** : relecture par Adrian (copilote), régénération après le gel | Richard (+ Adrian) | ✅ 28/11 |
| ~~**Refonte visuelle du dashboard**~~ → en-tête (membres, dépôt), onglets, bandeau « le volume n'est pas la gravité », une carte par requête avec son chiffre clé, encadrés de lecture et de limite, tableaux au format français. Graphiques (`visualization.py`, communs aux notebooks) : gabarit et palette validée (bleu = volume, rouge = gravité, gris = référence), une seule teinte pour la gravité au lieu de l'arc-en-ciel, deux panneaux au lieu d'un double axe (Q1), étiquettes sélectives sur le nuage (Q1), carte Q4 lisible **hors ligne** (elle était vide dans l'export). Notebook final réassemblé et réexécuté | Richard | ✅ 28/11 |
| **Renommer les livrables d'après le chef d'équipe** : ✅ préfixe fixé à **`Richard_kuete`** (`deliverables/README.md`, D-006). L'export du dashboard s'écrit désormais directement sous `deliverables/Richard_kuete_dashboard.html` (`paths.dashboard_export` dans `config.yaml`) : à régénérer au J5, une fois Q4 faite (`python dashboard/app.py`) | Richard | ✅ 26/11 |
| Vérifier que le dépôt est **public**, que les 4 membres y sont invités et que `main` est protégée ; supprimer les branches déjà fusionnées | Clément | 26/11 |
| **Rappeler la convention de nommage des branches** (`CONTRIBUTING.md` §2) : 4 des 8 PR fusionnées utilisent une branche personnelle (`richard_*`, `clément_*`), ce que le guide interdit — et c'est noté au barème (tâche 4) | Clément | 26/11 |

**Compléments à porter à la séance du 26/11** (issus du notebook 03) :
- **D-009** : nommer les non-renseignés déguisés de LIEUX — `"(1)"` dans `pr`/`pr1`, `#VALEURMULTI`/`#ERREUR` dans `nbv` (Q19 de `dataset.md`) ;
- **D-012** : 98 % des véhicules sans usager sont en 2019-2020, probablement un effet de l'ancien format de fichier ;
- **D-013** : ajouter une borne basse pour `larrout` (largeurs de 0 m conservées) ;
- **D-015** : mentionner les 164 lignes d'USAGERS identiques en 2019-2020 (personnes distinctes, conservées).

**Compléments issus de l'audit du 25/11** (PR #24, issue #23) :
- **D-018** : `est_tue` vaut `False` pour les 419 gravités non renseignées. **Aucun effet sur les résultats publiés** (23 392 tués avant comme après) : l'intérêt est en aval, pour avoir une cible binaire propre. En revanche, tout **taux** doit filtrer `grav.notna()` au dénominateur ;
- **D-019** : les piétons sont exclus du taux par catégorie de véhicule. Le BAAC les rattache au véhicule qui les a heurtés : sans ce filtre, l'indicateur mesurait l'inverse de ce qu'il annonçait (tramway 2,49 % → **0,00 %**, train 16,16 % → **0,32 %**) ;
- **effectifs minimaux** : chaque comparaison de taux annonce désormais combien de modalités elle compare, écarte et trace. Le constat 6 écartait **6 départements sur 107** en silence ; les constats 7, 8, 10 et 14 en écartaient aussi (1, 1, 2 et 7).

**Compléments issus de l'étape 9** (PR #25) — tous chiffrés, à porter en séance :
- **D-021** : la nuit est presque **trois fois** plus meurtrière par accident que la pointe du matin (12,1 % à 3h contre 4,2 % à 8h), alors que le volume y est le plus bas. Volume et gravité varient en sens inverse : un comptage horaire ne se lit jamais comme un niveau de risque. À reprendre dans Q1 et à la soutenance ;
- **D-022** : le vendredi (5,62 % de mortels) est plus proche du jeudi (5,21 %) que du samedi (6,79 %). La convention « vendredi = week-end » n'est pas soutenue par les données ;
- **D-024** : écart assumé avec la feuille de route, qui place les tables enrichies dans `data/final/` — soit 48 Mo de Parquet régénérable dans un dépôt versionné.

## Blocages

| Blocage | Depuis | Piste |
|---|---|---|
| ~~Règles de nettoyage D-009 à D-017 non validées~~ → validées le 26/11 | 20/11 | ✅ levé |
| ~~Chef d'équipe et date limite inconnus (D-006)~~ → Richard, rendu le 08/12/2026 ; reste à **recaler le calendrier** (prochaines actions) | 17/11 | ✅ levé le 26/11 |
| *J1 validée sauf D-005 : l'environnement figé n'est plus à confirmer que chez Clément (Adrian, Richard et Oussama : ✅)* | 18/11 | Voir prochaines actions |

## Décisions en attente
**D-005** seulement (environnement figé à mesurer chez Clément) → voir [`decisions.md`](decisions.md).
✅ Tranchées : D-001 (dataset validé par l'enseignant) et D-002 (2019-2025) le 18/11/2026 ; D-003, D-004 et D-006 à D-030 le 26/11/2026 (compte rendu de la séance 02) ; D-031 (HDBSCAN pour Q4) le 30/11/2026.

---

## Conformité au sujet (checklist de rendu)

### Barème
- [x] **T1 (2 pts)** *(notebook 01)* : nombre de colonnes et types, lignes × colonnes, valeurs manquantes par colonne, plage de chaque variable, description en langage courant
- [x] **T2a (1 pt)** *(notebook 05, `q1_aggregation.py`)* : requête d'agrégation, avec visualisation et explication. 5 points du §10 de la fiche à trancher en séance
- [x] **T2b (2 pts)** *(notebook 06, `q2_frequent_patterns.py`)* : motifs fréquents, avec visualisation et explication. 4 points du §10 à trancher
- [x] **T2c (2 pts)** *(notebook 07, `q3_forecasting.py`)* : requête temporelle (prévision), avec visualisation et explication. Fiche validée (D-028 à D-030)
- [x] **T2d (2 pts)** *(notebook 08, `q4_spatial_clustering.py`)* : requête spatiale (clustering), avec visualisation et explication. Faite ; HDBSCAN validé en séance le 30/11 (D-031)
- [x] **T3 (2 pts)** *(`dashboard/app.py`)* : dashboard avec les 4 requêtes, les **noms des membres** et le **nom du dataset** (vérifié par `test_creer_app_affiche_equipe_dataset_et_six_onglets`)
- [ ] **T4 (1 pt)** : dépôt GitHub **public** (code, données, résultats). ⚠️ **Le 28/11, le dépôt répond 404 sans authentification : il est privé.** Seul son propriétaire (`aydi26`) peut le passer en public (Settings → General → Danger Zone → Change visibility)
- [ ] **T5 (8 pts)** : slides de 5 min et démo (chacun des 4 doit être prêt)
- [x] **Bonus (+1)** : dataset externe (INSEE), dans `load_insee_population` et Q1

### Pénalités à éviter
- [x] Code organisé en fonctions, dans GitHub, avec un README informatif (−2) : README réécrit le 28/11 (équipe, résultats des 4 requêtes, lancement du dashboard, régénération complète)
- [x] **Chaque** fonction a ses commentaires nom / input / output (−2) : audit du 28/11, **195 fonctions sur 195** (`src/`, `dashboard/app.py` et notebooks 01 à 08)
- [ ] Preuve que le dashboard fonctionne : export HTML ou PDF (−2). L'export se génère (`python dashboard/app.py`) ; à régénérer et committer au J5 (06/12)
- [x] **Chaque** indicateur est décrit en markdown (−2 par indicateur) : le notebook final reprend les explications des notebooks 01 et 04 à 08 (partie 3), et leur lecture chiffrée (partie 5). À relire une fois par l'équipe
- [ ] Les 4 membres sont présents à la soutenance (−8)

### Livrables DVLC
- [ ] `Richard_kuete_notebook.ipynb` : **assemblé et exécuté le 28/11** (`scripts/assembler_notebook.py`, 94 s d'exécution avec le cache Q4, 181 fonctions toutes appelées par le `main`). À régénérer après le gel du 02/12. Noms complets des membres ajoutés à `config.yaml` le 28/11 (notebook et dashboard)
- [ ] `Richard_kuete_slides.pdf`
- [ ] `Richard_kuete_dashboard.html` (ou `.pdf`) : généré, non versionné avant le J5
