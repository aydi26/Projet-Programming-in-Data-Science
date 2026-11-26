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

> 📅 **Date limite de rendu : mardi 08/12/2026** (D-006, tranchée le 26/11). Le chef d'équipe, Richard, dépose les livrables sur DVLC.
>
> 🔄 **Calendrier recalé le 26/11/2026 sur cette date.** L'ancien calendrier (21/11) plaçait la restitution du 08 au 14/12, puis une semaine de marge : il était en retard d'environ une semaine. Il reste **12 jours**, du 27/11 au 08/12 :
> - le **dépôt est visé le lundi 07/12**, ce qui garde une journée de marge ; le 08/12 ne sert qu'en secours ;
> - l'ancienne semaine de marge (S5) disparaît, et le **ML optionnel est abandonné**, sauf si la porte J5 est franchie en avance (`repartition.md` §5.3 : on réduit le périmètre plutôt que de repousser le gel) ;
> - les dates comptent les week-ends : le coordinateur les ajuste selon les disponibilités d'alternance de chacun, **sans déplacer les portes J4, J5 et le dépôt**.

| Semaine | Dates | Phase | Étapes | Jalon | État |
|---|---|---|---|---|---|
| **S1** | 17/11 → 23/11 | P1 + P2 + début P3 | 1 → 6 | **J1** + **J2** : dataset validé, données propres dans `data/processed/`, EDA faite | ✅ (sauf D-005) |
| **S2** | 24/11 → 30/11 | Fin P3 + P4 | 7 → 11 | **J3** le 26/11 : règles validées, fiches Q1 à Q3 ✅ ; Q1, Q2 et Q3 faites. Reste **Q4** et le **dashboard dans `main`** | 🟡 en cours |
| **S3** | 01/12 → 02/12 | Fin P4 | 11 → 13 | **J4** le **mercredi 02/12 au soir** : Q4 faite et évaluée, chaque indicateur expliqué, présentations croisées ; 🔒 **gel du code** | ⚪ |
| **S4** | 03/12 → 06/12 | P5 Restitution | 14 | **J5** le **dimanche 06/12** : dashboard final et son export HTML, notebook final, slides, README ; test « machine neuve » et 4 démos blanches | ⚪ |
| **Rendu** | 07/12 → 08/12 | Dépôt | — | 📦 **Dépôt DVLC le lundi 07/12** ; mardi 08/12 = date limite, en secours seulement | ⚪ |

Le détail jour par jour, avec qui fait quoi, se trouve dans [`repartition.md`](repartition.md) §5.2.

Le suivi détaillé (fait / en cours / à faire / blocages / décisions en attente) se trouve dans [`suivi.md`](suivi.md).
