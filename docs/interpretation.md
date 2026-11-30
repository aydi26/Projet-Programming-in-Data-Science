# Interprétation des résultats (étape 13)

**Statut** : ✅ **validée en séance le 30/11** (D-035, CR séance 03). Proposée le 28/11 par Richard. La partie Q4 suit **HDBSCAN** (D-031, validée le même jour).

> Ce document rassemble ce que les 4 requêtes disent **ensemble**. Il sert de source à la conclusion du notebook final (`Richard_kuete_notebook.ipynb`) et au plan des slides. Chaque chiffre vient des tables versionnées de `data/final/` ou de `data/processed/`, mesuré le 28/11 ; aucun n'est arrondi au-delà de ce qu'indique la fiche de la requête.
>
> **Critère de fin de l'étape** (feuille de route) : chacun des 4 doit pouvoir présenter **chaque** résultat **et sa limite**.

## 1. Le fil rouge : le volume n'est pas la gravité

Les quatre requêtes aboutissent, par quatre méthodes différentes, au même constat :

> **Là où les accidents sont nombreux, ils sont rarement mortels ; là où ils sont mortels, ils sont rares.**

- **Q1** : Paris a le plus d'accidents par habitant (224 par an pour 100 000, moyenne nationale 79,7) mais seulement **0,77 %** d'accidents mortels ; les Landes, le Jura et la Dordogne en ont quatre à cinq fois moins par habitant (42 à 58), mais **15 à 15,7 %** de leurs accidents sont mortels. Sur les départements d'au moins 1 000 accidents, la corrélation de rang entre accidents par habitant et part d'accidents mortels est de **−0,67**.
- **Q2** : la règle la **moins** mortelle est « plein jour + en agglomération » (2,6 % de mortels, lift 0,46) ; les plus mortelles combinent **hors agglomération** et collision « autre » ou nuit sans éclairage (14 à 16 % de mortels, lift 2,5 à 2,8).
- **Q4** : plus une concentration d'accidents est compacte, moins ses accidents sont mortels. Les clusters HDBSCAN de moins de 2 km de rayon ont **1,58 %** d'accidents mortels, ceux de plus de 10 km **11,38 %**, pour une base de 5,64 %. Autour de Paris, 272 clusters réunissent 61 177 accidents, dont **0,99 %** sont mortels.
- **Q3** : le volume mensuel suit la saison (juin +15 %, février −17 % par rapport à un mois moyen), donc l'activité et le trafic, et non le danger de la route.

Le chiffre qui résume tout : **hors agglomération, il y a 36,7 % des accidents mais 66,6 % des accidents mortels** (10,4 % de mortels contre 3,0 % en agglomération, soit 3,4 fois plus).

*Pourquoi c'est logique* : en ville, on a beaucoup de collisions à faible vitesse ; sur route, moins d'accidents mais à vitesse élevée. La vitesse elle-même n'est pas dans nos items (fiche Q2 §9), mais elle explique de façon cohérente ce que l'on observe.

## 2. Les messages clés (proposés)

| # | Message | Preuve | Requête | Limite à dire en même temps |
|---|---|---|---|---|
| 1 | **Compter les accidents ne dit pas où l'on meurt.** Un classement par volume et un classement par gravité désignent des territoires opposés | Paris 224 accidents par an pour 100 000 hab. et 0,77 % mortels ; Landes 42 et 15,7 % ; corrélation −0,67 | Q1 (+ INSEE) | Population **résidente** : navetteurs et touristes gonflent le taux de Paris ; pas de trafic, donc pas de risque par kilomètre |
| 2 | **La route hors agglomération et la nuit concentrent la mortalité.** | Hors agglomération : 66,6 % des accidents mortels pour 36,7 % des accidents. Nuit (22h-05h) : 13,4 % des accidents, 9,45 % mortels contre 4,88 % à la pointe du soir. Nuit sans éclairage + hors agglomération : 14,5 % de mortels (lift 2,5) | Q1, Q2 | Une règle d'association est une **co-occurrence**, pas une cause ; la vitesse, absente des items, en est probablement le facteur sous-jacent |
| 3 | **Ces résultats sont stables dans le temps.** Ce n'est pas un effet de calendrier | Q1 : corrélation de rang 0,84 à 0,97 entre 2019-2022 et 2023-2025 ; Q2 : 74 règles sur 77 dans les deux périodes, top 5 dans le même ordre | Q1, Q2 | Deux périodes seulement ; 2020 (confinements) est dans la première |
| 4 | **2026 devrait ressembler à 2022-2025 : environ 54 800 accidents, avec un pic en juin.** | SARIMA : 54 814 accidents prévus (2022-2025 : 54 402 à 55 302 par an) ; juin 5 208, février 3 648. Il bat la prévision naïve en validation (MAE 230 contre 292) et en test 2025 (151 contre 166) | Q3 | Intervalle à 95 % trop large (couverture de 100 % sur 36 mois) ; pas de calendrier ni de météo ; suppose un contexte inchangé |
| 5 | **Plus les accidents sont concentrés, moins ils sont mortels.** *(D-031, validée le 30/11)* | HDBSCAN, 653 clusters, silhouette +0,52 : mortalité de 1,58 % pour les clusters de moins de 2 km de rayon, 4,83 % de 2 à 5 km, 7,56 % de 5 à 10 km, 11,38 % au-delà (Spearman 0,855 entre rayon et mortalité) | Q4 | Les 241 clusters au-dessus de la base sont des **zones étendues** (rayon médian 5,2 km), **pas des points noirs**. Le hors agglomération n'explique qu'une partie de l'écart. Un seul réglage calculé (40 à 70 min chacun) |

**Proposé pour les slides** : les messages 1, 2, 4 et 5 (D-031 validée le 30/11). Le message 3 est un argument de solidité, à garder pour les questions.

## 3. Ce que l'on peut recommander, et ce que l'on ne peut pas

Ce que les données soutiennent :
- **Distinguer deux cibles** de prévention : le **volume** (agglomérations, heures de pointe, juin et octobre), qui pèse sur les secours et les assurances ; la **gravité** (routes hors agglomération, nuit, routes sans éclairage), qui pèse sur le nombre de morts.
- **Programmer les contrôles selon la saison** : la prévision donne les mois chargés de 2026 avec un an d'avance.
- **Ne jamais classer un territoire sur un seul indicateur** : un tableau de bord de sécurité routière doit montrer le volume **et** la gravité, avec l'effectif.

Ce qu'elles ne permettent pas de dire :
- **Aucune cause** : ni « la nuit tue », ni « une chaussée sèche est dangereuse » (artefact « Chaussée=Normale », fiche Q2 §9). On observe des co-occurrences.
- **Aucun risque individuel** : sans trafic ni kilomètres parcourus, ni le nombre d'accidents ni leur part mortelle ne mesurent le risque d'un trajet.
- **Aucun « point noir » au sens routier** : Q4 décrit des concentrations d'accidents à un réglage donné, pas des tronçons dangereux.

## 4. Les limites communes aux 4 requêtes

À connaître par cœur : le jury les demandera.

| Limite | Effet sur nos résultats | Source |
|---|---|---|
| **Pas de données d'exposition** (trafic, kilomètres parcourus) | Un volume suit la population et le trafic ; on compare des proportions, pas des risques | `dataset.md` §7.7 |
| **Biais de déclaration** : seuls les accidents ayant donné lieu à un BAAC | Les accidents légers sans intervention des forces de l'ordre sont absents : le volume est sous-estimé, la part de mortels surestimée | `dataset.md` §7.9 |
| **Comportements non publiés** (alcool, stupéfiants, avis CADA) | Des facteurs majeurs de mortalité sont hors d'atteinte | `dataset.md` §7.8 |
| **2020, l'année des confinements** | Corrigée dans Q3 par 4 indicatrices ; incluse dans les cumuls de Q1, Q2 et Q4 | D-016, D-028 |
| **« Mortel » = au moins un tué dans l'accident** | Grain accident, pas usager : un accident à 3 tués compte comme un accident mortel | socle commun, D-011 |
| **Corrélation n'est pas causalité** | Vaut pour les 4 requêtes, et surtout pour les règles de Q2 | fiche Q2 §9 |

## 5. Croisement avec le dataset externe (bonus INSEE)

La population INSEE 2022 (100 départements, 67,8 millions d'habitants) est ce qui rend le message 1 possible : sans elle, Q1 se réduirait à « les départements peuplés ont plus d'accidents ». Rapporté à la population, le classement change, avec Paris, la Guyane et la petite couronne en tête, et la corrélation −0,67 entre accidents par habitant et gravité apparaît. **Limite** : c'est une population **résidente**, d'un seul millésime, et 7 territoires d'outre-mer (1,21 % des accidents) n'en ont pas (fiche Q1 §4, option B).

## 6. Première version du plan des slides (5 minutes)

Chaque membre présente une partie, mais **tous doivent pouvoir présenter toutes les parties** : l'enseignant peut interroger n'importe qui.

| # | Slide | Contenu | Durée | Proposé |
|---|---|---|---|---|
| 1 | Titre | Équipe (les 4 noms), dataset BAAC 2019-2025, la question générale | 15 s | Richard |
| 2 | Les données | 382 721 accidents, 4 tables, unité = l'accident ; deux pièges traités : grain de LIEUX (D-011) et rupture de format 2019 | 30 s | Richard |
| 3 | Q1 — Agrégation + INSEE | Carte ou classement : volume par habitant contre part de mortels ; message 1 | 45 s | Oussama |
| 4 | Q2 — Motifs fréquents | Les règles les plus et les moins mortelles, repère lift = 1 ; message 2 ; « co-occurrence, pas cause » | 45 s | Adrian |
| 5 | Q3 — Prévision | Série 2019-2025 et prévision 2026 avec intervalle ; SARIMA contre prévision naïve ; message 4 | 45 s | Richard |
| 6 | Q4 — Clustering spatial | Carte des clusters HDBSCAN colorés par mortalité ; message 5 ; pourquoi HDBSCAN plutôt que DBSCAN (cluster parisien de 95 493 accidents) | 45 s | Clément |
| 7 | Synthèse | Le fil rouge (36,7 % des accidents, 66,6 % des mortels hors agglomération), ce qu'on peut recommander et ce qu'on ne peut pas | 30 s | Les 4 |
| — | Démo | Dashboard : un filtre par onglet, puis l'export HTML | après les slides | tirage au sort |

Total : 4 min 15 s, ce qui laisse 45 s de marge.

## 7. Validé en séance le 30/11 (D-035)

1. **Le fil rouge** du §1 convient-il comme message central de la soutenance ? → ✅ **oui**.
2. **Les 5 messages** du §2 : lesquels garder pour les slides ? → ✅ **1, 2, 4 et 5** ; le 3 est gardé pour les questions.
3. **Les recommandations** du §3 : trop prudentes, ou au bon niveau ? → ✅ **au bon niveau**.
4. **La répartition des slides** du §6. → ✅ **retenue** ; chacun doit pouvoir présenter toutes les slides.
