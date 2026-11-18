# Guide de contribution — Git & GitHub à 4

> Objectif : que Richard, Clément, Adrian et Oussama puissent travailler **en même temps** sans jamais casser `main`, et que **chacun comprenne chaque ligne fusionnée**.

---

## 1. Organisation du dépôt

| Élément | Choix | Pourquoi |
|---|---|---|
| Visibilité | **Public** | Exigé par le guide du projet (tâche 4, 1 pt). |
| Branche principale | `main`, **protégée** | Toujours fonctionnelle : c'est ce que l'enseignant clone. |
| Modèle de branches | *GitHub Flow* : `main` + branches courtes | Plus simple que Git Flow (pas de `develop`), suffisant pour 4 personnes et ~6 semaines. |
| Suivi des tâches | **GitHub Issues + GitHub Projects** (tableau Kanban) | Lie chaque tâche à sa branche et à sa PR ; visible par tous. |
| Propriétaires | Les 4 membres ont le rôle *Maintain* | Pas de membre « chef du code » : responsabilité partagée. |

**Protection de `main`** (Settings → Branches → Add rule) :
- ☑ Require a pull request before merging
- ☑ Require approvals : **1** (idéalement 2 pour les fonctions des 4 requêtes)
- ☑ Dismiss stale approvals when new commits are pushed
- ☑ Require conversation resolution before merging
- ☐ Ne **jamais** autoriser le *force push* sur `main`

---

## 2. Branches

### Convention de nommage

```
<type>/<numéro-issue>-<description-courte-en-kebab-case>
```

| Type | Usage | Exemple |
|---|---|---|
| `feat/` | Nouvelle fonctionnalité / analyse | `feat/12-requete-apriori` |
| `data/` | Récupération, nettoyage, préparation | `data/4-chargement-2019-2025` |
| `eda/` | Exploration, visualisations | `eda/8-saisonnalite-mensuelle` |
| `fix/` | Correction d'un bug | `fix/21-encodage-latin1` |
| `docs/` | Documentation uniquement | `docs/3-dictionnaire-variables` |
| `test/` | Ajout de tests | `test/15-tests-nettoyage` |
| `chore/` | Config, dépendances, outillage | `chore/2-requirements-figes` |

### Branches fonctionnelles, pas individuelles

On **n'utilise pas** de branches `richard`, `clement`, etc. Une branche = **une tâche** (une issue), pas une personne. Raisons :
- une branche personnelle vit longtemps → elle diverge → gros conflits ;
- elle crée de fait 4 sous-projets, ce que l'équipe veut éviter ;
- une branche de tâche peut être reprise par n'importe qui (binôme, relais).

**Durée de vie cible : 1 à 3 jours.** Au-delà, découper la tâche.

---

## 3. Cycle de travail standard

```bash
# 1. Partir d'un main à jour
git switch main
git pull

# 2. Créer la branche de la tâche (issue #12)
git switch -c feat/12-requete-apriori

# 3. Travailler, committer souvent (petits commits)
git add <fichiers précis>          # éviter "git add ." aveugle
git commit -m "feat(analysis): ajoute l'encodage one-hot des transactions"

# 4. Se resynchroniser au moins une fois par jour
git fetch origin
git rebase origin/main             # ou "git merge origin/main" si l'équipe préfère

# 5. Pousser et ouvrir la Pull Request
git push -u origin feat/12-requete-apriori
```

---

## 4. Pull Requests

1. **Une PR = une issue.** Le titre suit la convention de commit ; la description contient `Closes #12`.
2. Remplir le **modèle de PR** (`.github/pull_request_template.md`) : quoi, pourquoi, comment tester, captures.
3. **Taille** : < 400 lignes modifiées hors notebooks. Plus gros → découper.
4. **Relecteur** : quelqu'un qui **n'a pas** travaillé sur la tâche. On fait tourner (voir `docs/organisation_equipe.md`).
5. **Fusion** : *Squash and merge* (un commit propre par tâche dans `main`), puis suppression de la branche.
6. Celui qui ouvre la PR **ne la fusionne pas lui-même** sans approbation.

### Revue de code collective

La revue n'est pas un contrôle : c'est **le moyen principal pour que chacun maîtrise tout le projet** (le jour J, n'importe qui peut être tiré au sort pour la démo).

Le relecteur vérifie :
- [ ] Je comprends ce que fait le code **et pourquoi** — sinon, je pose la question en commentaire.
- [ ] Chaque fonction a l'en-tête `# Fonction / # Input / # Output` (sinon −2 pts au barème).
- [ ] Les décisions (suppression d'une colonne, d'outliers…) sont justifiées en commentaire ou markdown.
- [ ] Le notebook s'exécute de haut en bas (*Restart & Run All*) sans erreur.
- [ ] Aucun chemin en dur, aucune donnée brute committée.
- [ ] Les indicateurs sont expliqués en markdown (sinon −2 pts par indicateur).

Une fois par semaine, **revue collective en séance** : on projette les PR de la semaine et l'auteur les explique aux 3 autres.

---

## 5. Convention des commits — *Conventional Commits*

```
<type>(<portée>): <description à l'impératif, en minuscules, sans point final>
```

- **Types** : `feat`, `fix`, `data`, `eda`, `docs`, `test`, `refactor`, `chore`
- **Portées** : `loading`, `cleaning`, `features`, `analysis`, `model`, `viz`, `dashboard`, `notebook`, `docs`, `config`

Exemples :
```
data(loading): lit les 4 tables 2019-2025 avec le bon séparateur
fix(cleaning): convertit les latitudes à virgule décimale
docs(dataset): documente la rupture de format de 2019
eda(viz): ajoute la carte de chaleur heure × jour de semaine
```

Un commit = **un changement logique**. « update », « fix stuff », « wip » sont interdits sur `main` (le squash permet de les nettoyer avant fusion).

---

## 6. Gestion des conflits

**Prévenir plutôt que guérir :**
- branches courtes + `git pull` / `rebase` quotidien ;
- annoncer sur le canal d'équipe quand on touche un fichier partagé (`src/data_cleaning.py`, `config.yaml`) ;
- **un notebook = un propriétaire à la fois** : on ne modifie pas à deux le même `.ipynb` en parallèle.

**Notebooks** : les conflits dans le JSON d'un `.ipynb` sont illisibles. Installer **nbdime** une fois :
```bash
nbdime config-git --enable --global
```
→ `git diff` et `git mergetool` affichent alors les cellules, pas le JSON. Avant de committer un notebook : *Kernel → Restart & Clear Output* si les sorties sont lourdes.

**Résoudre un conflit :**
1. `git status` → repérer les fichiers en conflit ;
2. ouvrir le fichier, garder la bonne version entre `<<<<<<<`, `=======`, `>>>>>>>` ;
3. **appeler l'autre auteur** si on n'est pas sûr — on ne supprime jamais le travail d'un autre en silence ;
4. `git add <fichier>` puis `git rebase --continue` (ou `git commit` après un merge) ;
5. relancer le notebook / les tests avant de pousser.

---

## 7. Données et fichiers volumineux

| Type de fichier | Versionné ? | Comment |
|---|---|---|
| CSV bruts data.gouv.fr (~223 Mo pour 2019-2025) | ❌ | Re-téléchargés par une fonction de `src/data_loading.py` (URLs dans `config.yaml`). |
| Données intermédiaires (`data/processed/`) | ❌ | Régénérées par le pipeline (Parquet). |
| Données finales agrégées (`data/final/`) | ✅ si < 50 Mo | Nécessaires au dashboard et à la démo. |
| Données externes (INSEE…) | ❌ | Téléchargées ; la source est documentée dans `docs/dataset.md`. |
| Figures (`reports/figures/`) | ✅ | Légères, utiles pour le rapport et les slides. |
| Modèles entraînés (`models/`) | ❌ | Ré-entraînables ; seuls les **résultats** d'évaluation sont versionnés. |

Limites GitHub : **avertissement à 50 Mo**, **refus à 100 Mo** par fichier. On **n'utilise pas Git LFS** (quota gratuit de 1 Go de bande passante, vite épuisé quand 4 personnes et un correcteur clonent).

> ⚠️ Un fichier volumineux committé par erreur reste dans l'historique même après suppression. En cas d'accident : **prévenir l'équipe avant de pousser**.

---

## 8. Documenter les contributions

- **Issues** : toute tâche, même petite, a une issue (assignée, avec étiquette et jalon).
- **PR** : la description explique le *pourquoi* ; les discussions de revue restent sur GitHub.
- **Décisions** : toute décision technique structurante est consignée dans [`docs/decisions.md`](docs/decisions.md).
- **Séances** : compte rendu dans [`docs/comptes_rendus/`](docs/comptes_rendus/).
- **Co-auteurs** : en binôme (*pair programming*), ajouter en fin de message de commit :
  ```
  Co-authored-by: Prénom Nom <email@exemple.com>
  ```
  → GitHub crédite les deux personnes. C'est la trace officielle d'un travail réellement collectif.
