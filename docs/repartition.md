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
| ~~`src/modeling.py` + `notebooks/09_machine_learning.ipynb` *(optionnel)*~~ abandonné, fichiers vides retirés le 28/11 | Adrian | Richard | S4-S5 | 11-12 |
| **Restitution** | | | | |
| `dashboard/app.py` 🎯 tâche 3 | Oussama | Clément | S5 | 14 |
| Export `deliverables/Richard_kuete_dashboard.html` (preuve de fonctionnement) | Oussama | Clément | S5 | 14 |
| `deliverables/Richard_kuete_notebook.ipynb` (assemblage final) | Richard | Adrian | S5 | 14 |
| `deliverables/Richard_kuete_slides.pdf` | Adrian | Clément | S5 | 14 |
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

> 🔄 **Recalé le 26/11/2026 sur la date limite du mardi 08/12/2026** (D-006) : gel du code le 02/12, porte J5 le 06/12, dépôt DVLC le 07/12 (cf. [`organisation_equipe.md`](organisation_equipe.md) §4). **Le principe compte plus que les dates : on ne commence pas une tâche avant que celle dont elle dépend soit fusionnée dans `main`.**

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

**Ce qui peut avancer en parallèle** : Q3 et Q4 n'ont besoin que de la table nettoyée, pas de `feature_engineering`. Ils démarrent donc dès la validation des règles de nettoyage, le 26/11.

### 5.2 Semaine par semaine

#### S1 — 17/11 → 23/11 · Cadrage, données, nettoyage, EDA ✅

| Quand | Qui | Quoi | État |
|---|---|---|---|
| 17-18/11 | Clément (+ Richard) | Dépôt GitHub, règles Git | ✅ (protection de `main` à vérifier) |
| 17-18/11 | Adrian (+ Oussama) | `requirements.txt` figé + tests d'environnement | ✅ (D-005 : 3 membres à confirmer) |
| 18/11 | Oussama (+ Adrian) | `config.yaml` : 28 URLs 2019-2025 | ✅ |
| 18/11 | Richard (+ Clément) | Présentation du dataset à l'enseignant (D-001) | ✅ validé |
| 18/11 | Richard (+ Clément) | `data_loading.py` | ✅ PR #15 |
| 20/11 | Clément (+ Richard) | `test_data_loading.py` | ✅ PR #16 |
| 18-20/11 | Adrian (+ Oussama) | Notebook 01 — tâche 1 du sujet | ✅ PR #17-#19 |
| 20/11 | Clément (+ Oussama) | Notebook 02 — qualité | ✅ PR #20 |
| 20/11 | Adrian (+ Richard) | `data_cleaning.py` | ✅ PR #21 (règles à valider) |
| 20/11 | Richard (+ Adrian) | Notebook 03 — nettoyage, `data/processed/` | ✅ PR #22 |
| 21/11 | Oussama (+ Clément) | `test_data_cleaning.py` (11 tests) | ✅ |
| 21/11 | Oussama (+ Richard) | Notebook 04 — EDA | ✅ PR #24 |

🚦 **Portes J1 et J2 franchies**, sauf la confirmation de l'environnement (D-005), qui ne manque plus que chez Clément (Richard et Oussama : ✅ le 26/11).

#### S2 — 24/11 → 30/11 · Formuler, puis lancer les requêtes

**Fait** (état au 26/11) :

| Quand | Qui | Quoi | État |
|---|---|---|---|
| 24-25/11 | ~~Clément (+ Adrian)~~ **fait par Richard** | `visualization.py` : graphiques de l'EDA en fonctions réutilisables (étape 7) | ✅ PR #24 |
| 25/11 | Adrian | Audit de la branche de Richard → issue #23, corrections (D-018, D-019, CI, effectifs minimaux) | ✅ PR #24 |
| 24-25/11 | Adrian (+ Richard) | Relire la correction d'`en_nombre()`, corriger `est_tue` | ✅ D-009, D-018 |
| 24-25/11 | Oussama (+ Adrian) | Source officielle INSEE → URL dans `config.yaml` | ✅ |
| 25/11 | Adrian (+ Oussama) | `feature_engineering.py` : variables communes | ✅ PR #25 |
| 🤝 **26/11** | **Les 4** | **Séance 02** : D-003, D-004 et D-006 à D-030 validées ; **chef d'équipe Richard, rendu le 08/12** | ✅ 🚦 **J3** |
| 26/11 | Oussama (+ Adrian) | **Q1** : `q1_aggregation.py` + notebook 05 + INSEE (bonus) ; fiche Q1 | ✅ PR #27, #37 |
| 26/11 | Adrian (+ Oussama) | **Q2** : `q2_frequent_patterns.py` + notebook 06 ; fiche Q2 | ✅ PR #28, #33, #35 |
| 26/11 | Richard (+ Clément) | **Q3** : `q3_forecasting.py` + notebook 07 + `evaluation.py` ; fiche Q3 | ✅ PR #29 à #32 |

**Reste** (27/11 → 30/11) :

| Quand | Qui | Quoi | Attend | Débloque |
|---|---|---|---|---|
| ~~ven. 27/11~~ | Clément (+ Richard) | ~~**Fiche Q4**~~ → ✅ 27/11 (PR #41), validée le 30/11 (D-034) | — | Q4 |
| ven. 27/11 | Clément | Environnement figé : `pytest tests/test_environment.py` → D-005 (Oussama : ✅ reporté le 26/11) | — | porte J1 complète |
| ~~ven. 27/11 → lun. 30/11~~ | Clément (+ Richard) | ~~**Q4**~~ → ✅ 27/11 (PR #41) : `q4_spatial_clustering.py` + notebook 08 + métriques dans `evaluation.py` | fiche Q4 | J4 |
| ~~ven. 27/11 → lun. 30/11~~ | Oussama (+ Richard) | ~~**Dashboard dans `main`**~~ → ✅ 26/11 : `dashboard/app.py` repris de la base d'Oussama (`oussama_project_tasks`) et branché par Richard sur `data/final/q*_*.csv` ; 6 onglets, filtres, export HTML. **Oussama relit la PR** et doit pouvoir le présenter | — | S4 |
| ~~lun. 30/11~~ | Clément | ~~Tables Q4 pour le dashboard~~ → ✅ 27/11 : contrat respecté, onglet Q4 rempli (PR #41, puis carte et filtre ajoutés par Richard) | Q4 | J4 |
| ~~ven. 27/11~~ | Richard | ~~Fixer le nom des livrables~~ → ✅ `Richard_kuete` (26/11) | — | dépôt |
| ~~🤝 lun. 30/11~~ ✅ | **Les 4** | Séance courte : trancher le §10 des fiches Q1, Q2 et **Q4** (paramètres DBSCAN, silhouette négative, cluster parisien) ; si la méthode change, Clément relance Q4 **avant le gel du 02/12**. *28/11 : HDBSCAN appliqué par Richard en l'absence de Clément (D-031), ✅ 30/11 : HDBSCAN validé en séance ; fiches Q1, Q2 et Q4 et interprétation validées (D-031 à D-035, CR séance 03)* | fiches | J4 |

#### S3 — 01/12 → 02/12 · Terminer, évaluer, interpréter

| Quand | Qui | Quoi | Attend | Débloque |
|---|---|---|---|---|
| mar. 01/12 | Clément (+ Richard) | Appliquer les décisions de la séance sur Q4 (métriques déjà dans `evaluation.py`, PR #41) ; relancer `python dashboard/app.py` pour vérifier l'onglet | séance 30/11 | J4 |
| mar. 01/12 | Pilotes des requêtes | Relecture finale : chaque indicateur expliqué en markdown (−2 pts sinon) | — | J4 |
| 🤝 mer. 02/12 | **Les 4** | **Présentations croisées** (cf. §3) + interprétation (étape 13) | Q1 à Q4 | — |
| mer. 02/12 au soir | Gardien Git | 🔒 **GEL DU CODE** : plus aucune nouvelle analyse, seulement des corrections | tout fusionné | S4 |

🚦 **Porte J4 (02/12)** : chaque requête a son graphique, sa cellule markdown pour chaque indicateur et son évaluation.

#### S4 — 03/12 → 06/12 · Restituer

| Quand | Qui | Quoi | Attend | Débloque |
|---|---|---|---|---|
| jeu. 03/12 → ven. 04/12 | Oussama (+ Clément) | `dashboard/app.py` final : 4 requêtes, noms des membres, nom du dataset | gel du code | export |
| jeu. 03/12 → sam. 05/12 | Richard (+ Adrian) | Notebook final `Richard_kuete_notebook.ipynb` : fonctions de `src/` avec en-têtes, markdown, `main` qui lance le dashboard. *Assemblé dès le 28/11 par script : reste à le régénérer après le gel et à le faire relire par Adrian* | gel du code | dépôt |
| jeu. 03/12 → sam. 05/12 | Adrian (+ Clément) | Slides (5 min) : chacun fournit 1 slide sur la requête qu'il **présente en croisé** | figures | répétitions |
| ven. 04/12 | Clément (+ Oussama) | README final | gel du code | — |
| sam. 05/12 | Oussama | Export du dashboard en HTML (preuve de fonctionnement, −2 pts sinon) | dashboard | dépôt |
| 🤝 dim. 06/12 | **Les 4** | Test « machine neuve » (clone, installation, *Run All*) + **4 répétitions chronométrées**, une par membre | tout | J5 |

🚦 **Porte J5 (06/12)** : les 3 livrables sont prêts et chacun des 4 membres a fait sa démo blanche.

#### Rendu — 07/12 → 08/12

| Quand | Qui | Quoi |
|---|---|---|
| lun. 07/12 | Tous | Dernières corrections issues des répétitions, uniquement |
| **lun. 07/12** | **Richard** (chef d'équipe) | 📦 **Dépôt sur DVLC** des 3 livrables |
| mar. 08/12 | — | **Date limite** (D-006) : journée de secours, rien n'y est planifié |

*Abandonné faute de temps* : le ML optionnel (`modeling.py`, notebook 09, restés vides et retirés du dépôt le 28/11). Il ne revient que si la porte J5 est franchie avant le 06/12.

### 5.3 Si quelqu'un prend du retard
1. Le pilote le signale **dès qu'il le sait**, au point asynchrone : on ne découvre pas un retard en séance.
2. Le copilote reprend la tâche ou la partage. Il connaît le fichier, c'est son rôle.
3. Si la tâche est sur le chemin critique (§5.1), le coordinateur réorganise la semaine. On réduit alors le périmètre (par exemple, le ML optionnel saute) plutôt que de repousser le gel du code.

---

## 6. Règle d'or

> Un fichier = **un seul pilote à la fois**. Pour modifier un fichier dont on n'est pas pilote, on **prévient le pilote** et on passe par une PR qu'il relit. En cas d'absence d'un pilote, son copilote prend le relais : c'est pour cela qu'il doit tout comprendre.
