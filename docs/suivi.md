# Suivi du projet

> Mis à jour par le **coordinateur de la semaine** à la fin de chaque séance. Le détail des tâches vit dans **GitHub Issues / Projects** ; ce fichier en est la synthèse.

**Dernière mise à jour** : 26/11/2026 — étapes 2 à 7 terminées, environ 1,5 semaine d'avance sur le calendrier initial
**Phase en cours** : fin de P3 — Explorer (il reste la séance du 26/11 pour l'étape 8)

## Avancement par étape

| # | Étape | Statut | Jalon |
|---|---|---|---|
| 1 | Contexte et objectifs | 🟢 Terminé | J1 |
| 2 | Identification et récupération des données | 🟢 Terminé : dataset validé par l'enseignant (D-001), périmètre 2019-2025 (D-002), `data_loading.py` + 20 tests (PR #15, #16) | J1 ✅* |
| 3 | Exploration initiale | 🟢 Terminé : notebook 01, tâche 1 du sujet (PR #17 à #19) | J2 ✅ |
| 4 | Qualité des données | 🟢 Terminé : notebook 02 (PR #20) | J2 ✅ |
| 5 | Nettoyage et prétraitement | 🟢 Terminé, **règles à valider le 26/11** : `data_cleaning.py` (PR #21), notebook 03 (PR #22), `test_data_cleaning.py` (11 tests) | J2 ✅ |
| 6 | EDA approfondie | 🟢 Terminé : notebook 04 (14 graphiques, 14 constats chiffrés) — PR #24 | J3 |
| 7 | Visualisation et tendances | 🟡 En cours : `src/visualization.py` tient les 14 figures du notebook 04 (PR #24) ; **reste à brancher le dashboard dessus** | J3 |
| 8 | Problématiques métier | ⚪ À faire : fiches des 4 requêtes, **séance du 26/11** | J3 |
| 9 | Feature Engineering | 🟡 Variables **communes** faites : `src/feature_engineering.py` + 20 tests + dictionnaire (`dataset.md` §5.5). Reste les encodages propres à chaque requête, dans les modules `q*` | J4 |
| 10 | Préparation à la modélisation | 🟡 Fait pour Q2 : seuil de support justifié par balayage (D-027). Reste Q3 (découpage chronologique), Q4 (filtrage géographique) | J4 |
| 11 | Les 4 requêtes (+ ML éventuel) | 🟡 **Q1** (PR #27) et **Q2** (PR #28) faites. Reste **Q3** (Richard) et **Q4** (Clément) | J4 |
| 12 | Évaluation | ⚪ À faire | J4 |
| 13 | Interprétation | ⚪ À faire | J4 |
| 14 | Restitution et livrables | ⚪ À faire | J5 |

Légende : ⚪ À faire · 🟡 En cours · 🟢 Terminé · 🔴 Bloqué

**Tests** : 101 tests passent hors environnement (22 chargement, 17 nettoyage, 25 visualisation, 20 variables dérivées, 6 Q1, 11 Q2), plus 11 des 14 tests d'environnement ; il ne reste que **3** échecs d'environnement (`dash`, `statsmodels`), liés à D-005. Une **CI GitHub Actions** (`.github/workflows/tests.yml`) relance nettoyage, visualisation, variables dérivées, Q1 et Q2 à chaque PR, sous les versions figées.

## Prochaines actions

| Action | Responsable | Échéance |
|---|---|---|
| ~~Committer le notebook 04 (EDA) sur une branche, puis ouvrir une PR~~ | Richard (+ Oussama) | ✅ 25/11 (PR #24) |
| ~~`src/visualization.py` : reprendre les graphiques de l'EDA sous forme de fonctions réutilisables (étape 7)~~ | Clément (+ Adrian) | ✅ 25/11 (PR #24) |
| ~~Corriger `est_tue` (valeurs NA → `False`) dans `data_cleaning.py`~~ → consigné en **D-018** | Adrian (+ Richard) | ✅ 25/11 |
| **Relire PR #24** : `visualization.py` est piloté par Clément, qui doit valider le renommage `tracer_taux_mortel` → `tracer_taux` et les ajouts `compter_modalites` / `GABARIT` | Clément | 26/11 |
| ~~Relire la correction d'`en_nombre()` (espaces insécables) dans `data_cleaning.py`~~ → **correcte**, les espaces insécables et les virgules décimales sont bien traités. Trois non-renseignés déguisés chiffrés et versés dans **D-009** : `(1)` vaut 54 073 valeurs de `pr` et 54 819 de `pr1` (12,6 % des lignes), `#VALEURMULTI`/`#ERREUR` 129 de `nbv` | Adrian (+ Richard) | ✅ 25/11 |
| ~~**Écrire la fonction de chargement INSEE dans `src/data_loading.py`**~~ → faite et fusionnée avec Q1 (PR #27). Le **bonus +1** est donc acquis côté code ; reste à décider du sort des 7 départements sans population (ligne suivante) | Oussama (+ Adrian) | ✅ 26/11 |
| **Q1 : décider quoi faire des 7 départements sans population INSEE** (975, 976, 977, 978, 986, 987, 988 — soit 4 635 accidents, 1,21 %). Un taux « pour 100 000 habitants » y serait impossible à calculer ; les laisser en manquant plutôt que les écarter en silence | Oussama (+ Adrian) | 27/11 |
| **Relancer le notebook 03** dans l'environnement figé : `nb_tues` et `accident_mortel` sont passés en types numpy (D-018), les dtypes affichés dans ses sorties sont périmés | Richard | 26/11 |
| ~~Trouver une **source officielle INSEE** des populations par département et renseigner son URL dans `config.yaml` (bonus +1)~~ → URL vérifiée le 25/11 par Adrian : l'archive répond, `donnees_departements.csv` existe, `;`/UTF-8, colonnes `DEP` (déjà sur 2 caractères, donc joignable avec `dep`) et `PMUN`, 100 départements. Tout ce que décrit le commentaire est exact | Oussama (+ Adrian) | ✅ 25/11 |
| Passer `pytest tests/test_environment.py` dans un `.venv` installé depuis `requirements.txt`, et consigner le résultat dans D-005. **Inclut les deux nouveaux pins `numexpr` et `bottleneck`, non validés** | Richard, Clément, Oussama | 26/11 |
| ~~Ajouter l'en-tête `# Fonction / # Input / # Output` aux fonctions du notebook 02~~ | Clément | ✅ 25/11 |
| Décider comment les 14 figures du notebook 04 arrivent dans le livrable : elles sont au format `plotly_mimetype` et **ne s'affichent ni sur GitHub ni dans un export nbconvert simple** (export HTML avec plotly.js, ou PNG dans `reports/figures/` via `kaleido`) | Oussama (+ Clément) | 27/11 |
| **Analyser la mortalité des piétons séparément** (66 794 usagers), exclus du constat 14 par D-019 faute de dénominateur d'exposition | à attribuer le 26/11 | — |
| ~~`src/feature_engineering.py` : variables **communes** (tranche d'âge, tranche horaire, week-end, férié, famille de véhicule)~~ → D-020 à D-024 | Adrian (+ Oussama) | ✅ 25/11 (PR #25) |
| ~~**Q2 motifs fréquents**~~ → `src/q2_frequent_patterns.py` + notebook 06 + 11 tests (PR #28). **Écrit sous une question métier posée en hypothèse**, l'étape 8 n'étant pas rédigée : à confirmer ou reformuler en séance (D-025 à D-027) | Adrian (+ Oussama) | ✅ 26/11 |
| **Renseigner `min_support` et `min_confidence` dans `config.yaml`** : toujours à `null`. Q2 utilise ses propres paramètres (D-027, support 0,01, justifié par un balayage) ; il faut soit reporter ces valeurs dans la config, soit retirer les clés pour éviter deux sources de vérité | Adrian (+ Oussama) | 27/11 |
| **Ajouter la vitesse (`vma`) aux items de Q2 ?** C'est probablement le facteur sous-jacent de plusieurs règles, et son absence explique l'artefact « Chaussée=Normale » parmi les règles les plus mortelles (D-026). L'ajouter demande de la discrétiser, donc une décision | Adrian (+ Oussama) | à décider |
| **Fusionner le dashboard** : `dashboard/app.py` (476 lignes) et `deliverables/Khadraoui_dashboard.html` ne sont QUE sur `oussama_project_tasks`. C'est **T3 (2 pts)** plus la preuve de fonctionnement qui évite un −2. ⚠️ Sa branche est en retard sur `main` et la fusionner telle quelle **écraserait** D-018 à D-027 et le suivi : il faut qu'elle intègre `main` d'abord | Oussama | 27/11 |
| Corriger la feuille de route (étape 9) ou rejeter **D-024** : elle annonce les tables enrichies dans `data/final/`, qui est versionné — 48 Mo de Parquet régénérable dans le dépôt | Clément | 26/11 |
| Préparer l'ordre du jour de la **séance commune du 26/11** | Coordinateur S2 (Clément) | 25/11 |
| 🤝 **Séance du 26/11** : valider **D-009 à D-027** (+ compléments ci-dessous), trancher D-003 à D-008 **dont le chef d'équipe (D-006)** — le livrable est déjà nommé `Khadraoui_dashboard.html` alors que `deliverables/README.md` fait dépendre ce nom du chef d'équipe —, rédiger les **4 fiches de requête** | Tous | 26/11 |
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
| Règles de nettoyage D-009 à D-017 non validées : les requêtes ne doivent pas démarrer sur des données susceptibles de changer | 20/11 | Séance du 26/11 |
| Chef d'équipe et date limite inconnus (D-006) : nommage des livrables impossible, calendrier non recalé | 17/11 | Séance du 26/11 |
| *J1 validée sauf D-005 : l'environnement figé n'est pas encore confirmé chez Richard, Clément et Oussama* | 18/11 | Voir prochaines actions |

## Décisions en attente
D-003, D-004, D-005, D-006, D-007, D-008, et D-009 à D-027 → voir [`decisions.md`](decisions.md). **Toutes à trancher le 26/11.**
✅ Tranchées : D-001 (dataset validé par l'enseignant), D-002 (2019-2025), le 18/11/2026.

---

## Conformité au sujet (checklist de rendu)

### Barème
- [x] **T1 (2 pts)** *(notebook 01)* : nombre de colonnes et types, lignes × colonnes, valeurs manquantes par colonne, plage de chaque variable, description en langage courant
- [ ] **T2a (1 pt)** : requête d'agrégation, avec visualisation et explication
- [ ] **T2b (2 pts)** : motifs fréquents, avec visualisation et explication
- [ ] **T2c (2 pts)** : requête temporelle (prévision), avec visualisation et explication
- [ ] **T2d (2 pts)** : requête spatiale (clustering), avec visualisation et explication
- [ ] **T3 (2 pts)** : dashboard avec les 4 requêtes, les **noms des membres** et le **nom du dataset**
- [ ] **T4 (1 pt)** : dépôt GitHub **public** (code, données, résultats)
- [ ] **T5 (8 pts)** : slides de 5 min et démo (chacun des 4 doit être prêt)
- [ ] **Bonus (+1)** : dataset externe (INSEE)

### Pénalités à éviter
- [ ] Code organisé en fonctions, dans GitHub, avec un README informatif (−2)
- [ ] **Chaque** fonction a ses commentaires nom / input / output (−2)
- [ ] Preuve que le dashboard fonctionne : export HTML ou PDF (−2)
- [ ] **Chaque** indicateur est décrit en markdown (−2 par indicateur)
- [ ] Les 4 membres sont présents à la soutenance (−8)

### Livrables DVLC
- [ ] `NOM_notebook.ipynb`
- [ ] `NOM_slides.pdf`
- [ ] `NOM_dashboard.html` (ou `.pdf`)
