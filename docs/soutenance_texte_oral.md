# Soutenance BAAC — texte oral par membre

7 décembre 2026 · Richard Kuete

## Mode d'emploi

La présentation dure 4 min 15 s pour 5 min autorisées : chacun présente sa slide en 45 s, dit toujours son chiffre clé et sa limite, puis passe la parole par la phrase de transition. Les textes ci-dessous se disent à voix haute ; à l'oral, on peut reformuler, mais on garde les chiffres exacts.

| Slide | Contenu | Qui | Durée |
| --- | --- | --- | --- |
| 1 | Titre, équipe, question | Richard | 15 s |
| 2 | Les données | Richard | 30 s |
| 3 | Q1 : agrégation + INSEE | Oussama | 45 s |
| 4 | Q2 : motifs fréquents | Adrian | 45 s |
| 5 | Q3 : prévision | Richard | 45 s |
| 6 | Q4 : clustering spatial | Clément | 45 s |
| 7 | Synthèse | les 4, une phrase chacun | 30 s |
| 8 | Démo, puis questions | tiré au sort | après les slides |

Règles communes :

- **Chaque chiffre avec sa limite.** C'est le critère de l'étape 13 : le jury peut interroger n'importe qui sur n'importe quelle slide, donc chacun lit aussi les sections des autres.
- **On regarde le jury, pas l'écran.** La slide montre les chiffres ; l'oral dit ce qu'ils signifient.
- **Les mots à éviter** : « cause », « dangereux », « point noir », « risque » (sans trafic, on mesure des proportions, pas des risques).
- **Répétition** : deux passages chronométrés à quatre avant la soutenance ; si l'on dépasse 45 s, couper les phrases entre crochets.

## Richard — slides 1, 2 et 5

Richard ouvre, pose les données et présente la prévision (Q3) : 1 min 30 au total.

### Slide 1 — Titre (15 s)

> « Bonjour. Nous sommes Clément Samson, Adrian Verdes, Oussama Khadraoui et moi-même, Richard Kuete. Nous avons analysé les bases BAAC : tous les accidents corporels de la route déclarés en France de 2019 à 2025. Notre question : là où les accidents sont les plus nombreux, sont-ils aussi les plus graves ? »

### Slide 2 — Les données (30 s)

> « Cela représente 382 721 accidents, 653 712 véhicules et 871 534 personnes. Notre unité de compte est l'accident, et 5,75 % des accidents sont mortels : au moins un décès dans les 30 jours. Avant d'analyser, nous avons traité trois pièges. Depuis 2023, la table des lieux compte parfois plusieurs lignes par accident : sans la réduire, on verrait une fausse hausse de 29 %. Les valeurs manquantes sont codées "-1" : un simple isna() annonce zéro manquant. [Et 12 coordonnées GPS suspectes sont exclues des cartes.] »
>
> Transition : « Oussama va vous montrer ce que donne un comptage par département. »

### Slide 5 — Q3, prévision (45 s)

> « Combien d'accidents attendre en 2026 ? Nous avons construit la série mensuelle, 84 mois, en neutralisant les quatre mois de confinement de 2020 par des variables indicatrices. Le modèle est un SARIMA, choisi par le critère AIC parmi les modèles valides. Pour l'évaluer honnêtement, chaque année est prévue avec les seules années précédentes, et 2025 n'a jamais servi à choisir le modèle. Il bat la prévision naïve "même mois l'an dernier" : 151 accidents d'erreur moyenne par mois en 2025, contre 166. Prévision : 54 814 accidents en 2026, dans la fourchette de 2022-2025, avec un pic en juin et un creux en février. Limite : notre intervalle à 95 % est trop large, tous les mois testés y tombent ; il est prudent, mais peu précis. »
>
> Transition : « Clément passe maintenant à la dimension spatiale. »

### Chiffres de réserve

- 1,71 véhicule et 2,28 personnes par accident en moyenne.
- Le périmètre commence en 2019 parce que la notice BAAC change de codes cette année-là ; `id_usager`, absent en 2019-2020, a été reconstruit.
- Modèle : SARIMA(0,0,1)(1,1,0) de période 12. La différence saisonnière est fixée par les tests ADF et KPSS sur 2019-2024 ; « valide » veut dire convergé, pas à la frontière, et des résidus sans autocorrélation (test de Ljung-Box).
- Validation glissante 2023-2024 : MAE 230 contre 292 pour la prévision naïve. Test 2025 : 151 contre 166.
- Juin : 5 208 accidents prévus ; février : 3 648. L'intervalle couvre 36 mois testés sur 36 : il surestime l'incertitude plutôt qu'il ne la sous-estime.

## Oussama — slide 3, Q1 agrégation (45 s)

Oussama montre que le volume et la gravité désignent des départements opposés, grâce au jeu de données externe INSEE.

> « Première requête : une agrégation. Nous comptons les accidents par département et nous les rapportons à la population INSEE 2022, notre jeu de données externe. Sur le graphique, à droite, les départements où il y a le plus d'accidents par habitant ; en haut, ceux où les accidents sont les plus mortels. Les deux vont en sens inverse. Paris détient le record : 224 accidents par an pour 100 000 habitants, mais seulement 0,77 % de mortels. Les Landes en ont cinq fois moins, 42, mais 15,7 % de mortels. Sur les départements d'au moins 1 000 accidents, la corrélation de rang vaut moins 0,67. Compter les accidents ne dit donc pas où l'on meurt. Limite : c'est une population résidente, gonflée à Paris par les navetteurs et les touristes, et sans données de trafic, on ne mesure pas un risque par kilomètre. »
>
> Transition : « Adrian va chercher quelles circonstances accompagnent les accidents mortels. »

### Chiffres de réserve

- Moyenne nationale : 79,7 accidents par an pour 100 000 habitants. Le Jura et la Dordogne sont proches des Landes : 42 à 58 accidents, 15 à 15,7 % de mortels.
- La corrélation de **rang** (Spearman) compare des classements : elle résiste aux valeurs extrêmes comme Paris. Le seuil de 1 000 accidents évite qu'un petit territoire au taux instable pèse autant qu'un grand.
- 7 territoires d'outre-mer (Mayotte et collectivités, 4 635 accidents, 1,21 %) n'ont pas de population INSEE : ils restent dans les classements en volume et en gravité, sans taux par habitant (D-032, option B).
- Le résultat est stable : corrélation de rang de 0,84 à 0,97 entre 2019-2022 et 2023-2025.
- La nuit (22 h-5 h) concentre 13,4 % des accidents, mais 9,45 % d'entre eux sont mortels, contre 4,88 % à la pointe du soir.

## Adrian — slide 4, Q2 motifs fréquents (45 s)

Adrian montre que la mortalité se concentre hors agglomération, et rappelle qu'une règle n'est pas une cause.

> « Deuxième requête : les motifs fréquents. Chaque accident devient un panier de circonstances : luminosité, météo, zone, route, chaussée, collision, tranche horaire, week-end. L'algorithme FP-Growth cherche les combinaisons fréquentes, et nous gardons les règles qui mènent à "accident mortel", classées par lift. Le lift dit combien de fois une règle multiplie la part moyenne de mortels. [Piège évité : avec un support de 5 %, on n'obtient aucune règle, car seuls 5,75 % des accidents sont mortels ; à 1 %, chaque règle repose encore sur au moins 3 827 accidents mortels.] La règle la plus mortelle est hors agglomération : lift de 2,83, soit 16,3 % de mortels. La moins mortelle, plein jour en agglomération : lift de 0,46. Limite : une règle est une co-occurrence, pas une cause. La vitesse, absente des données, explique sans doute "hors agglomération". »
>
> Transition : « Richard va maintenant regarder l'évolution dans le temps. »

### Chiffres de réserve

- 382 721 transactions, 47 items en 8 familles ; 77 règles vers « accident mortel » au support de 0,01 (D-027).
- **Support** = part des accidents qui contiennent la combinaison ; **confiance** = part de mortels parmi les accidents de la règle ; **lift** = confiance ÷ part moyenne de mortels (5,75 %). Lift 1 = aucun lien.
- FP-Growth et Apriori donnent les mêmes ensembles fréquents (un test le vérifie) ; FP-Growth est plus rapide car il ne génère pas tous les candidats.
- Artefact connu : « chaussée normale » apparaît dans des règles mortelles parce que la plupart des accidents ont lieu sur chaussée normale (exposition), pas parce qu'une chaussée sèche tue.
- La vitesse maximale autorisée n'a pas été ajoutée aux items (D-033) : il aurait fallu tout relancer avant le gel du code. C'est un prolongement possible.
- Stabilité : 74 règles sur 77 se retrouvent en 2019-2022 et en 2023-2025, et les 5 premières dans le même ordre.

## Clément — slide 6, Q4 clustering spatial (45 s)

Clément montre que plus les accidents sont concentrés, moins ils sont mortels, et explique pourquoi HDBSCAN a remplacé DBSCAN.

> « Quatrième requête : le clustering spatial. Nous regroupons les accidents de métropole selon leurs coordonnées GPS, avec la distance haversine, qui tient compte de la courbure de la Terre. Nous avons d'abord essayé DBSCAN, qui impose un rayon unique : toute l'agglomération parisienne formait un seul cluster de 95 493 accidents, avec une silhouette négative. HDBSCAN adapte la densité à chaque zone : 653 clusters, silhouette de 0,52. Sur la carte, les gros clusters urbains sont pâles, les petits clusters ruraux sont foncés. En mesurant l'étendue de chaque cluster, la part de mortels passe de 1,58 % sous 2 km de rayon à 11,38 % au-delà de 10 km. Limite : un cluster mortel est une zone étendue, d'environ 5 km de rayon, pas un carrefour dangereux. »
>
> Transition : « Pour conclure, voici ce que les quatre requêtes disent ensemble. »

### Chiffres de réserve

- 361 589 accidents de métropole aux coordonnées fiables ; `min_cluster_size` = 100 accidents, `min_samples` = 5 ; 33 % des accidents classés en bruit (hors cluster). Paramètres validés en séance le 30/11 (D-031).
- **Silhouette** : de −1 à 1, elle compare la distance d'un point à son cluster et au cluster voisin. Repère : avec des étiquettes tirées au hasard, on obtient −0,83. DBSCAN donnait −0,08.
- Étendue (rayon médian) : 1,58 % de mortels sous 2 km, 4,83 % de 2 à 5 km, 7,56 % de 5 à 10 km, 11,38 % au-delà. Corrélation de rang entre rayon et mortalité : 0,86.
- Le hors agglomération n'explique qu'une partie : les clusters de 2 à 5 km sont aussi urbains que les plus compacts (26,5 % hors agglomération contre 28,1 %), mais trois fois plus mortels.
- Autour de Paris : 272 clusters, 61 177 accidents, 0,99 % de mortels.
- HDBSCAN demande environ 40 min de calcul ; les étiquettes sont mises en cache, et le cache n'est relu que si les données, les paramètres et la version de scikit-learn sont identiques.

## Synthèse à quatre — slide 7 (30 s)

Chacun dit une phrase, dans cet ordre, sans pause entre les voix.

1. **Richard** : « Quatre méthodes, un même constat : là où les accidents sont nombreux, ils sont rarement mortels ; là où ils sont mortels, ils sont rares. »
2. **Oussama** : « Hors agglomération, on compte 36,7 % des accidents, mais 66,6 % des accidents mortels : 10,4 % de mortels, contre 3 % en ville. »
3. **Adrian** : « Les données soutiennent donc deux cibles de prévention distinctes, le volume en ville et la gravité sur route, et des contrôles planifiés selon la saison prévue pour 2026. »
4. **Clément** : « Elles ne permettent pas de dire de cause, ni de risque individuel faute de trafic, ni de point noir. Merci ; place à la démonstration. »

Explication à garder pour les questions : en ville, beaucoup de chocs à faible vitesse ; sur route, moins d'accidents, mais plus rapides. Elle est cohérente avec tous nos résultats, mais la vitesse n'est pas mesurée dans nos données.

## Démo du dashboard — pour le membre tiré au sort

La démo montre un filtre par onglet puis l'export hors ligne, en 2 à 3 minutes ; chacun doit savoir la faire.

**Avant la soutenance**, sur l'ordinateur qui projette : activer l'environnement aux versions figées, lancer `python dashboard/app.py`, ouvrir `127.0.0.1:8050` et laisser l'onglet ouvert. Garder aussi `deliverables/Richard_kuete_dashboard.html` ouvert dans un second onglet : c'est le plan B si le serveur ne démarre pas.

1. **Vue d'ensemble** : « Le bandeau rappelle notre fil rouge, et chaque carte donne le chiffre clé d'une requête. »
2. **Q1** : passer l'indicateur à « accidents par an pour 100 000 habitants ». « Rapporté à la population, Paris passe en tête. »
3. **Q2** : filtrer la famille « Luminosité ». « Les règles de nuit sans éclairage sont parmi les plus mortelles. »
4. **Q3** : afficher les 3 dernières années. « La prévision 2026 prolonge le rythme saisonnier, avec son intervalle. »
5. **Q4** : monter le seuil d'affichage des clusters. « Les plus gros clusters, urbains, sont les moins mortels. »
6. **Export** : ouvrir `Richard_kuete_dashboard.html`. « Le même dashboard fonctionne hors ligne, sans serveur : c'est notre preuve de fonctionnement. »

Puis : « Merci. Avez-vous des questions ? »

## Questions probables du jury

N'importe qui peut être interrogé sur n'importe quelle requête : chaque réponse tient en deux phrases, avec un chiffre.

| Question | Réponse courte |
| --- | --- |
| Pourquoi l'accident comme unité, et pas la personne ? | Une ligne par accident évite de compter deux fois un accident à plusieurs victimes. « Mortel » veut dire au moins un tué dans l'accident : un accident à trois tués compte une fois. |
| Pourquoi commencer en 2019 ? | La notice BAAC change ses codes en 2019 : avant, les variables ne se comparent plus. Sept années suffisent pour une série de 84 mois. |
| Comment traitez-vous les valeurs manquantes ? | Elles sont souvent codées « -1 » ou « #ERREUR » : on les convertit en vrais vides avant de compter. On ne remplace aucune valeur, on signale les effectifs. |
| Quel est votre jeu de données externe ? | Les populations INSEE 2022 par département (100 départements). Sans elles, Q1 dirait seulement que les départements peuplés ont plus d'accidents. |
| Avez-vous mesuré un risque ? | Non : sans trafic ni kilomètres parcourus, on compare des proportions. C'est la première limite commune aux quatre requêtes. |
| Quelles autres limites ? | Seuls les accidents déclarés par les forces de l'ordre sont présents ; l'alcool et les stupéfiants ne sont pas publiés ; 2020 est atypique (corrigé dans Q3 seulement). |
| Q1 : pourquoi une corrélation de rang ? | Elle compare des classements et résiste aux valeurs extrêmes comme Paris. −0,67 sur les départements d'au moins 1 000 accidents. |
| Q2 : lift ou confiance ? | La confiance dépend de la part de base (5,75 %) ; le lift la divise par cette base, donc dit si la règle fait mieux que le hasard. Lift 1 = aucun lien. |
| Q2 : pourquoi un support si bas ? | À 5 %, aucune règle vers « mortel » n'existe, car seuls 5,75 % des accidents le sont. À 1 %, chaque règle repose sur au moins 3 827 accidents mortels. |
| Q2 : la nuit tue-t-elle ? | On ne peut pas le dire : une règle est une co-occurrence. La vitesse, absente des données, est l'explication la plus probable. |
| Q3 : pourquoi SARIMA ? | La série a une saisonnalité annuelle forte ; SARIMA la modélise et accepte les indicatrices de confinement. Il bat la prévision naïve en validation (230 contre 292) et en test (151 contre 166). |
| Q3 : comment avez-vous évité le surapprentissage ? | Le modèle est choisi sur 2019-2024 seulement ; 2025 sert uniquement de test final. Chaque année est prévue avec les années précédentes. |
| Q4 : pourquoi pas k-means ? | Il faudrait fixer le nombre de clusters et il ferait des groupes ronds ; HDBSCAN trouve seul les zones denses et met le reste en bruit. |
| Q4 : un cluster mortel est-il un point noir ? | Non : les clusters les plus mortels sont des zones de 5 km de rayon médian. Un point noir se définit sur un tronçon de route. |
| Comment garantir la reproductibilité ? | Versions figées dans `requirements.txt`, 218 tests rejoués à chaque PR, et des tables `data/final/` recalculées à l'octet près. |
| Pourquoi le notebook est-il généré ? | Il est assemblé depuis `src/` par un script qui refuse une fonction sans en-tête, un nom défini deux fois ou une fonction jamais appelée par le main. Le code n'existe qu'à un seul endroit. |
