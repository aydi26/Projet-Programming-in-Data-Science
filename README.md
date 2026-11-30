# 🚗 Accidents de la route en France — Projet *Programming for Data Science*

> ESILV — A4 DIA — Programming for Data Science (H. Alatrista-Salas)
> Analyse et visualisation des accidents corporels de la circulation routière en France, selon le processus **KDD** (*Knowledge Discovery in Databases*).

**Statut** : 🟡 Phase 4 — les 4 requêtes sont faites et restituées dans le dashboard ; fiches des 4 requêtes, méthode spatiale (HDBSCAN) et interprétation validées en séance le 30/11 (D-031 à D-035) ; restent les livrables (rendu le 08/12/2026). Voir l'[avancement](docs/suivi.md).

## 👥 Équipe

| Membre | Pilote de |
|---|---|
| **Richard Kuete** (chef d'équipe) | chargement des données, notebook 03, requête temporelle (Q3), `evaluation.py`, branchement du dashboard sur les résultats |
| Clément Samson | notebook 02 (qualité), `visualization.py`, requête spatiale (Q4) |
| Adrian Verdes | `data_cleaning.py`, `feature_engineering.py`, requête motifs fréquents (Q2) |
| Oussama Khadraoui | notebook 04 (EDA), requête d'agrégation (Q1) et données INSEE, base du dashboard |

Chaque fichier a un pilote et un copilote, et chaque membre participe à toutes les étapes : voir la [répartition](docs/repartition.md) et l'[organisation](docs/organisation_equipe.md).

## 📦 Dataset

**BAAC — Bases de données annuelles des accidents corporels de la circulation routière** (ONISR / Ministère de l'Intérieur), publiées sur [data.gouv.fr](https://www.data.gouv.fr/fr/datasets/bases-de-donnees-annuelles-des-accidents-corporels-de-la-circulation-routiere-annees-de-2005-a-2025/) sous Licence Ouverte Etalab.

**Périmètre étudié : 2019 à 2025** (7 années, 28 fichiers, ~223 Mo). Le choix est justifié dans [D-002](docs/decisions.md).

- ⏱ **Temporel** : date et heure de chaque accident
- 🌍 **Spatial** : département, commune, coordonnées GPS
- 📊 **Analytique** : conditions (lumière, météo, route), véhicules, usagers et gravité

➡️ Étude complète : [docs/dataset.md](docs/dataset.md)

## 🎯 Les 4 requêtes et leurs résultats

Sur **382 721 accidents corporels** (2019-2025), dont **22 021 mortels** (5,75 %).

| Requête | Méthode | Résultat principal | Notebook | Module |
|---|---|---|---|---|
| **Q1 — Agrégation** | `groupby` par département et par tranche horaire, taux pour 100 000 habitants (population **INSEE**, bonus) | Paris a le plus d'accidents par habitant (224 par an pour 100 000), mais seulement 0,77 % sont mortels. La nuit (22h-05h) n'a que 13 % des accidents mais 9,5 % sont mortels, contre 4,9 % à la pointe du soir | [05](notebooks/05_requete_agregation.ipynb) | [`q1_aggregation.py`](src/q1_aggregation.py) |
| **Q2 — Motifs fréquents** | Apriori sur les circonstances (support 0,01, D-027), règles vers « accident mortel » | 77 règles. Collision « autre » hors agglomération : 15,6 % de mortels, soit 2,7 fois le taux de base | [06](notebooks/06_requete_motifs_frequents.ipynb) | [`q2_frequent_patterns.py`](src/q2_frequent_patterns.py) |
| **Q3 — Prévision** | SARIMA(0,0,1)(1,1,0)₁₂ avec indicatrices de confinement, comparé à une prévision naïve saisonnière | Il bat la prévision naïve en validation (MAE 230 contre 292) et en test 2025 (151 contre 166). **Prévision 2026 : 54 814 accidents** | [07](notebooks/07_requete_temporelle_prevision.ipynb) | [`q3_forecasting.py`](src/q3_forecasting.py) |
| **Q4 — Clustering spatial** | HDBSCAN en distance haversine (`min_cluster_size` 100), métropole ; DBSCAN remplacé (D-031, validée le 30/11) | 653 clusters, 33 % de bruit, silhouette +0,52. Plus un cluster est étendu, plus il est mortel : 1,6 % sous 2 km de rayon, 11,4 % au-delà de 10 km. Les clusters les plus mortels sont des zones étendues, pas des points noirs | [08](notebooks/08_requete_spatiale_clustering.ipynb) | [`q4_spatial_clustering.py`](src/q4_spatial_clustering.py) |

Les questions, choix et limites de chaque requête sont détaillés dans sa **fiche** ([`docs/decisions.md`](docs/decisions.md)). Les résultats sont écrits dans [`data/final/`](data/final/) et restitués dans un **tableau de bord Dash** ([`dashboard/app.py`](dashboard/app.py)).

## 🗂 Structure

```
config/        configuration centrale (chemins, années, paramètres)
data/          raw → processed → final (+ external)
notebooks/     notebooks d'analyse numérotés par étape
src/           fonctions Python réutilisables
dashboard/     application Dash
tests/         tests pytest
reports/       figures et rapports
deliverables/  fichiers rendus sur DVLC
docs/          documentation et pilotage du projet
```

➡️ Détails et justifications : [docs/architecture.md](docs/architecture.md)

## ⚙️ Installation

### Prérequis

| | |
|---|---|
| **Python** | **3.12 ou plus récent** (contrainte de `numpy`, cf. `requirements.txt`). Vérifier avec `python --version`. Testé sur 3.13 (CI) et 3.14. |
| **Git** | `git --version` |

> Le jeu de versions figé est validé chez 3 membres sur 4 ; la décision **D-005** attend la mesure du 4ᵉ : voir [`docs/decisions.md`](docs/decisions.md).

### 1. Récupérer le dépôt

```bash
git clone https://github.com/aydi26/Projet-Programming-in-Data-Science.git
cd Projet-Programming-in-Data-Science
```

### 2. Créer l'environnement virtuel

Un environnement par membre, **jamais versionné** (`.venv/` est dans `.gitignore`).

```bash
python -m venv .venv
```

Puis l'activer :

| Système | Commande |
|---|---|
| Windows (PowerShell) | `.venv\Scripts\Activate.ps1` |
| Windows (cmd) | `.venv\Scripts\activate.bat` |
| macOS / Linux | `source .venv/bin/activate` |

### 3. Installer les dépendances

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configurer nbdime (une seule fois par machine)

Obligatoire : sans lui, les conflits Git sur les `.ipynb` sont illisibles (cf. [CONTRIBUTING.md](CONTRIBUTING.md) §6).

```bash
nbdime config-git --enable --global
```

### 5. Vérifier que tout fonctionne

```bash
pytest tests/test_environment.py -v
```

Les 14 vérifications exercent ce dont le projet a réellement besoin : lecture au format BAAC 2019+ (séparateur `;`, décimales à virgule), aller-retour Parquet, Apriori et règles d'association, SARIMAX avec prévision à 12 mois, DBSCAN en métrique *haversine*, callback Dash, et relecture de `config/config.yaml`. **Tant que ces tests ne passent pas chez un membre, il ne doit pas commencer à coder.**

## ▶️ Utilisation

### Ouvrir le dashboard

Les résultats des 4 requêtes sont versionnés dans `data/final/` : le dashboard se lance **sans télécharger ni recalculer quoi que ce soit**.

```bash
python dashboard/app.py
```

Puis ouvrir <http://127.0.0.1:8050>. Six onglets : vue d'ensemble, Q1 à Q4 (avec filtres), méthodologie. Au lancement, il écrit aussi l'export HTML autonome [`deliverables/Richard_kuete_dashboard.html`](deliverables/), qui s'ouvre hors ligne dans un navigateur.

### Tout régénérer depuis les données brutes

Chaque étape lit la sortie de la précédente ; l'ordre compte.

```bash
python -m src.data_cleaning          # télécharge les 28 CSV BAAC (~223 Mo) si absents, nettoie → data/processed/
python -m src.feature_engineering    # variables dérivées → data/processed/*_features.parquet
python -m src.q1_aggregation         # télécharge la population INSEE, puis → data/final/q1_*.csv
python -m src.q2_frequent_patterns   # → data/final/q2_*.csv
python -m src.q3_forecasting         # → data/final/q3_*.csv
python src/q4_spatial_clustering.py  # → data/final/q4_*.csv (HDBSCAN, 40 à 70 min ; DBSCAN : 20 s)
```

Relancer ces modules sur les mêmes données redonne **exactement** les fichiers versionnés. Les notebooks 01 à 08 se lisent dans l'ordre et appellent ces mêmes fonctions de `src/`.

### Notebook final (livrable DVLC)

[`deliverables/Richard_kuete_notebook.ipynb`](deliverables/Richard_kuete_notebook.ipynb) est **généré** à partir de `src/` et `dashboard/app.py` : on ne le modifie jamais à la main.

```bash
python scripts/assembler_notebook.py   # réassemble le notebook après toute modification de src/
```

Son bloc `main` exécute tout, du téléchargement au dashboard : environ **1 h** la première fois (HDBSCAN), puis **2 à 3 min**, les étiquettes de Q4 étant relues depuis `data/processed/q4_etiquettes.npz` tant que les données et les paramètres n'ont pas changé. La procédure complète (exécution, copie PNG des figures) est dans [`deliverables/README.md`](deliverables/README.md).

### Figures sur GitHub

Les figures Plotly sont interactives dans Jupyter et VS Code, mais GitHub ne les affiche pas. Chaque figure des notebooks 04 à 08 et du notebook final porte donc aussi une **copie PNG**, que GitHub montre à sa place :

```bash
python scripts/ajouter_png_figures.py notebooks/04_eda.ipynb   # après chaque exécution d'un notebook
```

Le script ne réexécute rien. Il demande l'outil facultatif `kaleido` (voir `requirements.txt`).

### Lancer les tests

```bash
pytest                               # 214 tests, environnement compris
```

Une CI GitHub Actions relance les tests à chaque pull request, sauf ceux de l'environnement et du téléchargement.

### Problèmes connus

<details>
<summary><strong>Windows — « Nom de fichier ou extension trop long » pendant l'installation</strong></summary>

Windows limite les chemins à **260 caractères**. Le fichier le plus profond installé par JupyterLab fait à lui seul 155 caractères. Avec ce dépôt placé dans `C:\Users\adria\OneDrive\Bureau\Programming for data science\Projet-Programming-in-Data-Science` (94 caractères), on arrive à **256 caractères : il ne reste que 4 caractères de marge.**

➡️ Si ton dossier de projet est un peu plus long que celui-ci, l'installation **échouera**. Deux solutions :

1. **Activer les chemins longs** (recommandé), dans un PowerShell *administrateur* :
   ```powershell
   New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" `
     -Name LongPathsEnabled -Value 1 -PropertyType DWord -Force
   ```
   Puis redémarrer.
2. **Ou** cloner le dépôt plus près de la racine, par exemple `C:\dev\baac`.

</details>

<details>
<summary><strong>Windows — « l'exécution de scripts est désactivée sur ce système »</strong></summary>

PowerShell refuse d'exécuter `Activate.ps1`. Au choix : utiliser `.venv\Scripts\activate.bat` dans `cmd`, ou autoriser les scripts pour ton seul compte :

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

</details>

<details>
<summary><strong>OneDrive</strong></summary>

Si le dépôt est dans un dossier synchronisé OneDrive, la création du `.venv` déclenche la synchronisation de milliers de fichiers. Ce n'est pas bloquant (`.venv/` est ignoré par Git), mais on peut mettre `.venv` en pause dans OneDrive, ou cloner hors de OneDrive.

</details>

<details>
<summary><strong>`pip` installe une version « .dev » de <code>wrapt</code></strong></summary>

C'est attendu sans la dernière ligne de `requirements.txt`, qui existe précisément pour l'empêcher. Si tu as installé sans ce fichier, corrige avec `pip install "wrapt==2.5.2"`. L'explication complète est en commentaire dans `requirements.txt`.

</details>

## 📚 Documentation

| Document | Contenu |
|---|---|
| [dataset.md](docs/dataset.md) | Provenance, structure, variables, qualité, limites |
| [architecture.md](docs/architecture.md) | Arborescence et principes |
| [stack_technique.md](docs/stack_technique.md) | Outils retenus et écartés, avec justification |
| [feuille_de_route.md](docs/feuille_de_route.md) | Les 14 étapes : objectifs, livrables, critères de fin |
| [organisation_equipe.md](docs/organisation_equipe.md) | Méthode de travail à 4, rôles tournants, calendrier |
| [repartition.md](docs/repartition.md) | Qui pilote / copilote quel fichier, et quand |
| [decisions.md](docs/decisions.md) | Journal des décisions et fiches des 4 requêtes |
| [interpretation.md](docs/interpretation.md) | Ce que disent les 4 requêtes ensemble : messages clés, limites, plan des slides |
| [suivi.md](docs/suivi.md) | Avancement, blocages, checklist de conformité |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Règles Git / GitHub |

## 📄 Licence et source

Données : © ONISR — Licence Ouverte / Open Licence (Etalab).
