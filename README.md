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

> Les instructions détaillées seront complétées lors de la mise en place de l'environnement (séance 2).

```bash
git clone <url-du-depot>
cd Projet-Programming-in-Data-Science
python -m venv .venv
# Windows : .venv\Scripts\activate   |   macOS/Linux : source .venv/bin/activate
pip install -r requirements.txt
```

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
