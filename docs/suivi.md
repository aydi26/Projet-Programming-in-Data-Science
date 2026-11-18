# Suivi du projet

> Mis à jour par le **coordinateur de la semaine** à la fin de chaque séance. Le détail des tâches vit dans **GitHub Issues / Projects** ; ce fichier en est la synthèse.

**Dernière mise à jour** : 18/11/2026 — Périmètre 2019-2025 validé (D-002)
**Phase en cours** : P1 — Cadrage

## Avancement par étape

| # | Étape | Statut | Jalon |
|---|---|---|---|
| 1 | Contexte et objectifs | 🟢 Terminé (à valider à 4) | J1 |
| 2 | Identification et récupération des données | 🟡 En cours : périmètre validé, 28 URLs dans la config, `data_loading.py` écrit et testé ; reste la validation de l'enseignant et la PR | J1 |
| 3 | Exploration initiale | ⚪ À faire | J2 |
| 4 | Qualité des données | ⚪ À faire | J2 |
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
| Relire `docs/` à 4 et valider ou modifier les décisions D-001 à D-008 | Tous | Séance 2 |
| Présenter le dataset à l'enseignant pour validation (D-001) | à désigner | Prochain TP |
| Désigner le chef d'équipe et confirmer la date limite (D-006) | Tous | Séance 2 |
| Dépôt existant (`github.com/aydi26/Projet-Programming-in-Data-Science`) : vérifier qu'il est **public**, que les 4 membres y sont invités, et protéger `main` (cf. CONTRIBUTING §1) | Gardien Git S1 + propriétaire du dépôt | Séance 2 |
| Créer le tableau GitHub Projects et une issue par action de cette liste | Coordinateur S1 | Séance 2 |
| Installer l'environnement (Python, `.venv`, `requirements.txt`, nbdime) chez chacun | Chacun | Séance 2 |

## Blocages

| Blocage | Depuis | Piste |
|---|---|---|
| Validation du dataset par l'enseignant (prérequis pour l'étape 3) | 17/11 | La demander au prochain TP |

## Décisions en attente
D-001 (enseignant), D-003, D-004, D-005, D-006, D-007, D-008 → voir [`decisions.md`](decisions.md).
✅ Tranchée : D-002 (2019-2025, le 18/11/2026).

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
