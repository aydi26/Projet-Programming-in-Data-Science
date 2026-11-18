# Répartition des fichiers

> **Qui touche quel fichier, et quand.** Chaque fichier a un **pilote** et un **copilote** :
> - 🧑‍✈️ **Pilote** : c'est lui qui écrit dans le fichier pendant la période indiquée. **Personne d'autre ne le modifie en même temps**, ce qui évite les conflits Git.
> - 🤝 **Copilote** : il travaille en binôme avec le pilote (*pair programming*), **relit obligatoirement la PR** et doit être capable d'expliquer le fichier aussi bien que le pilote.
>
> Les binômes respectent la rotation de [`organisation_equipe.md`](organisation_equipe.md) : chacun travaille avec chacun, et chacun pilote au moins un fichier de **chaque couche** (données, nettoyage, exploration, requête, restitution).

---

## 1. Tableau maître

| Fichier | 🧑‍✈️ Pilote | 🤝 Copilote | Semaine | Étape |
|---|---|---|---|---|
| **Mise en place** | | | | |
| Paramètres du dépôt GitHub (protection de `main`, labels, tableau Projects) | Clément | Richard | S1 | 2 |
| `.gitignore`, `.gitattributes`, `CONTRIBUTING.md` | Clément | Richard | S1 | 2 |
| `requirements.txt` + section *Installation* du `README.md` | Adrian | Oussama | S1 | 2 |
| `config/config.yaml` | Oussama | Adrian | S1 | 2 |
| Présentation du dataset à l'enseignant (`docs/dataset.md`) | Richard | Clément | S1 | 2 |
| **Données** | | | | |
| `src/data_loading.py` | Richard | Clément | S1-S2 | 2-3 |
| `tests/test_data_loading.py` | Clément | Richard | S2 | 3 |
| `notebooks/01_comprehension_donnees.ipynb` 🎯 tâche 1 | Adrian | Oussama | S2 | 3 |
| **Qualité et nettoyage** | | | | |
| `notebooks/02_qualite_donnees.ipynb` | Clément | Oussama | S2 | 4 |
| `src/data_cleaning.py` | Adrian | Richard | S2 | 5 |
| `notebooks/03_nettoyage_pretraitement.ipynb` | Richard | Adrian | S2 | 5 |
| `tests/test_data_cleaning.py` | Oussama | Clément | S2 | 5 |
| **Exploration** | | | | |
| `notebooks/04_eda.ipynb` | Oussama | Richard | S3 | 6 |
| `src/visualization.py` | Clément | Adrian | S3 | 7 |
| Fiches des 4 requêtes (section dans `docs/decisions.md`) | **Les 4** (rédaction par le scribe) | — | S3 | 8 |
| **Les 4 requêtes** | | | | |
| `src/feature_engineering.py` (variables communes : âge, tranche horaire, jour…) | Adrian | Oussama | S4 | 9 |
| `src/q1_aggregation.py` + `notebooks/05_requete_agregation.ipynb` | Oussama | Adrian | S4 | 9-12 |
| Dataset externe INSEE (fonction ajoutée dans `src/data_loading.py`) 🎁 bonus | Oussama | Adrian | S4 | 9 |
| `src/q2_frequent_patterns.py` + `notebooks/06_requete_motifs_frequents.ipynb` | Adrian | Oussama | S4 | 9-12 |
| `src/q3_forecasting.py` + `notebooks/07_requete_temporelle_prevision.ipynb` | Richard | Clément | S4 | 9-12 |
| `src/q4_spatial_clustering.py` + `notebooks/08_requete_spatiale_clustering.ipynb` | Clément | Richard | S4 | 9-12 |
| `src/evaluation.py` | Richard | Adrian | S4 | 12 |
| `src/modeling.py` + `notebooks/09_machine_learning.ipynb` *(optionnel)* | Adrian | Richard | S4-S5 | 11-12 |
| **Restitution** | | | | |
| `dashboard/app.py` 🎯 tâche 3 | Oussama | Clément | S5 | 14 |
| Export `deliverables/NOM_dashboard.html` (preuve de fonctionnement) | Oussama | Clément | S5 | 14 |
| `deliverables/NOM_notebook.ipynb` (assemblage final) | Richard | Adrian | S5 | 14 |
| `deliverables/NOM_slides.pdf` | Adrian | Clément | S5 | 14 |
| `README.md` (version finale) | Clément | Oussama | S5 | 14 |

## 2. Récapitulatif par personne

| | Richard | Clément | Adrian | Oussama |
|---|---|---|---|---|
| **Mise en place** | Présentation du dataset | Dépôt GitHub, règles Git | Environnement Python | Configuration |
| **Données** | `data_loading.py` | `test_data_loading.py` | Notebook 01 (tâche 1) | — |
| **Qualité / nettoyage** | Notebook 03 | Notebook 02 | `data_cleaning.py` | `test_data_cleaning.py` |
| **Exploration** | — | `visualization.py` | — | Notebook 04 (EDA) |
| **Requête pilotée** | **Q3 Prévision** | **Q4 Clustering spatial** | **Q2 Motifs fréquents** | **Q1 Agrégation** + INSEE |
| **Autres** | `evaluation.py` | — | `feature_engineering.py`, ML optionnel | — |
| **Restitution** | Notebook final | README final | Slides | Dashboard |
| **Copilote de** | dépôt GitHub, `test_data_loading`, `data_cleaning`, notebook 04, **Q4**, ML | présentation du dataset, `data_loading`, `test_data_cleaning`, **Q3**, dashboard, slides | config, notebook 03, `visualization`, **Q1**, `evaluation`, notebook final | `requirements`, notebooks 01 et 02, `feature_engineering`, **Q2**, README final |

## 3. Maîtrise croisée des requêtes (préparation de la démo)

Le présentateur de la démo est **tiré au sort**. Chaque membre doit donc maîtriser **une requête qu'il n'a ni pilotée ni copilotée**. C'est lui qui la présente aux 3 autres à la validation de l'étape 11 :

| Requête | Pilote | Copilote | 🎤 Présentateur croisé |
|---|---|---|---|
| Q1 Agrégation | Oussama | Adrian | **Richard** |
| Q2 Motifs fréquents | Adrian | Oussama | **Clément** |
| Q3 Prévision | Richard | Clément | **Adrian** |
| Q4 Clustering spatial | Clément | Richard | **Oussama** |

Ainsi, chaque requête est comprise par **3 personnes sur 4**. La 4ᵉ la découvre en revue collective.

## 4. Fichiers partagés : règles

Certains fichiers sont utilisés par tout le monde. Leur pilote en est le **gardien** : il valide les ajouts, mais n'est pas le seul à écrire dedans.

| Fichier | Gardien | Règle |
|---|---|---|
| `config/config.yaml` | Oussama | Tout ajout de paramètre passe par une PR, avec le gardien en relecteur. |
| `requirements.txt` | Adrian | Annoncer toute nouvelle bibliothèque sur le canal d'équipe **avant** de l'ajouter. |
| `src/visualization.py` | Clément | À partir de S4, chaque pilote de requête **ajoute** ses fonctions de graphique en fin de fichier, sans modifier celles des autres. |
| `src/feature_engineering.py` | Adrian | Les variables **communes** vont ici ; les variables propres à une requête vont dans le module `q*_*.py` de cette requête. |
| `src/data_loading.py` | Richard | En S4, Oussama y ajoute la fonction INSEE ; Richard n'y travaille pas pendant ce temps. |
| `docs/suivi.md` | Coordinateur de la semaine | Mis à jour en fin de séance. |
| `docs/decisions.md`, `docs/comptes_rendus/` | Scribe de la semaine | Toute décision structurante y est consignée. |
| `docs/dataset.md` | Tout le monde | Toute découverte sur les données y est ajoutée par PR. |

## 5. Chronologie

> Les dates suivent le calendrier indicatif de [`organisation_equipe.md`](organisation_equipe.md). Elles seront recalées dès que la date de la dernière séance sera connue (D-006). **Le principe compte plus que les dates : on ne commence pas une tâche avant que celle dont elle dépend soit fusionnée dans `main`.**

### 5.1 Chaîne des dépendances

```
 config.yaml ─┐
 requirements ┼──► data_loading.py ──► 01 compréhension ──┐
 dépôt GitHub ┘          │                                ├──► data_cleaning.py ──► 03 nettoyage ──► data/processed/
                         └──────────► 02 qualité ─────────┘          ▲                                     │
                                                       test_data_cleaning.py                               │
   ┌───────────────────────────────────────────────────────────────────────────────────────────────────────┘
   ▼
 04 EDA ──► fiches des 4 requêtes ──► feature_engineering.py ──► Q2 motifs fréquents ──┐
   │                │                                                                 │
 visualization.py   ├──────────────► Q1 agrégation (+ INSEE) ─────────────────────────┤
                    ├──────────────► Q3 prévision (série mensuelle seulement) ────────┼──► 🔒 GEL DU CODE
                    └──────────────► Q4 clustering (lat/long seulement) ──────────────┘         │
                                                                                                ▼
                                       dashboard/app.py ◄── visualization.py         notebook final
                                              │                                             │
                                              └────────► export HTML ──► slides ◄───────────┘ ──► 📦 DÉPÔT DVLC
```

**Chemin critique** (ce qui retarde tout le projet en cas de retard) : `data_loading` → `data_cleaning` → `03 nettoyage` → `fiches requêtes` → `Q2` → gel du code → notebook final.

**Ce qui peut avancer en parallèle** : Q3 et Q4 n'ont besoin que de la table nettoyée, pas de `feature_engineering`. Ils démarrent donc dès le premier jour de S4.

### 5.2 Semaine par semaine

#### S1 — 17/11 → 23/11 · Cadrage

| Quand | Qui | Quoi | Attend | Débloque |
|---|---|---|---|---|
| 17-19/11 | Clément (+ Richard) | Dépôt : protection de `main`, labels, tableau Projects, une issue par tâche de ce document | — | tout le monde (branches et PR) |
| 17-19/11 | Adrian (+ Oussama) | Versions de Python des 4 → D-005 → `requirements.txt` figé → installation **testée chez les 4** | — | tout le code |
| ✅ 18/11 | Oussama (+ Adrian) | `config.yaml` : les 28 URLs 2019-2025 sont **renseignées** (D-002 validée). Reste à relire en PR | — | `data_loading.py` |
| Prochain TP | Richard (+ Clément) | Présentation du dataset à l'enseignant → réponse notée dans D-001 | — | 🚦 **porte J1** |
| 20-23/11 | Richard (+ Clément) | `data_loading.py` : téléchargement et lecture des 4 tables | config, requirements | S2 |

🚦 **Porte J1** : dataset validé par l'enseignant, environnement installé chez les 4, chacun a fait une PR de test (par exemple sa ligne dans le README).

#### S2 — 24/11 → 30/11 · Comprendre et nettoyer

| Quand | Qui | Quoi | Attend | Débloque |
|---|---|---|---|---|
| 24-25/11 | Adrian (+ Oussama) | Notebook 01 : tâche 1 du sujet (dimensions, types, valeurs manquantes, plages, description) | `data_loading` fusionné | 02, `data_cleaning` |
| 24-25/11 | Clément (+ Richard) | `test_data_loading.py` | `data_loading` fusionné | — |
| 25-26/11 | Clément (+ Oussama) | Notebook 02 : qualité, puis **liste des traitements décidés** | 01 | `data_cleaning`, tests |
| 🤝 26/11 | **Les 4** | **Séance commune** : valider les traitements de nettoyage (règle LIEUX 1-N, codes manquants, `vma`…) → `decisions.md` | 02 | nettoyage |
| 27-29/11 | Adrian (+ Richard) | `data_cleaning.py` | décisions du 26/11 | 03 |
| 27-29/11 | Oussama (+ Clément) | `test_data_cleaning.py`, écrits **en même temps** à partir des mêmes décisions | décisions du 26/11 | — |
| 29-30/11 | Richard (+ Adrian) | Notebook 03 : exécute le nettoyage, justifie chaque suppression, produit `data/processed/` | `data_cleaning` | S3 |

🚦 **Porte J2** : les 4 membres régénèrent `data/processed/` chez eux et obtiennent **les mêmes nombres de lignes**.

#### S3 — 01/12 → 07/12 · Explorer et formuler

| Quand | Qui | Quoi | Attend | Débloque |
|---|---|---|---|---|
| 🤝 01/12 | **Les 4** | Liste des questions d'EDA et des graphiques attendus (30 min) | J2 | 04, `visualization` |
| 01-04/12 | Oussama (+ Richard) | Notebook 04 : EDA temporelle, spatiale et analytique | liste du 01/12 | fiches |
| 01-04/12 | Clément (+ Adrian) | `visualization.py` : fonctions de graphiques **réutilisables**, en parallèle de l'EDA | liste du 01/12 | 04, dashboard |
| 🤝 05/12 | **Les 4** | **Séance commune** : constats de l'EDA, puis rédaction des **4 fiches de requête** (question, méthode, indicateur, unité de compte) | 04 | S4 |

🚦 **Porte J3** : les 4 fiches sont validées à 4 et consignées dans `decisions.md`.

#### S4 — 08/12 → 14/12 · Construire les 4 requêtes

| Quand | Qui | Quoi | Attend | Débloque |
|---|---|---|---|---|
| 08-09/12 | Adrian (+ Oussama) | `feature_engineering.py` : variables **communes** (âge, tranche horaire, jour, accident mortel…) | J3 | Q2, Q1 |
| 08-09/12 | Oussama (+ Adrian) | Données INSEE : fonction dans `data_loading.py` | J3 | Q1 |
| 08-12/12 | Richard (+ Clément) | **Q3** : série mensuelle, décomposition, SARIMA, prévision | J3 | `evaluation` |
| 08-12/12 | Clément (+ Richard) | **Q4** : filtrage géographique, DBSCAN haversine, carte | J3 | — |
| 10-12/12 | Oussama (+ Adrian) | **Q1** : agrégation + taux pour 100 000 habitants | `feature_engineering`, INSEE | — |
| 10-12/12 | Adrian (+ Oussama) | **Q2** : transactions, Apriori / FP-Growth, règles | `feature_engineering` | — |
| 11-13/12 | Richard (+ Adrian) | `evaluation.py` : métriques et baselines des 4 requêtes | premières versions de Q1 à Q4 | — |
| 🤝 13/12 | **Les 4** | **Présentations croisées** (cf. §3) et interprétation (étape 13) | Q1 à Q4 | — |
| 14/12 | Gardien Git | 🔒 **GEL DU CODE** : plus aucune nouvelle analyse, seulement des corrections | tout fusionné | S5 |

🚦 **Porte J4** : chaque requête a son graphique, sa cellule markdown pour chaque indicateur et sa baseline.

#### S5 — 15/12 → dernière séance · Restituer

| Quand | Qui | Quoi | Attend | Débloque |
|---|---|---|---|---|
| 15-16/12 | Oussama (+ Clément) | `dashboard/app.py` : 4 requêtes, noms des membres, nom du dataset | gel du code | export |
| 15-16/12 | Richard (+ Adrian) | Notebook final : assemblage des fonctions de `src/`, en-têtes, markdown, `main` qui lance le dashboard | gel du code | dépôt |
| 15-17/12 | Adrian (+ Clément) | Slides (5 min) : chacun fournit 1 slide sur la requête qu'il a **présentée en croisé** | figures de S4 | répétitions |
| 16/12 | Clément (+ Oussama) | README final | gel du code | — |
| 17/12 | Oussama | Export du dashboard en HTML (preuve de fonctionnement) | dashboard | dépôt |
| 🤝 17-18/12 | **Les 4** | Test « machine neuve » (clone, installation, *Run All*) + **4 répétitions chronométrées**, une par membre | tout | 📦 |
| J-2 | Chef d'équipe | 📦 Dépôt sur DVLC des 3 livrables | répétitions | 🚦 **J5** |

### 5.3 Si quelqu'un prend du retard
1. Le pilote le signale **dès qu'il le sait**, au point asynchrone : on ne découvre pas un retard en séance.
2. Le copilote reprend la tâche ou la partage. Il connaît le fichier, c'est son rôle.
3. Si la tâche est sur le chemin critique (§5.1), le coordinateur réorganise la semaine. On réduit alors le périmètre (par exemple, le ML optionnel saute) plutôt que de repousser le gel du code.

---

## 6. Règle d'or

> Un fichier = **un seul pilote à la fois**. Pour modifier un fichier dont on n'est pas pilote, on **prévient le pilote** et on passe par une PR qu'il relit. En cas d'absence d'un pilote, son copilote prend le relais : c'est pour cela qu'il doit tout comprendre.
