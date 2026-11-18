# 🚗 Accidents de la route en France — Projet *Programming for Data Science*

> ESILV — A4 DIA — Programming for Data Science (H. Alatrista-Salas)
> Analyse et visualisation des accidents corporels de la circulation routière en France, selon le processus **KDD** (*Knowledge Discovery in Databases*).

**Statut** : 🟡 Phase 1 — Cadrage (aucun code pour l'instant). Voir l'[avancement](docs/suivi.md).

## 👥 Équipe

| Membre | |
|---|---|
| Richard | |
| Clément | |
| Adrian | |
| Oussama | |

*Chef d'équipe : à désigner.* Chaque membre participe à toutes les étapes : voir l'[organisation](docs/organisation_equipe.md).

## 📦 Dataset

**BAAC — Bases de données annuelles des accidents corporels de la circulation routière** (ONISR / Ministère de l'Intérieur), publiées sur [data.gouv.fr](https://www.data.gouv.fr/fr/datasets/bases-de-donnees-annuelles-des-accidents-corporels-de-la-circulation-routiere-annees-de-2005-a-2025/) sous Licence Ouverte Etalab.

**Périmètre étudié : 2019 à 2025** (7 années, 28 fichiers, ~223 Mo). Le choix est justifié dans [D-002](docs/decisions.md).

- ⏱ **Temporel** : date et heure de chaque accident
- 🌍 **Spatial** : département, commune, coordonnées GPS
- 📊 **Analytique** : conditions (lumière, météo, route), véhicules, usagers et gravité

➡️ Étude complète : [docs/dataset.md](docs/dataset.md)

## 🎯 Objectifs

| Requête | Technique envisagée |
|---|---|
| Agrégation | `groupby` sur une question métier |
| Motifs fréquents | Apriori / FP-Growth : conditions associées aux accidents graves |
| Temporelle | Prévision SARIMA du nombre mensuel d'accidents |
| Spatiale | Clustering DBSCAN : zones de concentration d'accidents |
| *Bonus* | Normalisation par la population INSEE (dataset externe) |

Le tout est restitué dans un **tableau de bord Dash**.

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
| **Python** | **3.12 ou plus récent** (contrainte de `numpy`, cf. `requirements.txt`). Vérifier avec `python --version`. Testé sur 3.13.16. |
| **Git** | `git --version` |

> La version exacte de Python commune aux 4 membres est la décision **D-005**, encore ouverte : voir [`docs/decisions.md`](docs/decisions.md).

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
| [decisions.md](docs/decisions.md) | Journal des décisions |
| [suivi.md](docs/suivi.md) | Avancement, blocages, checklist de conformité |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Règles Git / GitHub |

## 📄 Licence et source

Données : © ONISR — Licence Ouverte / Open Licence (Etalab).
