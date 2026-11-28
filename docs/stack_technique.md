# Stack technique — choix et justifications

Règle appliquée : **un outil n'entre dans le projet que s'il répond à un besoin réel**, soit du sujet, soit des données.

## ✅ Retenus

| Outil | Besoin couvert | Pourquoi lui |
|---|---|---|
| **Python** (même version mineure pour les 4) | Langage imposé par le cours | — |
| **Jupyter (JupyterLab ou VS Code)** | Livrable `.ipynb` imposé ; démo en direct | Il mélange code, graphiques et markdown explicatif (le guide exige des cellules markdown pour chaque indicateur). |
| **pandas** | Lire, nettoyer, joindre et agréger les 4 tables | ~55 000 accidents/an, soit ~400 000 sur 7 ans : tient largement en mémoire. C'est l'outil central du cours. |
| **NumPy** | Calculs vectorisés | Utilisé par pandas et scikit-learn. |
| **pyarrow** (Parquet) | Stocker les données intermédiaires | Format typé et compressé, relecture ~10× plus rapide que le CSV. |
| **Matplotlib / Seaborn** | Graphiques statiques d'exploration | Rapides pour l'EDA (distributions, corrélations, heatmaps). |
| **Plotly** | Graphiques interactifs et **cartes** | Le dashboard Dash est construit sur Plotly : un même graphique sert au notebook et au dashboard. Cartes de points et de densité sans clé d'API. |
| **mlxtend** | Requête 2 : motifs fréquents | Implémente Apriori, FP-Growth et les règles d'association (support, confiance, lift) sur un DataFrame pandas. |
| **statsmodels** | Requête 3 : prévision | SARIMA, décomposition saisonnière, tests de stationnarité (ADF), ACF/PACF. C'est la référence pour les séries temporelles « classiques » vues en cours. |
| **scikit-learn** | Requête 4 : clustering spatial, et ML optionnel | DBSCAN avec la métrique *haversine* (distance réelle sur le globe) ; modèles de classification et métriques. |
| **Dash** | Tableau de bord (tâche 3, 2 pts) | **Cité explicitement par le guide.** Il se lance depuis le `main` du notebook, comme l'exige le sujet, et reste 100 % Python. |
| **Git + GitHub** | Collaboration, dépôt public (tâche 4) | Imposé. Issues et Projects pour le suivi. |
| **nbdime** | Diff et fusion de notebooks | Rend les conflits sur les `.ipynb` lisibles (cf. CONTRIBUTING.md). |
| **pytest** | Tests | Sécurise les fonctions de lecture et de nettoyage, où se cachent la plupart des bugs silencieux. |

## ❌ Écartés (pour l'instant)

| Outil | Pourquoi pas |
|---|---|
| **SQL / PostgreSQL** | Le volume (~quelques millions de lignes au maximum) ne le justifie pas, et pandas fait les jointures et agrégations. Un serveur de base de données ajouterait de l'installation sur 4 machines et une démo plus fragile, sans gain pour la note. *À reconsidérer seulement* si la mémoire devient un problème (peu probable : 7 années, ~223 Mo). Alternative légère dans ce cas : **DuckDB**, qui fait du SQL sur Parquet sans serveur. |
| **Power BI** | Il ne peut **pas être lancé depuis le `main` Python** du notebook, contrairement à ce qu'exige le guide. Il n'est disponible que sous Windows, et la démo serait déconnectée du code. |
| **Streamlit** | Excellent outil, mais une application Streamlit se lance avec la commande `streamlit run`, pas depuis un notebook. Dash, lui, se lance depuis une cellule et est cité par le sujet. |
| **Deep learning (TensorFlow / PyTorch)** | Ce n'est pas utile pour des données tabulaires de cette taille. Un modèle à base d'arbres (scikit-learn) est plus adapté et plus interprétable. |
| **Prophet / pmdarima** | statsmodels suffit et c'est ce qui est vu en cours. Ces bibliothèques ajoutent des dépendances parfois difficiles à installer (compilation). |
| **Git LFS** | Quota gratuit limité. Les données brutes sont re-téléchargeables, donc il n'y a pas besoin de les versionner. |

## Environnement commun

Pour éviter le classique « ça marche sur ma machine » :
1. **même version mineure de Python** pour les 4 membres (décision D-005 : constater les versions installées en séance 2 et choisir la plus ancienne commune, par exemple 3.12 ou 3.13) ;
2. un **environnement virtuel `.venv`** par membre, créé à partir de `requirements.txt` ;
3. des **versions figées** (`==`) dans `requirements.txt` dès que l'environnement fonctionne chez les 4 ;
4. une vérification : chacun exécute le même notebook *Restart & Run All* et obtient les mêmes chiffres.

### État au 17/11/2026 — versions figées ✅

Les 15 versions sont figées dans `requirements.txt` et vérifiées par `pytest tests/test_environment.py` (14 vérifications qui exercent réellement chaque outil : lecture au format BAAC 2019+, Parquet, Apriori et règles, SARIMAX à 12 mois, DBSCAN haversine, callback Dash, relecture de `config.yaml`).

| | Version figée | | Version figée |
|---|---|---|---|
| pandas | 3.1.1 | mlxtend | 0.25.0 |
| numpy | 2.5.5 | statsmodels | 0.15.0 |
| pyarrow | 26.0.1 | scikit-learn | 1.9.1 |
| matplotlib | 3.11.2 | dash | 4.5.0 |
| seaborn | 0.13.2 | jupyterlab | 4.6.6 |
| plotly | 7.1.0 | nbdime | 4.0.4 |
| | | pytest | 9.2.0 |
| | | pyyaml | 6.0.3 |

*(+ `wrapt==2.5.2`, contrainte transitive expliquée dans `requirements.txt`.)*

**Trois points de vigilance issus de cette installation** (détail dans la décision D-005) :
- **Python ≥ 3.12 est exigé**, et non 3.11 comme prévu initialement : c'est `numpy 2.5.5` qui l'impose. Testé sur 3.13.16.
- **`plotly 7` a supprimé `px.scatter_mapbox`** : les cartes utilisaient d'abord `px.scatter_map()`. **Depuis le 28/11, la carte de Q4 utilise `px.scatter_geo()`** (SVG, contours intégrés à Plotly) : `scatter_map` a besoin de WebGL et d'Internet pour son fond de carte, et l'export HTML du dashboard, preuve de fonctionnement à ouvrir hors ligne, restait vide.
- **Limite Windows de 260 caractères** : un `.venv` placé dans le dossier du projet atteint 256 caractères. La marge est de 4 caractères ; voir « Problèmes connus » dans le README.
