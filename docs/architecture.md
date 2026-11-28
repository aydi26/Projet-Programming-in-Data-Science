# Architecture du projet

## 1. Arborescence

```
Projet-Programming-in-Data-Science/
│
├── README.md                  ← Vitrine du projet : objectif, équipe, installation, résultats
├── CONTRIBUTING.md            ← Règles Git/GitHub de l'équipe
├── requirements.txt           ← Dépendances Python
├── .gitignore / .gitattributes
├── Final_project.pdf          ← Sujet officiel
│
├── config/
│   └── config.yaml            ← Chemins, années, URLs, paramètres : AUCUNE valeur en dur dans le code
│
├── data/                      ← Jamais modifié à la main ; uniquement produit par le code
│   ├── raw/                   ← CSV bruts téléchargés, intouchables (non versionnés)
│   ├── processed/             ← Données nettoyées et jointes, en Parquet (non versionnées)
│   ├── final/                 ← Tables prêtes pour les requêtes et le dashboard (versionnées si < 50 Mo)
│   └── external/              ← Données externes : population INSEE… (non versionnées)
│
├── notebooks/                 ← Travail d'exploration, un notebook par étape
│   ├── 01_comprehension_donnees.ipynb
│   ├── 02_qualite_donnees.ipynb
│   ├── 03_nettoyage_pretraitement.ipynb
│   ├── 04_eda.ipynb
│   ├── 05_requete_agregation.ipynb
│   ├── 06_requete_motifs_frequents.ipynb
│   ├── 07_requete_temporelle_prevision.ipynb
│   └── 08_requete_spatiale_clustering.ipynb
│
├── src/                       ← Fonctions réutilisables (source de vérité du code)
│   ├── data_loading.py        ← téléchargement + lecture des 4 tables
│   ├── data_cleaning.py       ← valeurs manquantes, types, harmonisation, jointures
│   ├── feature_engineering.py ← variables dérivées (âge, tranche horaire, jour de semaine…)
│   ├── q1_aggregation.py      ← requête 1 : agrégation
│   ├── q2_frequent_patterns.py← requête 2 : motifs fréquents
│   ├── q3_forecasting.py      ← requête 3 : prévision temporelle
│   ├── q4_spatial_clustering.py ← requête 4 : clustering spatial
│   │                            (1 fichier par requête = pas de conflit Git entre binômes)
│   ├── evaluation.py          ← métriques et comparaison des modèles
│   └── visualization.py       ← fonctions de graphiques réutilisées par les notebooks et le dashboard
│
├── dashboard/
│   ├── app.py                 ← Application Dash : lit data/final/ sans rien recalculer ; écrit aussi l'export HTML
│   └── assets/style.css       ← style servi par Dash et repris dans l'export
│
├── tests/                     ← Tests pytest des fonctions critiques (lecture, nettoyage)
│
├── models/                    ← Modèles entraînés (non versionnés)
│
├── reports/
│   └── figures/               ← Graphiques exportés (PNG/HTML) pour le rapport et les slides
│
├── deliverables/              ← Ce qui est rendu sur DVLC : Richard_kuete_notebook.ipynb, Richard_kuete_slides.pdf, Richard_kuete_dashboard.html
│
├── docs/                      ← Documentation et pilotage
│   ├── dataset.md             ← Étude du dataset (référence)
│   ├── architecture.md        ← Ce document
│   ├── stack_technique.md     ← Outils retenus et justification
│   ├── feuille_de_route.md    ← Les 14 étapes du projet
│   ├── organisation_equipe.md ← Méthode de travail à 4
│   ├── decisions.md           ← Journal des décisions
│   ├── suivi.md               ← Tableau de bord d'avancement
│   └── comptes_rendus/        ← Un compte rendu par séance
│
└── .github/                   ← Modèles de Pull Request et d'issue
```

## 2. Principes de conception (et pourquoi)

| Principe | Explication | Ce que ça évite |
|---|---|---|
| **Les données brutes sont immuables** | On ne modifie jamais `data/raw/`. Tout nettoyage produit un **nouveau** fichier dans `processed/`. | Perdre l'original ; ne plus savoir d'où vient un chiffre. |
| **Flux à sens unique** `raw → processed → final` | Chaque dossier est produit par le précédent, au moyen de fonctions. | Les données « bricolées » à la main, impossibles à reproduire. |
| **Configuration centralisée** | Chemins, années et paramètres sont dans `config.yaml`. | Les chemins Windows d'un membre qui cassent le code des 3 autres. |
| **Notebooks = récit, `src/` = logique** | Les notebooks expliquent, montrent et interprètent ; les fonctions vivent dans `src/`. | Le copier-coller de code entre notebooks, avec des versions qui divergent. |
| **Parquet pour l'intermédiaire** | Format binaire, typé et compressé. Les types (dates, catégories) sont conservés. | Relire 223 Mo de CSV et retaper les colonnes à chaque fois. |
| **Numérotation des notebooks** | L'ordre d'exécution est explicite. | « Quel notebook lancer d'abord ? » |

## 3. ⚠️ Contrainte du sujet : le notebook final unique

Le guide impose un **notebook livrable unique** (`Richard_kuete_notebook.ipynb`) dans lequel :
- **toutes** les fonctions sont définies avec `def`, chacune précédée de l'en-tête `# Fonction / # Input / # Output` ;
- un bloc `if __name__ == "__main__":` placé **à la fin** appelle toutes les fonctions et **lance le dashboard**.

Or le correcteur lit le notebook. Si celui-ci se contente de faire `from src.analysis import ...`, les fonctions **ne sont pas visibles** dans le notebook, et on risque la pénalité de −2 pts.

**Proposition (décision D-004, à valider ensemble) :**
- **pendant le développement**, `src/` est la source de vérité : c'est testable, relisible en PR, et cela évite les conflits de notebooks ;
- **pour le rendu** (étape 14), on **assemble** le notebook final dans `deliverables/` : une section par module, qui reprend les fonctions de `src/` dans des cellules, avec des cellules markdown explicatives entre elles, puis le bloc `main`.

**Mis en œuvre le 28/11** : `scripts/assembler_notebook.py` génère le notebook final et vérifie les règles du sujet avant de l'écrire (cf. `deliverables/README.md`).

L'alternative (tout écrire directement dans un seul notebook partagé) est plus simple au départ. Mais à 4, elle produit des conflits Git permanents sur un même `.ipynb`.

## 4. Évolution prévue

L'arborescence est volontairement **minimale**. On ajoutera seulement si le besoin apparaît :
- `src/` deviendra un sous-dossier par thème si un module dépasse ~400 lignes ;
- `sql/` sera ajouté seulement si PostgreSQL est un jour retenu (non prévu, cf. `stack_technique.md`) ;
- le ML optionnel a été abandonné faute de temps (`repartition.md` §5.2) : `09_machine_learning.ipynb` et `modeling.py`, restés vides, ont été retirés le 28/11. S'il revient, on les recrée. `evaluation.py` sert aux requêtes Q3 et Q4.
