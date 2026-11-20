# Suivi du projet

> Mis à jour par le **coordinateur de la semaine** à la fin de chaque séance. Le détail des tâches vit dans **GitHub Issues / Projects** ; ce fichier en est la synthèse.

**Dernière mise à jour** : 20/11/2026 — partie « Données » terminée (PR #15 à #19)
**Phase en cours** : P2 — Comprendre les données (démarrée en avance sur le calendrier)

## Avancement par étape

| # | Étape | Statut | Jalon |
|---|---|---|---|
| 1 | Contexte et objectifs | 🟢 Terminé (à valider à 4) | J1 |
| 2 | Identification et récupération des données | 🟢 Terminé : dataset validé par l'enseignant (D-001), périmètre 2019-2025 (D-002), `data_loading.py` + 20 tests fusionnés (PR #15, #16) | J1 ✅* |
| 3 | Exploration initiale | 🟢 Terminé : notebook 01, tâche 1 du sujet (PR #17, #18, #19) | J2 |
| 4 | Qualité des données | 🟡 À démarrer : notebook 02 (Clément + Oussama), à partir des 10 points du §8 du notebook 01 | J2 |
| 5 | Nettoyage et prétraitement | ⚪ À faire | J2 |
| 6 | EDA approfondie | ⚪ À faire | J3 |
| 7 | Visualisation et tendances | ⚪ À faire | J3 |
| 8 | Problématiques métier | ⚪ À faire | J3 |
| 9 | Feature Engineering | ⚪ À faire | J4 |
| 10 | Préparation à la modélisation | ⚪ À faire | J4 |
| 11 | Les 4 requêtes (+ ML éventuel) | ⚪ À faire | J4 |
| 12 | Évaluation | ⚪ À faire | J4 |
| 13 | Interprétation | ⚪ À faire | J4 |
| 14 | Restitution et livrables | ⚪ À faire | J5 |

Légende : ⚪ À faire · 🟡 En cours · 🟢 Terminé · 🔴 Bloqué

## Prochaines actions

| Action | Responsable | Échéance |
|---|---|---|
| **Notebook 02 (qualité)** : quantifier les 10 points du §8 du notebook 01, intégrité des jointures, classer chaque variable | Clément (+ Oussama) | 26/11 |
| Préparer la **séance commune du 26/11** (décisions de nettoyage : `dep`, LIEUX 2023+, `vma`, `an_nais`, inversions lat/long) | Coordinateur S2 | 26/11 |
| Relever sa version de Python et passer `pytest tests/test_environment.py` **dans un `.venv` avec `requirements.txt`** (D-005) | Richard, Clément, Oussama | 23/11 |
| Valider à 4 les décisions D-003, D-004, D-007, D-008 | Tous | Séance 2 |
| Désigner le chef d'équipe et confirmer la date limite (D-006) | Tous | Séance 2 |
| Dépôt existant (`github.com/aydi26/Projet-Programming-in-Data-Science`) : vérifier qu'il est **public**, que les 4 membres y sont invités, et protéger `main` (cf. CONTRIBUTING §1) | Gardien Git S1 + propriétaire du dépôt | Séance 2 |
| Créer le tableau GitHub Projects et une issue par action de cette liste | Coordinateur S1 | Séance 2 |
| Installer l'environnement (Python, `.venv`, `requirements.txt`, nbdime) chez chacun | Chacun | Séance 2 |

## Blocages

| Blocage | Depuis | Piste |
|---|---|---|
| *J1 validée sauf D-005 : l'environnement figé n'est pas encore confirmé chez Richard, Clément et Oussama* | 18/11 | Voir prochaines actions |

## Décisions en attente
D-003, D-004, D-005, D-006, D-007, D-008 → voir [`decisions.md`](decisions.md).
✅ Tranchées : D-001 (dataset validé par l'enseignant), D-002 (2019-2025), le 18/11/2026.

---

## Conformité au sujet (checklist de rendu)

### Barème
- [ ] **T1 (2 pts)** : nombre de colonnes et types, lignes × colonnes, valeurs manquantes par colonne, plage de chaque variable, description en langage courant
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
