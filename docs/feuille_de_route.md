# Feuille de route

> Les 14 étapes sont regroupées en **5 phases**. Une étape n'est déclarée terminée **que lorsque son critère de fin est atteint ET validé collectivement** en séance. 🎯 = élément noté dans le barème du sujet.

| Phase | Étapes | Jalon de sortie |
|---|---|---|
| **P1 — Cadrage** | 1, 2 | **J1** : dataset validé par l'enseignant, dépôt GitHub opérationnel |
| **P2 — Comprendre les données** | 3, 4, 5 | **J2** : jeu de données propre et documenté (`data/processed/`) |
| **P3 — Explorer** | 6, 7, 8 | **J3** : problématiques et 4 requêtes définies et validées |
| **P4 — Construire les indicateurs** | 9, 10, 11, 12, 13 | **J4** : 4 requêtes implémentées, expliquées et visualisées |
| **P5 — Restituer** | 14 | **J5** : livrables déposés sur DVLC, démo répétée par **chacun** des 4 membres |

---

## Étape 1 — Compréhension du contexte et des objectifs

- **Objectif** : savoir exactement ce qui est attendu et comment c'est noté.
- **Actions** : lire le sujet à 4 ; lister les exigences notées et les pénalités ; définir ce qu'est un « bon » résultat pour nous.
- **Connaissances** : processus KDD (Fayyad et al., 1996) ; notion de dataset multidimensionnel (temporel / spatial / analytique).
- **Outils** : `Final_project.pdf`, `docs/`.
- **Résultat attendu** : une compréhension partagée du sujet.
- **Livrables** : checklist des exigences (section « Conformité au sujet » de `docs/suivi.md`).
- **Critère de fin** : chacun des 4 sait réexpliquer, sans notes, les 6 tâches et les 5 pénalités.

## Étape 2 — Identification et récupération des données

- **Objectif** : disposer des données officielles et d'un périmètre validé.
- **Actions** : lire `docs/dataset.md` ; choisir le périmètre d'années et de territoire (D-002, D-003) ; **faire valider le dataset par l'enseignant** 🎯 ; créer le dépôt GitHub public ; écrire la fonction de téléchargement.
- **Connaissances** : open data, licences, API data.gouv.fr, formats CSV et encodages.
- **Outils** : data.gouv.fr, Git/GitHub, `config.yaml`.
- **Résultat attendu** : les CSV du périmètre présents dans `data/raw/` chez **les 4 membres**.
- **Livrables** : `src/data_loading.py` (téléchargement), dépôt public, validation de l'enseignant consignée dans `decisions.md`.
- **Critère de fin** : un clone neuf du dépôt et une seule commande permettent de récupérer toutes les données.

## Étape 3 — Exploration initiale 🎯 (tâche 1 — 2 pts)

- **Objectif** : découvrir chaque table **avant** d'y toucher.
- **Actions** : charger les 4 tables ; pour chacune, montrer le nombre de lignes et de colonnes, les types, les valeurs manquantes par colonne et la **plage de valeurs** de chaque variable (tous ces éléments sont exigés) ; rédiger une description du dataset en langage courant.
- **Connaissances** : `shape`, `dtypes`, `info()`, `describe()`, `isna()`, `value_counts()`, `nunique()`.
- **Outils** : pandas, `notebooks/01_comprehension_donnees.ipynb`.
- **Résultat attendu** : une fiche d'identité de chaque table.
- **Livrables** : notebook 01 complété ; cellule markdown « Description du dataset ».
- **Critère de fin** : tous les éléments exigés par la tâche 1 du sujet apparaissent, pour les 4 tables.

## Étape 4 — Analyse de la qualité des données

- **Objectif** : mesurer la fiabilité de chaque variable avant de l'utiliser.
- **Actions** : quantifier les codes « non renseigné » (cf. Q1 à Q10 de `dataset.md`) ; tester l'unicité des clés et l'intégrité des jointures (véhicules sans usagers, usagers orphelins) ; repérer les valeurs aberrantes (coordonnées hors de France, âges, `vma`) ; comparer nos totaux annuels aux chiffres officiels de l'ONISR.
- **Connaissances** : dimensions de la qualité (complétude, validité, cohérence, unicité) ; clés primaires et étrangères.
- **Outils** : pandas, `notebooks/02_qualite_donnees.ipynb`.
- **Résultat attendu** : la liste des problèmes, chacun avec son **traitement décidé**.
- **Livrables** : rapport qualité (section du notebook 02 + figures), décisions consignées.
- **Critère de fin** : chaque variable est classée « utilisable / à traiter / à écarter », avec une justification.

## Étape 5 — Nettoyage et prétraitement

- **Objectif** : produire une base propre, typée et jointe, réutilisable par tous.
- **Actions** : harmoniser les noms de colonnes et les formats ; convertir les codes manquants ; typer (dates, catégories, numériques) ; construire la date et l'heure de l'accident ; filtrer selon le périmètre ; **justifier chaque suppression** de colonne ou de ligne 🎯 (pénalité sinon).
- **Connaissances** : nettoyage avec pandas, `merge` (types de jointure), dtypes `category`, Parquet.
- **Outils** : `src/data_cleaning.py`, `notebooks/03_…`, `tests/test_data_cleaning.py`.
- **Résultat attendu** : `data/processed/` avec une table « accidents » (1 ligne par accident) et une table « usagers » enrichie.
- **Livrables** : fonctions de nettoyage testées et documentées ; fichiers Parquet.
- **Critère de fin** : les tests passent ; aucun nombre de lignes ne change sans explication ; les 4 membres régénèrent les mêmes fichiers.

## Étape 6 — Analyse exploratoire approfondie (EDA)

- **Objectif** : comprendre les phénomènes avant de les modéliser.
- **Actions** : analyses univariées (distributions) et bivariées (gravité selon la lumière, la météo, la route, le véhicule, l'âge…) ; profils temporels (année, mois, jour de semaine, heure) ; profils spatiaux (départements, agglomération ou non).
- **Connaissances** : statistiques descriptives, tableaux croisés, taux et proportions (et non pas seulement des comptages), corrélation n'est pas causalité.
- **Outils** : pandas, Seaborn, Plotly, `notebooks/04_eda.ipynb`.
- **Résultat attendu** : 10 à 15 constats chiffrés, chacun avec son graphique.
- **Livrables** : notebook 04, figures dans `reports/figures/`.
- **Critère de fin** : chaque constat est formulé en une phrase compréhensible par un non-spécialiste.

## Étape 7 — Visualisation et identification des tendances

- **Objectif** : choisir les visualisations qui racontent le mieux les constats.
- **Actions** : sélectionner les meilleurs graphiques de l'EDA ; les uniformiser (titres, unités, couleurs, sources) ; produire les premières cartes.
- **Connaissances** : bonnes pratiques de datavisualisation (type de graphique adapté, échelles, lisibilité).
- **Outils** : `src/visualization.py`, Plotly.
- **Résultat attendu** : une bibliothèque de fonctions de graphiques, réutilisée ensuite dans le dashboard.
- **Livrables** : fonctions de visualisation documentées.
- **Critère de fin** : les graphiques clés sont générés par des fonctions, pas par du code copié-collé.

## Étape 8 — Formulation des problématiques métier

- **Objectif** : transformer les constats en **questions** auxquelles nos 4 requêtes répondront.
- **Actions** : formuler 4 questions métier (par exemple « Quelles combinaisons de conditions sont associées aux accidents mortels ? ») ; associer à chacune la requête du sujet, la méthode, l'indicateur et son unité de compte.
- **Connaissances** : passage d'un besoin métier à un indicateur ; définition d'un KPI.
- **Outils** : séance collective, `decisions.md`.
- **Résultat attendu** : les spécifications des 4 requêtes.
- **Livrables** : une fiche par requête (question, méthode, indicateur, interprétation attendue).
- **Critère de fin** : les 4 fiches sont validées par **les 4 membres** (jalon J3).

## Étape 9 — Feature Engineering

- **Objectif** : créer les variables dont les requêtes ont besoin.
- **Actions** : âge, tranche d'âge, tranche horaire, jour de semaine, week-end ou jour férié, indicateur « accident mortel », regroupement des catégories de véhicules, encodage en « transactions » pour Apriori, série mensuelle pour la prévision, coordonnées en radians pour DBSCAN.
- **Connaissances** : discrétisation, encodage one-hot, agrégation temporelle (`resample`).
- **Outils** : `src/feature_engineering.py`.
- **Résultat attendu** : tables prêtes pour chaque requête dans `data/final/`.
- **Livrables** : fonctions documentées ; dictionnaire des variables créées.
- **Critère de fin** : chaque variable créée a une définition écrite et un test de cohérence (par exemple, aucun âge négatif).

## Étape 10 — Préparation des données pour la modélisation

- **Objectif** : préparer correctement les données pour les méthodes de fouille, de prévision et de clustering.
- **Actions** :
  - motifs fréquents : choisir les items et le seuil de support ;
  - prévision : découpage **chronologique** apprentissage/test (pas de mélange aléatoire !) et traitement de 2020 ;
  - clustering : filtrage géographique et échelle ;
  - ML éventuel : découpage stratifié et gestion du déséquilibre (les accidents mortels sont rares).
- **Connaissances** : fuite de données (*data leakage*), validation temporelle, déséquilibre des classes.
- **Outils** : pandas, scikit-learn.
- **Résultat attendu** : des jeux d'apprentissage et de test sans fuite.
- **Livrables** : fonctions de préparation.
- **Critère de fin** : la stratégie de découpage est écrite et justifiée dans le notebook.

## Étape 11 — Entraînement des modèles (les 4 requêtes 🎯 tâche 2 — 7 pts)

- **Objectif** : implémenter les 4 requêtes du sujet, et éventuellement un modèle ML.
- **Actions** :
  - **Q1 agrégation** (1 pt) : `groupby` sur une question métier ;
  - **Q2 motifs fréquents** (2 pts) : Apriori ou FP-Growth, puis règles d'association ;
  - **Q3 temporelle** (2 pts) : décomposition de la série, puis SARIMA, puis prévision à 12 mois ;
  - **Q4 spatiale** (2 pts) : DBSCAN haversine, puis carte des clusters ;
  - *ML optionnel* : prédire la gravité d'un accident.
- **Connaissances** : support, confiance et lift ; stationnarité, ACF/PACF, SARIMA ; DBSCAN (`eps`, `min_samples`) ; arbres de décision et forêts aléatoires.
- **Outils** : mlxtend, statsmodels, scikit-learn ; notebooks 05 à 09.
- **Résultat attendu** : 4 résultats chiffrés et visualisés.
- **Livrables** : `src/q1_aggregation.py`, `src/q2_frequent_patterns.py`, `src/q3_forecasting.py`, `src/q4_spatial_clustering.py`, notebooks 05 à 08.
- **Critère de fin** : chaque requête a son graphique **et une cellule markdown expliquant le calcul et l'interprétation de chaque indicateur** 🎯 (−2 pts par indicateur non décrit).

## Étape 12 — Évaluation et comparaison

- **Objectif** : savoir si nos résultats sont fiables.
- **Actions** :
  - Q2 : filtrer les règles par lift > 1 et vérifier qu'elles ne sont pas triviales ;
  - Q3 : MAE / RMSE / MAPE sur la période de test, à comparer à un modèle naïf saisonnier (« même mois l'an dernier ») ;
  - Q4 : score de silhouette, part de points classés en bruit, sensibilité à `eps` ;
  - ML : F1, rappel sur la classe « mortel », matrice de confusion, comparaison avec une baseline.
- **Connaissances** : métriques adaptées à chaque tâche ; importance d'une **baseline**.
- **Outils** : `src/evaluation.py`.
- **Résultat attendu** : un tableau comparatif par requête.
- **Livrables** : section « Évaluation » dans chaque notebook.
- **Critère de fin** : chaque méthode bat sa baseline, ou bien l'écart est expliqué honnêtement.

## Étape 13 — Interprétation des résultats

- **Objectif** : traduire les résultats en enseignements utiles pour la sécurité routière.
- **Actions** : rédiger 3 à 5 messages clés ; croiser avec le dataset externe (taux pour 100 000 habitants, bonus +1 🎯) ; énoncer les limites (cf. `dataset.md` §7).
- **Connaissances** : esprit critique ; distinction entre corrélation et causalité ; biais.
- **Outils** : séance collective.
- **Résultat attendu** : un récit cohérent, du problème jusqu'à la recommandation.
- **Livrables** : conclusions dans le notebook ; première version du plan des slides.
- **Critère de fin** : chaque membre peut présenter chaque résultat **et sa limite**.

## Étape 14 — Restitution et finalisation 🎯 (tâches 3, 4, 5 — 11 pts)

- **Objectif** : rendre des livrables irréprochables et réussir la soutenance.
- **Actions** :
  - assembler le **notebook final** (fonctions et en-têtes, puis `main` qui lance tout, dashboard compris) ;
  - construire le **dashboard Dash** avec les 4 requêtes, les **noms des membres** et le **nom du dataset** ;
  - exporter le dashboard en HTML ou PDF (preuve de fonctionnement, sinon −2 pts) ;
  - finaliser le README ;
  - préparer **5 minutes de slides** ;
  - **répéter la démo avec chacun des 4 membres** (la personne qui présente est tirée au sort).
- **Connaissances** : Dash (layout, callbacks), techniques de présentation orale.
- **Outils** : Dash, `deliverables/`.
- **Résultat attendu** : `Richard_kuete_notebook.ipynb`, `Richard_kuete_slides.pdf`, `Richard_kuete_dashboard.html`, dépôt public à jour.
- **Livrables** : les 3 fichiers déposés sur DVLC **avant le mardi 08/12/2026** (D-006). Dépôt visé le lundi 07/12, par le chef d'équipe.
- **Critère de fin** : sur une machine « neuve », clone puis installation puis *Run All* fonctionne ; les 4 membres ont chacun fait une démo blanche chronométrée.
