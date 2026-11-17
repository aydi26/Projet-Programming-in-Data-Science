# Organisation de l'équipe

**Équipe** : Richard · Clément · Adrian · Oussama

> Principe directeur : **un seul projet, quatre personnes qui le maîtrisent entièrement.** On répartit des *tâches* ponctuelles, jamais des *parties* du projet. Le jour de la soutenance, n'importe lequel d'entre nous peut être tiré au sort pour la démo, et un membre absent coûte −8 pts.

---

## 1. Le cycle de travail par étape

Chaque étape de la feuille de route suit le même cycle en 4 temps :

```
  ① Séance commune          ② Travail en binômes        ③ Revue croisée           ④ Validation collective
  (comprendre, décider)  →  (réaliser, en parallèle) →  (PR relue par l'autre  →  (démo 5 min par
  les 4 ensemble             tâches courtes, issues      binôme, questions)        un membre TIRÉ AU SORT,
                             GitHub                                                 étape cochée « terminée »)
```

- **① Séance commune** : on lit ensemble la documentation ou les données, on discute les options et on **décide**. Les décisions vont dans `decisions.md`.
- **② Binômes** : 2 binômes travaillent sur des tâches complémentaires de la **même** étape. Ils sont **recomposés à chaque étape**, pour que chacun travaille avec chacun.
- **③ Revue croisée** : la PR d'un binôme est relue par l'autre binôme. Le relecteur doit pouvoir réexpliquer le code.
- **④ Validation** : on tire au sort la personne qui présente le travail de l'étape. Ce n'est pas forcément quelqu'un qui l'a codé. C'est **l'entraînement direct pour la soutenance**.

### Rotation des binômes (proposition)

| Étapes | Binôme A | Binôme B |
|---|---|---|
| 2 – 3 | Richard + Clément | Adrian + Oussama |
| 4 – 5 | Richard + Adrian | Clément + Oussama |
| 6 – 8 | Richard + Oussama | Clément + Adrian |
| 9 – 11 | Richard + Clément | Adrian + Oussama |
| 12 – 14 | Richard + Adrian | Clément + Oussama |

Pour les **4 requêtes** (étape 11), chaque binôme prend 2 requêtes. Ensuite, **chaque binôme présente ses requêtes à l'autre** et répond à ses questions jusqu'à ce que tout soit compris.

---

## 2. Rôles de coordination tournants

Ces rôles sont **transverses et temporaires**. Ils ne donnent pas la propriété d'une partie du code. Ils changent **chaque semaine**.

| Rôle | Responsabilités de la semaine |
|---|---|
| 🧭 **Coordinateur** | Prépare l'ordre du jour, anime la séance, met à jour `docs/suivi.md` et le tableau GitHub Projects. |
| 🌿 **Gardien Git** | Veille aux PR en attente, aide à résoudre les conflits, vérifie que `main` fonctionne (*Run All*). |
| 📝 **Scribe** | Rédige le compte rendu de séance et consigne les décisions dans `decisions.md`. |
| ✅ **Contrôle qualité** | Vérifie les règles du barème : en-têtes de fonctions, cellules markdown des indicateurs, justification des suppressions. |

| Semaine | 🧭 Coordinateur | 🌿 Git | 📝 Scribe | ✅ Qualité |
|---|---|---|---|---|
| S1 | Richard | Clément | Adrian | Oussama |
| S2 | Clément | Adrian | Oussama | Richard |
| S3 | Adrian | Oussama | Richard | Clément |
| S4 | Oussama | Richard | Clément | Adrian |
| S5 | Richard | Clément | Adrian | Oussama |

---

## 3. Rituels

| Rituel | Quand | Durée | Contenu |
|---|---|---|---|
| **Séance de travail commune** | 1 à 2 fois/semaine (dont le TP) | 2 h à 3 h | Ordre du jour fixé par le coordinateur, avec un **objectif de séance** écrit au début. |
| **Point asynchrone** | Tous les 2 jours, sur le canal d'équipe | 5 min | 3 lignes chacun : *fait / prochaine action / blocage*. |
| **Revue collective des PR** | En fin de semaine | 30 min | Chaque auteur explique sa PR aux 3 autres. |
| **Rétrospective** | Fin de phase | 15 min | Ce qui marche, ce qui bloque, ce qu'on change. |

**Format d'une séance** (modèle : `docs/comptes_rendus/TEMPLATE.md`) :
1. Tour de table : avancement et blocages (10 min) ;
2. Objectif de la séance, rappelé et écrit ;
3. Travail : discussion, puis décision, puis binômes ;
4. Les 15 dernières minutes : démo du tiré au sort, validation, prochaines actions avec un responsable et une date.

---

## 4. Calendrier prévisionnel

> ⚠️ **Date de la dernière séance de TP à confirmer** (décision D-006). Le calendrier ci-dessous suppose environ 5 semaines à partir du 17/11/2026 ; il sera recalé dès que la date est connue.

| Semaine | Dates (indicatives) | Phase | Étapes | Jalon |
|---|---|---|---|---|
| **S1** | 17/11 → 23/11 | P1 Cadrage | 1, 2 | **J1** : dataset validé par l'enseignant, dépôt GitHub public, environnement installé chez les 4 |
| **S2** | 24/11 → 30/11 | P2 Données | 3, 4, 5 | **J2** : tâche 1 du sujet terminée, `data/processed/` propre |
| **S3** | 01/12 → 07/12 | P3 Exploration | 6, 7, 8 | **J3** : 4 requêtes spécifiées et validées |
| **S4** | 08/12 → 14/12 | P4 Indicateurs | 9 → 13 | **J4** : 4 requêtes implémentées, évaluées et expliquées ; dataset externe intégré |
| **S5** | 15/12 → dernière séance | P5 Restitution | 14 | **J5** : notebook final, dashboard et slides déposés ; 4 démos blanches réalisées |

**Marge** : le dépôt sur DVLC est visé **48 h avant** la dernière séance.

Le suivi détaillé (fait / en cours / à faire / blocages / décisions en attente) se trouve dans [`suivi.md`](suivi.md).
