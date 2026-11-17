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

## 5. Règle d'or

> Un fichier = **un seul pilote à la fois**. Pour modifier un fichier dont on n'est pas pilote, on **prévient le pilote** et on passe par une PR qu'il relit. En cas d'absence d'un pilote, son copilote prend le relais : c'est pour cela qu'il doit tout comprendre.
