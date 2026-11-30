# Journal des décisions

> Toute décision qui structure le projet est notée ici : **contexte, options, choix, raison**. Une décision n'est « Validée » que si les 4 membres l'ont discutée. On ne supprime jamais une entrée : si on change d'avis, on ajoute une nouvelle décision qui remplace l'ancienne.

| ID | Sujet | Statut | Date |
|---|---|---|---|
| D-001 | Choix du dataset : **BAAC / ONISR** | ✅ Validée par l'enseignant | 18/11/2026 |
| D-002 | Périmètre temporel : **2019-2025** | ✅ Validée | 18/11/2026 |
| D-003 | Périmètre géographique | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-004 | Organisation du code (`src/` + notebook final assemblé) | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-005 | Version de Python commune | ✅ Close : jeu de versions figé, 14/14 chez les 4 membres (Python 3.12.2 à 3.14.8) | 30/11/2026 |
| D-006 | Date limite et chef d'équipe : **Richard**, rendu le **08/12/2026** | ✅ Tranchée en séance (CR séance 02) | 26/11/2026 |
| D-007 | Outil de dashboard : Dash | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-008 | Pas de PostgreSQL ni de Git LFS | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-009 | Valeurs manquantes : interprétation des codes | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-010 | Normalisation de `dep`, `mois` et des identifiants | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-011 | **Grain de la table LIEUX** | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-012 | Véhicules sans usager | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-013 | Critères de vraisemblance : `vma`, `larrout`, `an_nais` | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-014 | Coordonnées suspectes : signaler sans corriger | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-015 | Doublons | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-016 | Année 2020 (COVID) : conserver et documenter | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-017 | Colonnes écartées de `data/processed/` | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-018 | Gravité non renseignée : `est_tue` vaut `False` | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-019 | Piétons exclus des taux par catégorie de véhicule | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-020 | Tranches d'âge : celles du notebook 04 | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-021 | Tranches horaires : 5 régimes lus dans les données | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-022 | Week-end = samedi et dimanche, vendredi exclu | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-023 | Regroupement des 32 codes `catv` en 9 familles | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-024 | Tables enrichies dans `data/processed/`, pas `data/final/` | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-025 | Q2 : 8 familles de circonstances mises en items | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-026 | Q2 : règles **vers** la mortalité, classées par lift | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-027 | Q2 : seuil de support à 0,01 | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-028 | Q3 : série France entière, accidents seuls, 2020 par indicatrices (option C) | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-029 | Q3 : SARIMA(0,0,1)(1,1,0)₁₂, choisi par AIC parmi les modèles valides | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-030 | Q3 : SARIMA retenu contre la prévision naïve ; intervalle prudent | ✅ Validée en séance (CR séance 02) | 26/11/2026 |
| D-031 | Q4 : HDBSCAN au lieu de DBSCAN | ✅ Validée en séance (CR séance 03) | 30/11/2026 |
| D-032 | Fiche Q1 validée : option B pour les 7 territoires sans population, population 2022 | ✅ Validée en séance (CR séance 03) | 30/11/2026 |
| D-033 | Fiche Q2 validée : vitesse (`vma`) non ajoutée aux items, seuils reportés dans `config.yaml` | ✅ Validée en séance (CR séance 03) | 30/11/2026 |
| D-034 | Fiche Q4 validée : silhouette comparée aux étiquettes permutées, centroïde sphérique | ✅ Validée en séance (CR séance 03) | 30/11/2026 |
| D-035 | Interprétation et plan de la soutenance validés | ✅ Validée en séance (CR séance 03) | 30/11/2026 |

---

### D-001 — Choix du dataset
- **Contexte** : le sujet exige un dataset multidimensionnel (temporel, spatial, analytique), **validé par l'enseignant**.
- **Choix proposé** : BAAC — Bases de données annuelles des accidents corporels de la circulation routière (ONISR, data.gouv.fr).
- **Raisons** : source officielle et ouverte ; les 3 dimensions sont présentes et riches ; les variables catégorielles conviennent à la fouille de motifs ; la série mensuelle se prête à la prévision ; le GPS permet le clustering spatial ; une jointure facile avec l'INSEE donne accès au bonus.
- ✅ **Validé par l'enseignant le 18/11/2026.** Le dataset BAAC est retenu pour le projet.
- **Conséquence** : l'étape 3 (exploration initiale, 🎯 tâche 1 du sujet) est débloquée. Le dernier prérequis de la **porte J1** qui reste est l'installation de l'environnement chez les 4 membres (cf. D-005).

### D-002 — Périmètre temporel
- **Options** :
  - A) **2019-2025** (7 ans, 84 mois) ;
  - B) 2005-2025 (21 ans) avec harmonisation ;
  - C) une seule année.
- **Choix proposé** : **A**.
- **Raisons** : la refonte de 2019 rend les années 2019+ homogènes (même séparateur, mêmes variables, GPS décimal, `vma`, `motor`, `id_vehicule`). On évite aussi la rupture « blessé hospitalisé » de 2018. 84 mois suffisent pour un SARIMA saisonnier. L'option B multiplie les risques d'erreur d'harmonisation pour un gain limité. C est trop court pour la prévision.
- **Point de vigilance** : 2020 (COVID) est dans la période. Il faudra le traiter et le documenter.
- **Option D ajoutée le 17/11 (question de l'équipe : « peut-on mapper 2005-2018 au format 2019+ ? »)** : un **périmètre hybride**.
  - **2005-2025** pour la **série temporelle** (Q3), avec une harmonisation limitée aux quelques variables nécessaires : date, département, gravité « tué ». Le coût est faible et le gain fort (252 mois).
  - **2019-2025** pour les motifs fréquents, le clustering spatial et l'EDA détaillée. Ces analyses ont besoin de variables homogènes et d'un GPS complet, qui ne couvre que 4 à 63 % des accidents avant 2018.
  - Étude complète : `dataset.md` §8.
- ✅ **Décision du 18/11/2026 : option A, 2019-2025 pour toutes les analyses.** L'option D (hybride) n'est pas retenue.
  - **Ce qui est gagné** : un seul format de fichier (`;`, UTF-8, mêmes colonnes ; les 28 en-têtes ont été vérifiés le 18/11), aucune harmonisation risquée, et la rupture « blessé hospitalisé » de 2018 reste hors périmètre.
  - **Ce qui est perdu** : la série temporelle compte 84 mois au lieu de 252. C'est suffisant pour un SARIMA à saisonnalité annuelle (7 cycles complets), mais l'année 2020 (COVID) pèse davantage. Elle devra être traitée explicitement dans Q3 (variable indicatrice ou exclusion documentée).
  - **Conséquences appliquées** : `config.yaml` contient les 28 URLs (environ 223 Mo) et un format CSV unique ; `dataset.md` §8 est conservé comme étude archivée.
  - **Point restant** : `id_usager` est absent en 2019 et 2020 (vérifié le 18/11) et n'existe qu'à partir de 2021. Pour ces deux années, l'identifiant d'un usager devra être fabriqué dans `data_cleaning.py`.

### D-003 — Périmètre géographique
- **Options** : A) France métropolitaine ; B) France entière (DOM et COM compris).
- **Choix proposé** : **A** pour la carte et le clustering, avec une mention des DOM dans l'exploration.
- **Raisons** : environ 6 % des accidents de 2025 sont hors métropole, sur des territoires très éloignés. Ils écraseraient l'échelle des cartes et fausseraient les distances. Les DOM et COM ont aussi des contextes routiers différents.

### D-004 — Organisation du code
- **Contexte** : le livrable est un **notebook unique** dont les fonctions doivent être visibles (cf. `architecture.md` §3).
- **Choix proposé** : `src/` comme source de vérité pendant le développement, puis assemblage du notebook final à l'étape 14.
- **Alternative** : tout écrire directement dans un seul notebook (plus simple, mais source de conflits Git à 4).

### D-005 — Version de Python
- **Règle initiale** : constater la version installée chez chacun → choisir la plus ancienne version commune ≥ 3.11.
- **Mesures du 17/11/2026, re-vérifiées le 18/11/2026** après la validation de D-002 (étape 2, pilote Adrian, copilote Oussama) :

  | Membre | Version de Python | Tests d'environnement |
  |---|---|---|
  | Adrian | **3.13.16** (Windows 11) | ✅ 14/14 |
  | Richard | **3.14.1** (Windows 11, venv installé depuis `requirements.txt`, `pip check` sans conflit) | ✅ 14/14 le 26/11/2026 |
  | Clément | **3.12.2** | ✅ 14/14, relevé le 30/11/2026 |
  | Oussama | **3.14.8** (Windows 10, `.venv` installé depuis `requirements.txt`, `pip check` sans conflit) | ✅ 14/14 le 21/11/2026, revalidé le 25/11/2026 avec les pins `numexpr==2.14.2` et `bottleneck==1.6.1` — *relevé par Oussama sur sa branche (`ab5503f`, `c22f518`), reporté ici le 26/11 ; son `requirements.txt` est identique à celui de `main`* |

- **Jeu de versions figé** : `requirements.txt` contient désormais 15 versions en `==`, résolues ensemble et vérifiées par les 14 tests de `tests/test_environment.py` (lecture BAAC 2019+, Parquet, Apriori, SARIMAX, DBSCAN haversine, Dash, config, et import des modules de `src/`).
- ⚠️ **Le plancher réel est Python 3.12, pas 3.11** : `numpy 2.5.5` déclare `Requires-Python >= 3.12`. La règle initiale « ≥ 3.11 » est donc inapplicable en l'état.
  - **Option A** : tout le monde passe à **3.12 ou plus** → on garde le jeu de versions tel qu'il est testé. *Recommandée.*
  - **Option B** : si un membre est bloqué en 3.11, il faut abaisser `numpy` (et probablement `pandas`, qui en dépend), puis **refaire tourner les tests** et re-figer.
- ⚠️ **Piège Windows constaté le 26/11 (Richard)** : un `.venv` créé **dans** le dépôt échoue dès l'installation de pip si le chemin du dossier est long (189 caractères ici) et que les chemins longs sont désactivés (`LongPathsEnabled = 0`) : certains fichiers de pip et de plotly dépassent la limite de 260 caractères. Solution sans droits administrateur : créer le venv à un chemin court **hors du dépôt** (ex. `%USERPROFILE%\.venvs\baac`) et le sélectionner comme interpréteur dans VS Code.
- ✅ **Close le 30/11/2026** : les quatre membres passent les 14 vérifications avec le jeu de versions figé. **Option A** de fait : tout le monde est en Python 3.12 ou plus (de 3.12.2 chez Clément à 3.14.8 chez Oussama), le plancher imposé par `numpy 2.5.5`. Il n'y a pas de version unique de Python : le jeu de bibliothèques figé suffit à reproduire les résultats, et les notebooks 07 et final s'exécutent dans cet environnement.
- **Deux problèmes rencontrés et traités** (détail en commentaire dans `requirements.txt` et dans la section « Problèmes connus » du README) :
  1. **Pré-release involontaire** : `formulaic` (dépendance de `statsmodels`) déclare `wrapt>=1.17.0rc1` pour Python ≥ 3.13. Cette borne étant une pré-release, PEP 440 autorise pip à installer des pré-releases : on obtenait `wrapt 2.6.0.dev1`, une version de développement, dans un environnement censé être reproductible. ➡️ `wrapt==2.5.2` est figé explicitement.
  2. **Limite Windows des chemins (260 caractères)** : le fichier le plus profond installé par JupyterLab fait 155 caractères ; avec le dossier de projet actuel (94 caractères), un `.venv` dans le projet atteint **256 caractères, soit 4 de marge**. ➡️ Un membre dont le chemin est un peu plus long **ne pourra pas installer** sans activer `LongPathsEnabled` ou cloner plus près de la racine. À vérifier chez chacun.
- **Conséquence pour Q4 et le dashboard** (à signaler à Clément et Oussama) : `plotly 7.1.0` a **supprimé** `px.scatter_mapbox`. Les cartes doivent utiliser `px.scatter_map()` / `px.density_map()`.

### D-006 — Date limite et chef d'équipe
- ✅ **Tranchée le 26/11/2026** (compte rendu de la séance 02) : **chef d'équipe : Richard** ; **date limite de rendu : 08/12/2026**. Le calendrier, construit sur une restitution du 08 au 14/12, est à recaler en conséquence.
- Le **nom du chef** sert à nommer les livrables, et c'est lui qui les dépose sur DVLC. Préfixe fixé par Richard le 26/11 : **`Richard_kuete`** → `Richard_kuete_notebook.ipynb`, `Richard_kuete_slides.pdf`, `Richard_kuete_dashboard.html`.
- Il faut connaître la date de la dernière séance de TP pour recaler le calendrier.

### D-007 — Dashboard : Dash
- **Raisons** : outil cité par le sujet ; il peut être lancé depuis le `main` du notebook, comme l'exige le sujet ; il réutilise les graphiques Plotly. Streamlit et Power BI ont été écartés (cf. `stack_technique.md`).

### D-008 — Pas de PostgreSQL ni de Git LFS
- **Raisons** : le volume est gérable par pandas ; on évite l'installation d'un serveur sur 4 machines ; les données brutes sont re-téléchargeables (cf. `stack_technique.md`).


---

> **Décisions D-009 à D-017 — préparation de l'étape 5 (nettoyage).**
> Elles reprennent une à une les **9 propositions** du §11 du notebook 02 (Clément), qui précisait : « *Statut : propositions non validées. Les décisions retenues devront être consignées dans `docs/decisions.md` avant l'étape 5.* »
> Chaque entrée ci-dessous ajoute les **mesures** qui manquaient et une **recommandation chiffrée**, pour que la séance du 26/11 n'ait plus qu'à trancher. Consigné par le scribe de S1 (Adrian).
> ⚠️ `src/data_cleaning.py` implémente ces recommandations sous forme de **paramètres regroupés en tête de fichier** : retenir une autre option ne demande que de changer une valeur, pas de réécrire le module.

### D-009 — Valeurs manquantes : interprétation des codes
- **Contexte** : le jeu de données utilise plusieurs codes pour « non renseigné » (`-1`, `" -1"`, `"N/A"`, `""`, `"."`), et la concaténation des années crée en plus de vrais `NaN` (`id_usager`, absent en 2019-2020).
- **Mesure** : 0,17 % de cellules non renseignées dans CARACTÉRISTIQUES, 20,34 % dans LIEUX, 9,07 % dans VÉHICULES, 21,98 % dans USAGERS (notebook 01 §6).
- **Choix proposé** : appliquer les codes de `config.yaml` **et** `isna()`, sans jamais convertir `0` globalement — `0` est une modalité réelle pour `vosp`, `infra`, `obs` et `obsm`.
- **Pourquoi** : `isna()` seul annonce zéro manquant dans 3 tables sur 4 ; les codes seuls passent à côté des 238 272 `NaN` d'`id_usager`.
- **Complément chiffré du 25/11** (relecture d'`en_nombre()` par Adrian, action du 26/11). Trois écritures de LIEUX ne figurent pas dans `missing_values` et sont pourtant des non-renseignés déguisés. `en_nombre()` les rend bien manquantes, mais **par `errors="coerce"`**, c'est-à-dire en échouant à les lire plutôt qu'en les reconnaissant :

  | Écriture | Colonne | Occurrences | Ce que c'est |
  |---|---|---|---|
  | `(1)` | `pr` | **54 073** | `-1` au format comptable d'Excel (parenthèses = négatif) |
  | `(1)` | `pr1` | **54 819** | idem |
  | `#VALEURMULTI` | `nbv` | 128 | erreur de formule Excel |
  | `#ERREUR` | `nbv` | 1 | erreur de formule Excel |

  Vérifié : ce sont les **seules** valeurs illisibles de ces trois colonnes, il n'y a pas d'autre surprise. Le volume n'est pas marginal — 54 073 sur 430 628 lignes, soit **12,6 %** de `pr`.
- **À trancher** : ajouter `"(1)"`, `"#VALEURMULTI"` et `"#ERREUR"` à `missing_values` de `config.yaml`. Le résultat chiffré ne changerait pas, mais le comptage des non-renseignés deviendrait exact (ces 54 073 valeurs sont aujourd'hui comptées comme « renseignées puis illisibles ») et le module cesserait de dépendre d'un échec de conversion pour obtenir le bon résultat. Attention : `(1)` signifie `-1` **ici**, où `-1` est un code manquant ; ce n'est pas vrai de toute colonne.

### D-010 — Normalisation de `dep`, `mois` et des identifiants
- **Mesures** : `dep` s'écrit sans zéro de tête en 2019 et avec de 2020 à 2025, d'où **116 modalités** au lieu d'une centaine et 9 départements en double. `mois` a le même défaut à partir de 2021, d'où 21 modalités pour 12 mois. **Tous** les identifiants contiennent une espace insécable `U+00A0` : 653 712 valeurs pour `vehicules.id_vehicule`, 871 534 pour `usagers.id_vehicule`, 633 262 pour `usagers.id_usager`.
- **Choix proposé** :
  - `dep` : compléter à 2 caractères si la valeur est numérique et plus courte ; **laisser intacts** `2A`, `2B` et les codes à 3 chiffres (971 à 988) ;
  - `jour`, `mois`, `an` : convertir en entiers, ce qui fait disparaître le zéro de tête de lui-même ;
  - identifiants : retirer **tous** les caractères blancs avant toute jointure.
- **Pourquoi** : sans cela un `groupby("dep")` compte l'Ain deux fois, et la jointure avec la population INSEE (bonus +1 point) échoue **silencieusement** sur 9 départements.

### D-011 — Grain de la table LIEUX ⚠️ *le point le plus structurant*
- **Mesure** : 430 628 lignes pour 382 721 accidents. Exactement 1 ligne par accident de 2019 à 2022, puis **environ 1,29 à partir de 2023** (une ligne par voie aux intersections). **Aucune ligne strictement identique** : ce ne sont pas des doublons.
- **Options** :
  - **A) première voie par accident**, en conservant le nombre de voies dans une colonne `nb_voies_accident` ;
  - B) voie « principale » désignée par une règle métier (par exemple la catégorie de route la plus importante) ;
  - C) agrégation des 1 à 5 voies en une seule ligne (maximum de `vma`, modalité dominante de `catr`, etc.).
- **Choix proposé** : **A**. C'est déterministe, reproductible, et l'information n'est pas perdue puisque le nombre de voies est conservé. B demande une règle métier que nous ne savons pas justifier aujourd'hui ; C mélange des modalités et rend les indicateurs difficiles à interpréter.
- **À assumer explicitement** : A suppose que la première voie listée est la voie principale de l'accident. C'est **une hypothèse**, à énoncer dans le notebook 03.
- **Pourquoi c'est critique** : sans règle, une analyse qui compte des lignes de LIEUX observe une **fausse hausse de 29 % en 2023**.

### D-012 — Véhicules sans usager
- **Mesure** : **4 013 véhicules** sans aucun usager rattaché, répartis sur **3 925 accidents**, et **0 usager** sans véhicule. La notice officielle n'annonçait que 4 cas pour la seule année 2025 : l'écart est donc bien plus large que documenté.
- ⚠️ **Le comptage dépend de la clé employée**, ce qui a d'abord faussé notre chiffre : mesuré sur le couple `(Num_Acc, num_veh)` on obtient 4 012, car ce couple n'est pas unique (cf. Q18). Seul `id_vehicule` donne le bon résultat.
- **Choix proposé** : les **conserver** et les **signaler** par une colonne, sans les supprimer ni conclure à une fuite du conducteur. Le phénomène est à examiner année par année à l'étape 6.
- **Pourquoi** : 4 012 est trop élevé pour la seule explication « conducteur en fuite non créé dans la base ». Supprimer ces lignes sans comprendre fausserait le comptage des véhicules.

### D-013 — Critères de vraisemblance : `vma`, `larrout`, `an_nais`
- **Mesures** :
  - `vma` : **99,73 %** des valeurs renseignées appartiennent à l'ensemble réglementaire {10 … 130}. On observe aussi 300, 500 et jusqu'à 901 km/h, ainsi que des valeurs de 1 à 9. Hors de `[5 ; 130]` : **272 lignes**.
  - `larrout` : médiane **5,5 m**, 99ᵉ centile 17,5 m, maximum **730**. Au-delà de 50 m : **146 lignes**.
  - `an_nais` : âge maximum **120 ans**, dont **148 lignes** exactement à `an_nais = 1900` (valeur sentinelle probable). Âge supérieur à 110 ans : **191 lignes**. Aucun âge négatif.
- **Choix proposé** : considérer comme **manquantes** — et non supprimer la ligne — les valeurs hors de `vma ∈ [5 ; 130]`, `larrout ≤ 50` et `âge ≤ 110`.
- **Alternative plus stricte pour `vma`** : n'accepter que l'ensemble réglementaire exact, ce qui écarterait 1 105 lignes au lieu de 272.
- **Pourquoi ces bornes** : elles sont larges, donc peu contestables, et ne touchent au total que **609 valeurs** sur des tables de 400 000 à 870 000 lignes. Aucun indicateur n'en est déplacé.

### D-014 — Coordonnées suspectes : signaler sans corriger
- **Mesures** : aucune coordonnée absente ni illisible. **4 latitudes** hors du territoire français, et **10 inversions latitude/longitude** dont **8 qu'un filtre de latitude ne détecte pas** (Mayotte, Haute-Corse).
- **Choix proposé** : ajouter une colonne `coordonnees_suspectes` et **ne rien corriger automatiquement**. Q4 filtrera sur cette colonne.
- **Pourquoi** : échanger automatiquement latitude et longitude « réparerait » 10 lignes mais risquerait d'en abîmer d'autres. 10 lignes sur 382 721 ne justifient pas ce risque — en revanche 10 points aberrants suffisent à créer un faux « point noir » dans un DBSCAN, donc il faut pouvoir les exclure.

### D-015 — Doublons
- **Mesure** : **0 ligne strictement identique** dans LIEUX, et `Num_Acc` est unique dans CARACTÉRISTIQUES.
- **Choix proposé** : **aucune déduplication**. Les lignes multiples de LIEUX relèvent du grain (D-011), pas de doublons.

### D-016 — Année 2020 (COVID) : conserver et documenter
- **Mesure** : 47 744 accidents en 2020 contre 58 840 en 2019, soit **−19 %**.
- **Choix proposé** : **conserver** l'année et **documenter** la rupture. Ce n'est pas une erreur de donnée mais un fait réel.
- **Conséquence** : à traiter explicitement dans Q3 (variable indicatrice, ou exclusion commentée), jamais en silence.

### D-017 — Colonnes écartées de `data/processed/`
- **Choix proposé** : écarter **4 colonnes** des tables nettoyées, les fichiers source restant bien sûr intacts dans `data/raw/` :
  - `adr` — adresse en texte libre, 2,2 % de non renseigné et 136 993 modalités ; nous travaillons sur `lat` et `long` ;
  - `voie`, `v1`, `v2` — numéros et noms de route en **texte libre** mêlés (« Rue Edmond Locard », « BD PERIPHERIQUE INTERIEUR »), plus de 14 000 modalités par année, inutilisables comme clé ou comme catégorie.
- **Pourquoi c'est consigné ici** : le barème pénalise de **−2 points** toute suppression non justifiée. Aucune autre colonne n'est retirée.

### D-018 — Gravité non renseignée : `est_tue` vaut `False`
- **Contexte** : `usagers.grav` compte **419 valeurs non renseignées** sur 871 534 (0,05 %), écrites `" -1"` — avec une espace de cadrage, d'où son entrée explicite dans `missing_values` de `config.yaml`. Il faut décider ce que vaut `est_tue` pour ces 419 personnes.
- **Options** :
  - **A — `False`** : la gravité inconnue n'est pas un décès. Même convention que `nb_tues` et `accident_mortel`, qui comptent déjà les tués et ne peuvent pas compter un « tué inconnu ».
  - **B — manquant (`pd.NA`)** : honnête sur l'ignorance, mais `est_tue` devient un booléen à trois états. Toute moyenne, tout modèle et tout export Parquet doivent alors traiter le cas, et une agrégation distraite propage le manquant en silence.
- **Choix proposé : A.** `est_tue` est un booléen sans valeur manquante, calculé par `est_code()` — la même fonction que `nb_tues`, pour qu'ils ne puissent pas diverger.
- **Limite, et elle compte** : ce choix convient à une **cible binaire**, pas à un **taux de mortalité**. Au dénominateur d'un taux, les 419 gravités inconnues compteraient comme des survivants. Tout calcul de taux doit donc filtrer `grav.notna()` d'abord — c'est ce que fait le notebook 04 aux constats 12 et 14.
- **Effet mesuré sur les résultats publiés : aucun.** `calculer_taux()` écarte déjà les lignes incomplètes et le notebook 04 filtre explicitement. Le total reste de **23 392 tués** avant comme après. L'intérêt du choix est en aval : une cible binaire propre pour le feature engineering, la modélisation et le dashboard.
- **Types** : `nb_tues` (`int64`), `accident_mortel` (`bool`) et `est_tue` (`bool`) sont forcés en types numpy. Sans cela, ils valaient `Int64`/`boolean` sous pandas 2 et `int64[pyarrow]`/`bool[pyarrow]` sous pandas 3 : le type des trois variables de mortalité dépendait de la version de pandas du membre qui relançait le pipeline.
- **Paramètre** : `GRAV_TUE = 2` dans `src/data_cleaning.py`.

### D-019 — Piétons exclus des taux par catégorie de véhicule
- **Contexte** : le BAAC ne décrit pas les piétons comme un mode de déplacement. Il les rattache, en tant qu'usagers (`catu = 3`), **au véhicule qui les a heurtés**. Ils sont **66 794** à gravité renseignée.
- **Problème** : un taux de tués par `catv` calculé sur tous les usagers répond donc à « être tué **par** ce véhicule » et non « être tué **dans** ce véhicule ». Mesuré sur `data/processed/usagers.parquet` :

  | catégorie | taux tous usagers | taux des seuls occupants |
  |---|---|---|
  | Train | 16,16 % | 0,32 % |
  | Tramway | 2,49 % | 0,00 % |
  | Autobus | 1,18 % | 0,19 % |
  | PL > 7,5 t | 3,76 % | 1,22 % |
  | Voiture (VL) | 2,40 % | 2,20 % |

  Pour le tramway, **la totalité** des tués de la catégorie sont des piétons : l'indicateur non filtré mesurait l'inverse de ce qu'il annonçait.
- **Choix proposé** : restreindre le constat 14 aux **occupants** (`catu` 1 conducteur et 2 passager) et renommer l'indicateur en conséquence. Les piétons ne sont pas supprimés des données, seulement de ce taux-là.
- **À faire** : la mortalité des piétons demande une analyse séparée, avec un dénominateur d'exposition propre. Signalé en limite d'interprétation du notebook 04, hors périmètre de l'étape 6.

### D-020 — Tranches d'âge : celles du notebook 04
- **Contexte** : les requêtes Q1 et Q2 ont besoin d'un âge discrétisé. Le notebook 04 en avait déjà fixé un découpage pour son constat 12.
- **Choix proposé** : reprendre **exactement** ce découpage — `[0, 17, 24, 34, 44, 54, 64, 74, 110]`, soit `0-17`, `18-24`, `25-34`, `35-44`, `45-54`, `55-64`, `65-74`, `75-110`. Bornes fermées à droite, la première incluant 0. La borne haute est `AGE_MAX` de `data_cleaning.py`.
- **Raison** : si les requêtes retenaient d'autres tranches, l'EDA et les résultats ne parleraient plus des mêmes groupes, et la soutenance aurait deux chiffres pour « les jeunes conducteurs ». La cohérence vaut plus que l'optimisation du découpage.
- **Type** : catégorie **ordonnée**, pour que tout `groupby` et tout graphique range les tranches de la plus jeune à la plus âgée sans avoir à le redire.
- **Limite** : `18-24` est la tranche la plus exposée dans la littérature de sécurité routière, mais elle mélange ici des profils différents (jeune permis, deux-roues). À rediscuter si Q2 en a besoin.

### D-021 — Tranches horaires : 5 régimes lus dans les données
- **Contexte** : il faut une variable horaire exploitable par Q1 et Q2. Un découpage par convention (matin / après-midi / nuit) n'aurait aucune justification chiffrée.
- **Méthode** : taux d'accidents mortels **par heure**, mesuré sur les 382 721 accidents le 25/11. Quatre ruptures nettes apparaissent :

  | Tranche | Mortalité par accident | Lecture |
  |---|---|---|
  | `Nuit (22h-05h)` | 7,4 % à **12,1 %** | la plus meurtrière, la moins fréquentée |
  | `Pointe du matin (06h-09h)` | 8,5 % puis chute à **4,2 %** | le trafic monte, la mortalité s'effondre |
  | `Milieu de journée (10h-15h)` | 4,5 % à 5,8 % | plateau |
  | `Pointe du soir (16h-19h)` | 4,6 % à 5,4 % | **pic de volume** (17h, 32 825 accidents) |
  | `Soirée (20h-21h)` | 5,6 % puis 6,5 % | la mortalité remonte, le trafic baisse |

- **Choix proposé** : ces 5 tranches, en catégorie ordonnée.
- **Ce que ça dit déjà** : **12,1 % à 3h contre 4,2 % à 8h**, soit presque trois fois plus meurtrier par accident. Le volume et la gravité varient en sens inverse — un résultat à garder pour la soutenance, et une raison de ne jamais lire un comptage horaire comme un niveau de risque.
- **Détail d'implémentation** : la tranche de nuit enjambe minuit, ce n'est donc pas un intervalle de valeurs croissantes ; `pd.cut` ne convient pas et le découpage passe par une correspondance explicite heure → tranche, dont un test vérifie qu'elle couvre les 24 heures une fois et une seule.

### D-022 — Week-end = samedi et dimanche, vendredi exclu
- **Contexte** : la convention range souvent le vendredi soir avec le week-end.
- **Mesure** : part d'accidents mortels par jour (0 = lundi) — lundi 5,25 %, mardi 5,06 %, mercredi 5,28 %, jeudi 5,21 %, **vendredi 5,62 %**, **samedi 6,79 %**, **dimanche 7,36 %**. Agrégé : 7,05 % le week-end contre 5,29 % en semaine.
- **Choix proposé** : `JOURS_WEEKEND = (5, 6)`. Le vendredi est plus proche du jeudi (+0,41 point) que du samedi (−1,17 point) : les données ne justifient pas de l'y mettre.
- **Limite** : le BAAC donne l'heure, donc un « vendredi soir » serait séparable. On ne le fait pas : `tranche_horaire` porte déjà cette information, et croiser les deux est le travail de Q2, pas d'une variable commune.

### D-023 — Regroupement des 32 codes `catv` en 9 familles
- **Contexte** : les 32 codes `catv` présents dans 2019-2025 sont trop fins pour la fouille de motifs (Q2 produirait des règles sur 3 cyclomoteurs) comme pour une agrégation lisible (Q1).
- **Choix proposé** : 9 familles, suivant le **mode de déplacement et le niveau de protection**, qui est ce qui pèse sur la gravité : `Vélo ou EDP`, `Deux ou trois-roues motorisé`, `Quad`, `Voiture`, `Utilitaire`, `Poids lourd`, `Transport en commun`, `Engin spécial ou agricole`, `Autre ou indéterminé`.
- **Pourquoi les quads à part** : le constat 14 du notebook 04 leur donne le taux d'occupants tués le plus élevé (7,98 %, n = 1 566). Les noyer dans « deux-roues motorisé » effacerait ce signal.
- **Un code imprévu vaut manquant, pas « Autre »** : `Autre ou indéterminé` correspond aux codes réels 0 et 99 de la notice. Y verser un code inconnu le rendrait invisible. Le module compte ces cas et les annonce — mesuré le 25/11 : **0 code hors familles** sur 871 534 usagers.

### D-024 — Tables enrichies dans `data/processed/`, pas `data/final/`
- **Contexte** : l'étape 9 de la feuille de route annonce « tables prêtes pour chaque requête dans `data/final/` ». Or `data/final/` **est versionné** (`.gitignore`, et CONTRIBUTING §7 : « ✅ si < 50 Mo »).
- **Problème** : les tables enrichies pèsent 16,4 Mo et 32,0 Mo. Chacune passe sous les 50 Mo, mais les committer mettrait **48 Mo de Parquet régénérable** dans un dépôt que l'enseignant doit cloner.
- **Choix proposé** : écrire `accidents_features.parquet` et `usagers_features.parquet` dans `data/processed/`, qui est ignoré par git et régénérable en une commande. `data/final/` est réservé à ce que CONTRIBUTING §7 décrit vraiment — les « données finales **agrégées** […] nécessaires au dashboard » — c'est-à-dire les sorties légères des modules `q*`, pas les tables de travail.
- **Conséquence** : la feuille de route est à corriger sur ce point, ou cette décision à rejeter. C'est un écart assumé par rapport à l'étape 9, pas un oubli.

### D-025 — Q2 : 8 familles de circonstances mises en items
- **Contexte** : il faut choisir ce qui devient un *item* dans les transactions d'Apriori. Trop peu de variables donne des règles triviales ; trop en donne un nombre ingérable et des règles trop longues pour être interprétées.
- **Choix proposé** : 8 familles, toutes à **moins de 0,5 % de non renseigné** (mesuré le 26/11), soit 47 items pour 382 721 transactions :
  - de la table BAAC : `lum` (luminosité), `atm` (météo), `agg` (zone), `catr` (route), `surf` (chaussée), `col` (type de collision) ;
  - dérivées de l'étape 9 : `tranche_horaire` (D-021), `est_weekend` (D-022).
- **Écartées, et pourquoi** : `circ` (6,0 % de non renseigné, le plus mauvais du lot) ; `int`, `prof`, `plan`, `vosp`, `infra`, `situ` — soit redondantes avec `catr` et `agg`, soit trop fines pour produire des règles au-dessus du seuil de support.
- **Une valeur manquante ne produit AUCUN item.** La transaction est simplement plus courte. La remplacer par « Non renseigné » créerait un item qui se retrouverait dans les règles comme s'il décrivait une circonstance réelle ; un contrôle de `verifier_q2()` refuse ce cas.
- **Manque assumé** : la **vitesse** (`vma`) n'est pas dans les items, alors que c'est probablement le facteur sous-jacent de plusieurs règles (voir D-026). L'ajouter demande de la discrétiser, donc une décision de plus. C'est le prolongement le plus utile de Q2.

### D-026 — Q2 : règles **vers** la mortalité, classées par lift
- **Contexte** : un Apriori lancé sur tous les accidents sans cible redécouvre la distribution marginale. Les motifs les plus fréquents sont « plein jour + en agglomération », parce que c'est là que se produisent la plupart des accidents. C'est juste, et sans intérêt.
- **Choix proposé** : ne retenir que les règles dont le **conséquent est exactement** `Mortel=Oui`, et les classer par **lift** (confiance ÷ mortalité de base). Le lift répond à la question utile : de combien cette combinaison multiplie-t-elle le risque ?
- **Les règles de lift < 1 sont conservées à dessein** : une combinaison moins mortelle que la moyenne est un résultat. « Plein jour + en agglomération » à 2,6 % contre 5,75 % de base en est un. La confiance minimale est donc à 0, et le tri se fait sur le lift.
- **Résultat obtenu** : 77 règles, de lift **0,46 à 2,83**. Le facteur dominant est « hors agglomération », présent dans toutes les règles de tête ; combiné à « nuit sans éclairage » il porte la mortalité à 14,5 %, soit 2,5 fois la base. Cohérent avec les constats 7 et 9 du notebook 04, obtenus par une méthode toute différente.
- ⚠️ **Mise en garde à porter dans le rapport.** « Chaussée=Normale » et « Météo=Normale » figurent dans les règles les **plus** mortelles. Ce n'est pas qu'une chaussée sèche tue : c'est un **artefact d'exposition**. La plupart des accidents se produisent par temps normal, et surtout c'est par bon temps que l'on roule vite. Le facteur réel — la vitesse — est absent des items (D-025), et ces deux items en portent l'empreinte. Une règle d'association mesure une co-occurrence, jamais une cause.
- **Algorithme** : `fpgrowth` par défaut, nettement plus rapide que `apriori` sur 382 721 transactions. `apriori` reste disponible en paramètre parce que c'est l'algorithme nommé par le sujet, et un test vérifie que **les deux donnent les mêmes itemsets**.

### D-027 — Q2 : seuil de support à 0,01
- **Contexte** : c'est le paramètre le plus piégeux de Q2, et il relève de l'étape 10 (« choisir les items et le seuil de support »).
- **Le piège, à expliquer en séance.** La cible `Mortel=Oui` a un support de **0,0575** (5,75 % des accidents sont mortels). Le support d'une règle est celui de l'ensemble antécédent + conséquent : **aucune règle vers la mortalité ne peut donc dépasser 0,0575**. Un seuil « rond » de 0,05 renvoie **zéro règle, sans erreur ni avertissement** — l'analyse paraît vide et on pourrait conclure à tort qu'il n'y a aucun motif.
- **Mesure du 26/11** :

  | support minimal | accidents mortels minimum | itemsets | règles | règles vers la cible |
  |---|---|---|---|---|
  | 0,05 | 19 136 | 517 | 4 966 | **0** |
  | 0,03 | 11 482 | 955 | 12 122 | 6 |
  | 0,02 | 7 654 | 1 471 | 20 848 | 18 |
  | **0,01** | **3 827** | **2 833** | **49 684** | **77** |
  | 0,005 | 1 914 | 5 193 | 109 252 | 278 |

- **Choix proposé : 0,01.** Une règle doit réunir au moins **3 827 accidents mortels** (1 % de l'ensemble des accidents), un effectif solide, pour être exploitable, et 77 règles restent lisibles.
- **Correction du 26/11 (effectifs)** : le support d'une règle vers la cible est celui de « circonstances **et** mortel ». L'effectif publié sous le nom `accidents` (et `accidents_couverts` dans le balayage) comptait donc les accidents **mortels**, mais se lisait comme le total. Pour la règle de tête, « 4 041 accidents » désignait en réalité 4 041 mortels sur **24 783** accidents concernés. Les tables publient désormais `accidents_concernes` et `accidents_mortels`, dont le rapport redonne la confiance (contrôlé par `verifier_q2()`). Le balayage publie `accidents_mortels_minimum`. À 0,005 on en a 278, impossibles à présenter en 5 minutes.
- **Garde-fou ajouté** : `extraire_motifs()` **lève une erreur** si le seuil dépasse le support de la cible, au lieu de rendre un tableau vide. Le balayage ci-dessus est reproductible par `balayer_support()`, pour que le choix reste justifiable et non décrété.

### D-028 — Q3 : série France entière, accidents seuls, 2020 par indicatrices
- **Contexte** : la fiche Q3 (§10) laissait trois points à trancher. Ils sont retenus par le pilote le 26/11, à confirmer par l'équipe.
- **Série** : le nombre d'**accidents corporels** par mois (84 mois, 2019-2025). Les tués (environ 278 par mois) sont plus bruités, et restent un prolongement possible.
- **Territoire : France entière**, et non la métropole de D-003. La raison de D-003 (échelle des cartes, distances faussées) ne s'applique pas à une série temporelle. C'est un paramètre (`TERRITOIRE` dans `q3_forecasting.py`) : basculer sur la métropole ne demande que de changer une valeur, et les chiffres de la fiche sont connus pour les deux.
- **2020 : option C**, une indicatrice par mois de confinement (mars, avril, mai et novembre 2020). La décomposition STL robuste, qui ne les connaît pas, place exactement ces 4 mois en tête de ses résidus.
- **Conséquence technique** : `config.yaml` passe `forecasting.frequency` de `"M"` à `"MS"`. Pandas 3.1.1, la version figée, refuse `"M"` (vérifié le 26/11). Fichier gardé par Oussama : à relire par lui.

### D-029 — Q3 : SARIMA(0,0,1)(1,1,0)₁₂ choisi par AIC parmi les modèles valides
- **Différenciation fixée par le diagnostic (2019-2024 seulement)** : d = 0 et D = 1. La série corrigée des confinements est stationnaire après une différence saisonnière (ADF p < 0,001, KPSS p ≥ 0,10). Ajouter une différence simple la sur-différencie (ADF p = 0,093, ACF −0,36 au retard 1).
- **Grille** : p, q ∈ {0, 1, 2} et P, Q ∈ {0, 1}, soit 36 modèles, sans constante. L'AIC ne se compare qu'entre modèles de même différenciation.
- **Un modèle n'est candidat que s'il est valide** :
  - il a **convergé**, avec 1 000 itérations. Avec les 50 par défaut, 56 modèles sur 72 ne convergeaient pas lors d'un premier essai, et leur AIC était faux ;
  - il n'est **pas à la frontière** : aucun coefficient MA de valeur absolue ≥ 0,99. **21 modèles sur 36** y sont, dont le candidat de l'étape B, (1,0,0)(0,1,1), avec un MA saisonnier à −1,0000 ;
  - ses **résidus ne sont pas autocorrélés** : Ljung-Box p > 0,05 aux retards 12 et 24.
- **Choix** : le plus faible AIC parmi les modèles valides, soit **SARIMA(0,0,1)(1,1,0)₁₂** (AIC 884,41 ; Ljung-Box p = 0,85 et 0,64).
- ⚠️ **Sensibilité constatée** : les 5 premiers modèles valides sont à moins de 0,4 point d'AIC. Avec numpy 2.3.5 et scipy 1.17 au lieu des versions figées, c'est (2,0,0)(1,1,0) qui arrive en tête (AIC 883,83). Les deux battent la prévision naïve, avec une MAE de 2025 de 151 contre 153. Le notebook 07 doit donc tourner dans l'environnement de `requirements.txt`.
- **Écarté** : une saisonnalité déterministe (D = 0 avec des indicatrices de mois). Son meilleur AIC donne une MAE de 720 en 2023, bien pire que la prévision naïve.

### D-030 — Q3 : SARIMA retenu contre la prévision naïve ; intervalle prudent
- **Règle de la fiche (§6)** : SARIMA n'est retenu que s'il a une MAE plus faible que la prévision naïve « même mois l'an dernier » **en 2025 et en moyenne sur 2023-2024**. Chaque année est prévue avec les seules années antérieures.
- **Mesure du 26/11** :

  | | MAE 2023 | MAE 2024 | Moyenne validation | **MAE 2025 (test)** | MAPE 2025 |
  |---|---|---|---|---|---|
  | Naïf saisonnier | 264,3 | 319,3 | 291,8 | **165,9** | 3,6 % |
  | SARIMA(0,0,1)(1,1,0)₁₂ | 204,3 | 255,4 | 229,8 | **151,1** | 3,4 % |

- **Décision : SARIMA**, meilleur sur les deux critères. Le gain est net en validation (−21 %) et plus modeste en test (−9 %), parce que 2025 ressemble beaucoup à 2024.
- **Prévision 2026** (modèle réestimé sur 2019-2025) : **54 814 accidents**, de 3 648 en février à 5 208 en juin, avec un intervalle à 95 % d'environ ± 660 par mois.
- ⚠️ **L'intervalle couvre 100 % des mois testés** (36 sur 36), au lieu de 95 %. Il est donc probablement trop large, à cause des mois atypiques de 2020-2021 non corrigés qui gonflent la variance des résidus. On le publie tel quel en le disant : il est **prudent**, au sens où il surestime l'incertitude plutôt qu'il ne la sous-estime.
- **Limite de la validation** : l'ordre a été choisi sur 2019-2024, donc les scores de 2023 et 2024 sont légèrement optimistes. Seul 2025 est entièrement hors échantillon.

### D-031 — Q4 : HDBSCAN au lieu de DBSCAN
- **Statut** : ✅ **validée par l'équipe en séance le 30/11** (CR séance 03). Proposée le 28/11 par Richard (chef d'équipe), en l'absence de Clément, pilote de Q4. Elle tranche le point 2 du §10 de la fiche Q4.
- **Contexte** : avec DBSCAN (`eps_km=0,30`, `min_samples=5`), la silhouette est négative (−0,0762) et l'agglomération parisienne forme un seul cluster de 95 493 accidents. La cause est le rayon unique : la densité des accidents varie trop d'une zone à l'autre.
- **Choix** : `sklearn.cluster.HDBSCAN`, distance haversine, `min_cluster_size=100`, `min_samples=5`. HDBSCAN adapte la densité à chaque zone. Résultat sur les 361 589 accidents : **653 clusters, 33,04 % de bruit, silhouette +0,5158** (référence permutée −0,8325). Le plus grand cluster compte 10 034 accidents.
- **Ce qui ne change pas** : le périmètre (D-003, D-014), le format des tables `data/final/q4_*.csv` et le dashboard. DBSCAN reste disponible : `method: "dbscan"` dans `config.yaml` redonne exactement les tables de la PR #41 (vérifié octet par octet le 28/11).
- **Coût** : 40 à 70 minutes par exécution sur nos machines, contre 18 s pour DBSCAN. Le calcul n'est donc pas relancé à chaque fois, et le notebook 08 lit les tables déjà écrites s'il le faut.
- ⚠️ **Lecture imposée** : les clusters HDBSCAN plus mortels que la base sont des **zones étendues et peu denses** (rayon médian de 5,2 km), pas des points noirs (fiche Q4, analyse du 28/11, fonction `mesurer_etendue_clusters`). Il ne faut jamais les présenter comme des lieux dangereux.
- **Démo du notebook final** (ajout du 28/11) : `executer_q4(config, utiliser_cache=True)` relit les étiquettes de `data/processed/q4_etiquettes.npz` au lieu de refaire 40 à 70 min de calcul. Elles ne sont relues que si une empreinte SHA-256 des coordonnées, de la méthode, des paramètres et de la version de scikit-learn est identique ; sinon le calcul est refait. Le module et le notebook 08 gardent leur comportement (pas de cache par défaut).
- **Retour possible à DBSCAN** (non retenu le 30/11) : remettre `method: "dbscan"` et relancer le module (18 s).

### D-032 — Fiche Q1 validée
- **Statut** : ✅ validée en séance le 30/11 (CR séance 03). Elle tranche les 5 points du §10 de la fiche Q1, tels que proposés.
- **Question** : retenue telle quelle. C'est aussi la question générale de la soutenance (slide 1).
- **7 territoires sans population INSEE** (975, 976, 977, 978, 986, 987, 988 ; 4 635 accidents, 1,21 %) : **option B**. Ils restent dans les classements en volume et en gravité, sans taux pour 100 000 habitants.
- **17 territoires de moins de 1 000 accidents** : leur part de mortels est **signalée avec son effectif**, sans les retirer du classement.
- **Population** : un seul millésime, **2022**.
- **Territoire** : **France entière**, comme Q2 et Q3.
- **Conséquence** : aucune. C'est déjà ce que fait `q1_aggregation.py`, et les tables `data/final/q1_*.csv` ne changent pas.

### D-033 — Fiche Q2 validée ; vitesse non ajoutée aux items
- **Statut** : ✅ validée en séance le 30/11 (CR séance 03). Elle tranche les points 1, 3, 4 et 5 du §10 de la fiche Q2 ; le point 2 l'avait été par D-027.
- **Question** : retenue telle quelle. Elle n'est plus une hypothèse.
- **Vitesse (`vma`) : non ajoutée aux items**, contrairement à la proposition de la fiche. L'ajouter demandait de choisir des tranches, de relancer Q2, puis de reprendre le notebook 06, le dashboard et les slides avant le gel du 02/12. Elle reste une **limite annoncée** (slide 4 : la vitesse, absente des items, explique sans doute « hors agglomération ») et un prolongement possible.
- **`config.yaml`** : `pattern_mining.min_support` passe de `null` à `0.01` et `min_confidence` à `0.0`. Le code lit toujours les constantes `SUPPORT_MINIMAL` et `CONFIANCE_MINIMALE` de `q2_frequent_patterns.py` ; un test vérifie que la configuration leur reste égale.
- **Territoire** : **France entière**, comme Q1 et Q3.

### D-034 — Fiche Q4 validée
- **Statut** : ✅ validée en séance le 30/11 (CR séance 03). Elle tranche les points 1, 3, 4 et 5 du §10 de la fiche Q4 ; le point 2 (la méthode) l'est par D-031.
- **Question** : retenue telle quelle.
- **Repère de silhouette** : la permutation aléatoire des étiquettes (−0,83, contre +0,52 pour HDBSCAN).
- **Centre d'un cluster** : le **centroïde sphérique**, déjà calculé par le code.
- **Bruit et effectifs** : le bruit est exclu de `q4_clusters.csv` mais compté dans `q4_evaluation.csv`, et chaque part de mortels est publiée avec son effectif. Avec HDBSCAN, chaque cluster compte au moins 100 accidents par construction : le seuil d'affichage du dashboard (100 par défaut) n'en écarte aucun.
- **Paramètres** : `min_cluster_size=100` et `min_samples=5`, validés avec D-031. `config.yaml` ne porte plus la mention `[À VALIDER]`.

### D-035 — Interprétation et plan de la soutenance validés
- **Statut** : ✅ validée en séance le 30/11 (CR séance 03). Elle tranche les 4 points du §7 de `interpretation.md`, tels que proposés.
- **Fil rouge** : « le volume n'est pas la gravité » est le message central de la soutenance.
- **Slides** : les messages 1, 2, 4 et 5. Le message 3 (la solidité du constat) est gardé pour les questions.
- **Recommandations** : celles du §3, au niveau proposé : deux cibles de prévention, contrôles selon la saison, jamais un seul indicateur ; ni cause, ni risque individuel, ni « point noir ».
- **Répartition** : Richard présente le titre, les données et Q3 ; Oussama Q1 ; Adrian Q2 ; Clément Q4 ; la synthèse se fait à quatre ; la démo est tirée au sort. **Chacun doit pouvoir présenter toutes les slides**, l'enseignant pouvant interroger n'importe qui.

---

## Fiches des 4 requêtes (étape 8)

> Une fiche par requête : question, méthode, indicateur, interprétation attendue. Elles doivent être validées par **les 4 membres** (jalon J3). Toutes suivent le même plan en 10 sections.

### Socle commun aux 4 requêtes

Mesuré le 26/11 sur les tables de `data/processed/`, issues des règles D-009 à D-024 validées le 26/11. Une requête qui s'en écarte le dit dans sa fiche.

| Élément | Valeur | Source |
|---|---|---|
| Période | 2019-2025, soit 7 années et 84 mois | D-002 |
| Unité de compte | **l'accident** (un `Num_Acc`), sans jointure qui le dupliquerait | D-011 |
| Accidents | **382 721** en France entière, dont 361 593 en métropole | `accidents.parquet` |
| Accidents mortels | **22 021**, soit une mortalité de base de **5,75 %** (5,64 % en métropole) | `accident_mortel` |
| Départements et territoires | 107 codes `dep`, dont 96 en métropole (Corse : `2A`, `2B`) | D-010 |
| Variables communes | tranche horaire (D-021), week-end (D-022), jour férié, tranche d'âge (D-020), famille de véhicule (D-023) | `feature_engineering.py` |
| Territoire | **France entière** pour Q1, Q2 et Q3 ; **métropole** pour les cartes et le clustering (Q4) | D-003, D-028 |
| Métriques | dans `src/evaluation.py`, partagé par les requêtes | — |
| Tables du dashboard | `data/final/q*_*.csv`, en fins de ligne LF | D-024 |

### Fiche Q1 — Agrégation

**Statut** : ✅ validée le 30/11 : les points du §10 sont tranchés par D-032, validée en séance · **Pilote** : Oussama · **Copilote** : Adrian · **Barème** : T2a, 1 point, et bonus « dataset externe » (INSEE), +1

> Fiche rédigée d'après le travail d'Oussama : `src/q1_aggregation.py`, notebook 05 et fonction `load_insee_population` (PR #27).

#### 1. Question
**Où et quand les accidents corporels sont-ils les plus nombreux, et sont-ils aussi les plus graves ?**

*À quoi cela sert* : décider **où** et **quand** concentrer la prévention et les contrôles. Q1 sépare deux choses que l'on confond souvent : le **volume** d'accidents, qui suit la population et le trafic, et leur **gravité**, qui n'évolue pas dans le même sens.

#### 2. Données
- **Source** : `data/processed/accidents.parquet`, colonnes `dep`, `heure`, `an` et `accident_mortel`. Une ligne = un accident.
- **Donnée externe (bonus)** : INSEE, *populations de référence 2022*, fichier `donnees_departements.csv`, colonne `PMUN` (population municipale). 100 départements, 67 760 573 habitants. L'URL est dans `config.yaml` (`source.external`), et `load_insee_population()` télécharge l'archive et en extrait ce fichier. Le millésime 2022 est le milieu du périmètre 2019-2025.
- **Jointure** : une seule, accidents agrégés × population, sur `dep`, contrôlée `many_to_one`. Elle ne peut dupliquer aucun accident.
- **Territoire : France entière**, comme Q2 et Q3. D-003 réserve la métropole aux cartes et au clustering ; un classement de départements n'a pas de problème d'échelle.

| Mesuré le 26/11 | France entière | Métropole |
|---|---|---|
| Accidents | 382 721 | 361 593 |
| Départements et territoires | 107 | 96 |
| Avec population INSEE | 100 | 96 |

#### 3. Ce que montrent déjà les données
- **Le volume est concentré** : Paris compte à lui seul **8,65 %** des accidents (33 111), et les cinq premiers départements (75, 93, 92, 13, 94) en totalisent 26,4 %.
- **La gravité suit le chemin inverse** : moins de 1 % d'accidents mortels à Paris et en petite couronne (75 : 0,77 %), contre 4,1 % dans les Bouches-du-Rhône, 15,7 % dans les Landes et 15,1 % dans le Jura.
- **Rapporté à la population**, la moyenne nationale est de **79,7 accidents par an pour 100 000 habitants** (médiane des départements : 67,8). Paris (223,8), la Guyane (185,2), la Seine-Saint-Denis (161,0), le Val-de-Marne (159,0) et la Haute-Corse (158,8) sont en tête ; la Moselle (32,2) et le Nord (37,4) en queue.
- **Par tranche horaire** : la nuit (22h-05h) ne compte que 13,4 % des accidents, mais **9,45 % y sont mortels**, presque le double de la pointe du soir (4,88 %).

#### 4. Décision à prendre : les 7 territoires sans population INSEE
Le fichier INSEE des départements ne couvre ni Mayotte (976) ni les collectivités d'outre-mer : **975, 976, 977, 978, 986, 987 et 988**, soit **4 635 accidents (1,21 %)**.

| Option | Pour | Contre |
|---|---|---|
| A. Les écarter de Q1 | tableau homogène | 4 635 accidents disparaissent en silence, et le total ne fait plus 382 721 |
| **B. Les garder en volume et en gravité, sans taux pour 100 000** | aucun accident perdu ; le manque est visible | deux classements qui ne portent pas sur le même nombre de territoires (107 et 100) |
| C. Chercher une autre source INSEE pour eux | classement complet | une deuxième source, d'un autre millésime, pour 1,2 % des accidents |

**Choix proposé : B**, déjà implémenté. Le taux pour 100 000 vaut « manquant » là où la population manque, et `verifier_q1()` le contrôle. Le notebook 05 liste les 7 territoires concernés.

#### 5. Méthode
1. **Agréger par département** (`groupby`) : nombre d'accidents, part du total, nombre d'accidents mortels, part d'accidents mortels.
2. **Normaliser par la population INSEE** : accidents cumulés pour 100 000 habitants, puis divisés par le nombre d'années (7) pour obtenir un taux **annuel moyen**.
3. **Agréger par tranche horaire**, variable commune de D-021, avec la même fonction.
4. **Contrôler** (`verifier_q1`) : aucun accident perdu ni compté deux fois, parts qui totalisent 100 %, taux pour 100 000 absent seulement là où la population manque.
5. **Exporter** les deux tables pour le dashboard.

*Pourquoi un taux annuel moyen* : les accidents couvrent 7 ans, la population une seule année. Le taux cumulé (de l'ordre de 560 pour 100 000) ne se lit pas ; ramené à une année, il se compare à un chiffre national.

#### 6. Évaluation
Q1 n'a pas de modèle à battre. Comme pour Q2, la vérification porte sur la **stabilité dans le temps** : on recalcule tout sur 2019-2022 et sur 2023-2025, pour les 100 départements dotés d'une population.

| Mesuré le 26/11 | Corrélation de rang (Spearman) entre les deux périodes |
|---|---|
| Nombre d'accidents | 0,97 |
| Accidents par an pour 100 000 habitants | 0,88 |
| Part d'accidents mortels | 0,84 |

- **9 des 10 premiers départements** pour 100 000 habitants sont les mêmes dans les deux périodes : seuls les Alpes-de-Haute-Provence (04) sortent et la Guadeloupe (971) entre.
- **Règle de lecture** : un classement stable sur deux périodes indépendantes décrit une situation durable, pas un accident de calendrier.

⚠️ **Effectifs faibles** : 17 territoires comptent moins de 1 000 accidents en 7 ans. Leur part d'accidents mortels est fragile : à Wallis-et-Futuna (986), 16,9 % sur 71 accidents, avec une marge d'environ ± 9 points. Tout taux de mortalité départemental doit être donné **avec son effectif**, comme le fait déjà le notebook 04.

#### 7. Indicateurs et interprétation
Chacun a sa cellule markdown dans le notebook (sinon −2 points).

| Indicateur | Comment le lire |
|---|---|
| `nombre_accidents` | « X accidents corporels dans ce département sur 2019-2025 » : un **volume**, qui suit la taille du territoire |
| `part_accidents_pct` | « Ce département représente X % des accidents » |
| `nombre_accidents_mortels` | « X accidents avec au moins un tué » |
| `taux_mortalite_accidents_pct` | « X % des accidents y sont mortels » : la **gravité** ; 5 % = un accident sur vingt |
| `taux_accidents_pour_100k` | accidents cumulés sur 7 ans pour 100 000 habitants |
| `taux_annuel_moyen_pour_100k` | « Environ X accidents par an pour 100 000 habitants » ; moyenne nationale : 79,7 |
| Par tranche horaire | mêmes indicateurs ; les tranches n'ont pas la même durée (8 h pour la nuit, 2 h pour la soirée) |

#### 8. Livrables
- `src/q1_aggregation.py` : fonctions avec l'en-tête `# Fonction / # Input / # Output`, contrôles (`verifier_q1`) et exécution directe.
- `notebooks/05_requete_agregation.ipynb`.
- `load_insee_population()` dans `src/data_loading.py` (bonus).
- `tracer_classement()` et `tracer_volume_et_taux()`, ajoutées **en fin** de `src/visualization.py`.
- Pour le dashboard : `data/final/q1_departements.csv` (107 lignes) et `q1_tranches_horaires.csv` (5 lignes).

#### 9. Limites à annoncer
- ⚠️ **Population résidente** : les accidents impliquent aussi des non-résidents (navetteurs, touristes, transit). Le taux de Paris, des départements touristiques et des départements traversés par de grands axes en est gonflé.
- **Pas de donnée de trafic** : un taux pour 100 000 habitants n'est pas un risque par kilomètre parcouru.
- **Un seul millésime de population** (2022) pour 7 années d'accidents.
- **2020 compris** dans les cumuls : l'année des confinements (−19 %) pèse sur tous les départements.
- **Tranches horaires de durées inégales** : un volume ne se compare d'une tranche à l'autre qu'une fois rapporté à sa durée.
- **Contextes ultramarins** : les DOM et COM ont des réseaux routiers et des parcs de véhicules différents ; leurs taux se comparent avec prudence.

#### 10. À trancher en séance
Les cinq points sont ✅ **tranchés le 30/11** par D-032, validée en séance :

1. **La question du §1 est-elle la bonne ?** → **oui**.
2. **Les 7 territoires sans population** : option B du §4 ? → **oui**, option B.
3. **Effectifs minimaux** : faut-il ne pas classer, ou seulement signaler, les taux de mortalité des 17 territoires de moins de 1 000 accidents ? *Proposé : les signaler avec leur effectif, comme dans le notebook 04.* → **les signaler** avec leur effectif.
4. **Population** : garder un seul millésime (2022), ou une population par année ? *Proposé : 2022. L'écart est faible sur 7 ans et la source reste unique.* → **2022**.
5. **Territoire** : France entière, comme Q2 et Q3 ? → **oui**, France entière.

### Fiche Q2 — Motifs fréquents

**Statut** : ✅ validée le 30/11 : décisions de modélisation D-025 à D-027 validées le 26/11, points du §10 tranchés par D-033 · **Pilote** : Adrian · **Copilote** : Oussama · **Barème** : T2b, 2 points

#### 1. Question
**Quelles combinaisons de circonstances accompagnent les accidents mortels, et lesquelles sont propres à la mortalité plutôt que simplement fréquentes ?**

*À quoi cela sert* : cibler la prévention sur des configurations concrètes — un type de route, à telle heure, avec tel éclairage — plutôt que sur un facteur isolé. Un facteur seul se lit déjà dans l'EDA ; ce que Q2 apporte, c'est la **combinaison**.

#### 2. Données
- **Source** : `data/processed/accidents_features.parquet`, enrichie par `feature_engineering.py`. Une ligne = un accident = **une transaction**.
- **Transactions** : 382 721, pour **47 items** répartis en 8 familles.
- **Jointures** : aucune. LIEUX est déjà réduite au grain accident (D-011), donc aucun risque de compter un accident deux fois — piège qui gonflerait artificiellement tous les supports.
- **Territoire** : le code calcule sur la **France entière**, comme Q1 et Q3. D-003, validée le 26/11, ne vise que les cartes et le clustering. Confirmé le 30/11 (D-033).

| Mesuré le 26/11 | France entière | Métropole |
|---|---|---|
| Accidents (= transactions) | 382 721 | 361 593 |
| Accidents mortels | 22 021 | 20 384 |
| **Mortalité de base** | **5,75 %** | 5,64 % |

Les chiffres de la suite portent sur la France entière.

#### 3. Ce que montrent déjà les données
Les 8 familles retenues, toutes sous 0,5 % de non renseigné — un item fantôme polluerait les règles :

| Famille | Items | Non renseigné |
|---|---|---|
| `lum` luminosité | 5 | 0,00 % |
| `atm` météo | 9 | 0,01 % |
| `agg` zone | 2 | 0,00 % |
| `catr` route | 8 | 0,00 % |
| `surf` chaussée | 9 | 0,04 % |
| `col` collision | 7 | 0,42 % |
| `tranche_horaire` (D-021) | 5 | 0,00 % |
| `est_weekend` (D-022) | 2 | 0,00 % |

**Écartées** : `circ` (6,0 % de non renseigné, le plus mauvais du lot) ; `int`, `prof`, `plan`, `vosp`, `infra`, `situ` — redondantes avec `catr` et `agg`, ou trop fines pour passer le seuil de support.

**Le fait structurant : la cible est rare.** 5,75 % seulement des accidents sont mortels, et c'est cela qui plafonne le seuil de support (§4).

#### 4. Décision à prendre : le seuil de support

**Le piège, et il est silencieux.** Le support d'une règle est celui de l'ensemble antécédent **+** conséquent. Comme le conséquent `Mortel=Oui` a un support de 0,0575, **aucune règle vers la mortalité ne peut dépasser cette valeur**. Un seuil choisi « rond » au-dessus rend **zéro règle, sans erreur ni avertissement** : l'analyse paraît vide et on conclurait à tort qu'il n'y a aucun motif.

Mesuré le 26/11 par `balayer_support()` :

| Seuil | Accidents mortels couverts au minimum | Itemsets | Règles | **Règles vers la mortalité** |
|---|---|---|---|---|
| 0,05 | 19 136 | 517 | 4 966 | **0** |
| 0,03 | 11 482 | 955 | 12 122 | 6 |
| 0,02 | 7 654 | 1 471 | 20 848 | 18 |
| **0,01** | **3 827** | **2 833** | **49 684** | **77** |
| 0,005 | 1 914 | 5 193 | 109 252 | 278 |

| Option | Pour | Contre |
|---|---|---|
| A. 0,02 | règles très solides | 18 règles, presque toutes avec « hors agglomération » : peu à dire |
| **B. 0,01** | 77 règles, chacune adossée à **au moins 3 827 accidents mortels** (17 % des 22 021 accidents mortels du périmètre) | il faut expliquer pourquoi le seuil n'est pas « rond » |
| C. 0,005 | 278 règles, dont des combinaisons plus fines | impossible à présenter en 5 minutes ; beaucoup de règles redondantes |

**Choix proposé : B.** Une règle doit s'appuyer sur un effectif qu'on puisse défendre à l'oral, et 3 827 accidents mortels en est un. **Garde-fou implémenté** : `extraire_motifs()` lève une erreur explicite si le seuil dépasse le support de la cible, au lieu de rendre un tableau vide.

#### 5. Méthode
1. **Encoder** chaque accident en transaction booléenne : une modalité = un item `Famille=Modalité`. Une valeur manquante ne produit **aucun** item — la transaction est simplement plus courte.
2. **Extraire** les itemsets fréquents au seuil du §4 (`fpgrowth`).
3. **Dériver** les règles d'association, confiance minimale **nulle**.
4. **Ne garder** que les règles dont le conséquent est **exactement** `Mortel=Oui`.
5. **Classer par lift**, et non par support ni par confiance.
6. **Contrôler** : types booléens, aucun item « Non renseigné », identité lift = confiance ÷ mortalité de base, cible absente des antécédents.
7. **Vérifier la stabilité** dans le temps (§6).

*Pourquoi des règles vers une cible, et non des motifs bruts* : un Apriori lancé sans cible redécouvre la distribution marginale. Ses motifs les plus fréquents sont « plein jour + en agglomération », parce que c'est là que se produisent la plupart des accidents. C'est juste, et sans aucun intérêt.

*Pourquoi `fpgrowth`* : il donne exactement les mêmes itemsets qu'`apriori` — un test le vérifie — mais bien plus vite sur 382 721 transactions. `apriori` reste disponible en paramètre, puisque c'est l'algorithme nommé par le sujet.

*Pourquoi la confiance minimale est nulle* : pour garder les règles de lift **inférieur** à 1. « Plein jour + en agglomération » à 2,6 % contre 5,75 % de base est un résultat, pas un déchet — c'est la moitié du message.

#### 6. Évaluation
Q2 n'a pas de « score à battre » comme une prévision : il n'y a rien à prédire. Deux garde-fous le remplacent.

**a) Le point de comparaison est le lift 1.** Une règle de lift 1,1 ne dit presque rien ; la figure porte un repère vertical sur cette valeur pour éviter de la surinterpréter.

**b) Stabilité dans le temps** — l'équivalent d'un test hors échantillon. On recalcule tout séparément sur 2019-2022 et 2023-2025 :

| Mesuré le 26/11 | 2019-2022 | 2023-2025 |
|---|---|---|
| Accidents | 218 404 | 164 317 |
| Mortalité de base | 5,62 % | 5,93 % |
| Règles trouvées | 75 | 82 |

- **74 des 77 règles** du total apparaissent dans **les deux** périodes, soit 96 %.
- Écart de lift **médian : 0,044**. Écart **maximal : 0,296**.
- Le **top 5 garde exactement son ordre** dans les deux périodes.

**Règle de décision** : on ne retient une règle comme résultat présentable que si elle apparaît dans les deux périodes. Les 3 règles qui n'y sont pas sont à écarter du rapport.

⚠️ **Un biais à signaler** : tous les lifts baissent légèrement entre les deux périodes (2,96 → 2,68 pour la règle de tête). Ce n'est pas du bruit, c'est mécanique : la mortalité de base monte de 5,62 % à 5,93 %, et le lift est un rapport à cette base. Le **risque absolu** de ces combinaisons ne baisse pas.

#### 7. Indicateurs et interprétation
Chacun a sa cellule markdown dans le notebook (sinon −2 points).

| Indicateur | Comment le lire |
|---|---|
| Lift d'une règle | « Cette combinaison est X fois plus souvent mortelle que la moyenne » |
| Confiance | « Parmi les accidents dans ces circonstances, X % ont fait au moins un tué » |
| Effectifs de la règle (`accidents_concernes`, `accidents_mortels`) | « X accidents présentent ces circonstances, dont Y mortels » ; Y ÷ X = la confiance |
| Mortalité de base | « 5,75 % des accidents font au moins un tué : c'est le point de comparaison » |
| Balayage du support | « Au-dessus de 0,0575, aucune règle vers la mortalité ne peut exister » |

#### 8. Livrables
- `src/q2_frequent_patterns.py` : fonctions avec l'en-tête `# Fonction / # Input / # Output`.
- `notebooks/06_requete_motifs_frequents.ipynb`.
- `tracer_regles_mortalite()` ajoutée **en fin** de `src/visualization.py`, selon `repartition.md:84`.
- Pour le dashboard : `data/final/q2_regles_mortalite.csv` (77 règles, avec `accidents_concernes` et `accidents_mortels` depuis la PR #33) et `q2_balayage_support.csv`.

#### 9. Limites à annoncer
- ⚠️ **Une règle d'association est une co-occurrence, jamais une cause.** Aucune des 77 règles n'établit de causalité.
- ⚠️ **Biais d'exposition, et il se voit.** « Chaussée=Normale » et « Météo=Normale » figurent parmi les règles les **plus** mortelles. Il serait absurde d'en conclure qu'une chaussée sèche tue : la plupart des accidents se produisent par temps normal, et surtout **c'est par bon temps que l'on roule vite**. Le facteur réel — la vitesse — est absent des items, et ces deux items en portent l'empreinte.
- **Variable manquante** : `vma` n'est pas dans les items. L'ajouter demande de la discrétiser, donc une décision (§10).
- **Grain accident** : « mortel » signifie « au moins un usager tué », pas la gravité de chaque personne.
- **Règles non indépendantes** : « Zone=Hors agglomération » apparaît dans la plupart, souvent avec des items redondants. Un filtrage des règles non maximales raccourcirait la liste sans rien perdre — non fait.
- Pas de donnée de trafic : les items ne sont pas rapportés à l'exposition.

#### 10. À trancher en séance
Les points 1, 3, 4 et 5 sont ✅ **tranchés le 30/11** par D-033, validée en séance ; le point 2 l'a été le 26/11 :

1. **La question du §1 est-elle la bonne ?** Elle a été posée en **hypothèse**, l'étape 8 n'étant pas rédigée quand le module a été écrit. Tout est paramétré pour qu'une reformulation ne coûte qu'un changement de valeur. → **oui**, retenue telle quelle.
2. **Seuil de support** : option B du §4 ? → ✅ **Tranché le 26/11** : D-027 (0,01) validée en séance.
3. **Ajouter `vma` aux items ?** *Proposé : oui, en 4 ou 5 tranches.* C'est probablement le facteur sous-jacent de plusieurs règles et cela traiterait l'artefact du §9. Coût : une décision de discrétisation de plus. → **non** : trop coûteux avant le gel du 02/12 ; gardée comme limite annoncée et prolongement possible.
4. **`config.yaml`** : `pattern_mining.min_support` et `min_confidence` valent toujours `null`, alors que Q2 utilise ses propres constantes. *Proposé : y reporter 0,01 et 0,0, ou retirer les clés.* Deux sources de vérité finiront par diverger. → **0,01 et 0,0 reportés** dans `config.yaml`, avec un test d'égalité aux constantes du module.
5. **Territoire** : D-003. *D-003, validée le 26/11, ne vise que les cartes et le clustering (Q4) ; Q3 a retenu la France entière (D-028). Reste à dire si Q2 fait de même.* → **France entière**.

---

### Fiche Q3 — Prévision temporelle

**Statut** : ✅ validée le 26/11 : les points du §10 sont tranchés par D-028 à D-030, validées en séance · **Pilote** : Richard · **Copilote** : Clément · **Barème** : la partie temporelle des 4 points « temporel / spatial »

#### 1. Question
**Combien d'accidents corporels faut-il attendre chaque mois de 2026 en France, et avec quelle marge d'incertitude ?**

*À quoi cela sert* : repérer à l'avance les mois à risque, pour programmer la prévention et les contrôles routiers.

#### 2. Données
- **Source** : `data/processed/accidents.parquet`, colonne `date`. Une ligne = un accident.
- **Série** : nombre d'accidents par mois, de janvier 2019 à décembre 2025, soit **84 mois**.
- **Jointures** : aucune, donc aucun risque de compter un accident plusieurs fois.
- **Territoire** : **France entière** (D-028), comme Q1 et Q2. La raison de D-003 (échelle des cartes, distances) ne s'applique pas à une série temporelle.

| Mesuré le 25/11 | France entière | Métropole |
|---|---|---|
| Accidents sur 2019-2025 | 382 721 | 361 593 |
| Mois le plus bas | 1 208 (avril 2020) | 1 119 (avril 2020) |
| Mois le plus haut | 5 865 (juin 2021) | 5 613 (juin 2021) |

Les chiffres de la suite portent sur la France entière.

#### 3. Ce que montre déjà la série
- **Une saisonnalité nette** (hors 2020-2021) : juin est 15 % au-dessus d'un mois moyen, février 17 % en dessous. Août baisse de 7 % entre deux périodes hautes.
- **Un niveau stable depuis 2022** : entre 54 402 et 55 302 accidents par an.
- **Une rupture en 2020**. Écart par rapport au même mois des années 2019 et 2022-2025 :

| Mars 2020 | Avril | Mai | Juin | Novembre | Décembre |
|---|---|---|---|---|---|
| −41 % | −73 % | −32 % | −18 % | −33 % | −10 % |

#### 4. Décision à prendre : comment traiter 2020 (complète D-016)

| Option | Pour | Contre |
|---|---|---|
| A. Ne rien faire | simple | avril 2020 fausse la saisonnalité apprise |
| B. Retirer 2020 | efface l'anomalie | crée un trou de 12 mois et supprime des mois normaux (juillet à septembre) |
| **C. Une variable indicatrice par mois de confinement** : mars, avril, mai et novembre 2020 | garde la série complète ; l'effet de chaque mois est mesuré et expliqué | 4 paramètres de plus pour 84 observations |

**Choix proposé : C.** Une seule variable commune ne conviendrait pas, car l'effet va de −32 % à −73 %. Ces variables valent 0 en 2026 : on suppose qu'il n'y aura pas de nouveau confinement. Les autres mois atypiques (juin et décembre 2020, début 2021) ne sont pas corrigés, et on le signale.

#### 5. Méthode
1. **Construire** la série mensuelle et vérifier que les 84 mois sont présents.
2. **Décomposer** en tendance, saisonnalité et résidu.
3. **Tester la stationnarité** (test ADF) et lire les graphiques ACF et PACF.
4. **Point de comparaison** : la prévision naïve saisonnière, « même mois que l'année précédente ».
5. **Modèle** : SARIMA de période 12 avec les variables du §4 (`SARIMAX` de statsmodels). L'ordre est choisi par AIC dans une petite grille, **sur 2019-2024 seulement**. L'AIC n'est comparé qu'entre modèles de même différenciation.
6. **Contrôler les résidus** : il ne doit pas y rester d'autocorrélation (test de Ljung-Box).
7. **Évaluer**, puis réentraîner sur 2019-2025 et prévoir 2026.

*Pourquoi SARIMA* : il traite tendance et saisonnalité, donne un intervalle d'incertitude et reste explicable à l'oral. Avec 84 points, un réseau de neurones risquerait surtout de sur-apprendre.

#### 6. Évaluation
- **Test final** : entraînement 2019-2024, prévision de 2025. L'année 2025 ne sert pas à choisir le modèle.
- **Validation glissante** : prévoir 2023 puis 2024, avec les seules années antérieures.
- **Mesures** : MAE (en accidents par mois), RMSE (pénalise les grosses erreurs), MAPE (en %).
- **Intervalle** : compter combien des 12 mois de 2025 tombent dans l'intervalle à 95 %.

Score à battre, celui de la prévision naïve saisonnière :

| Année prévue | MAE | RMSE | MAPE |
|---|---|---|---|
| 2023 | 264 | 309 | 5,8 % |
| 2024 | 319 | 363 | 6,9 % |
| **2025** | **166** | **193** | **3,6 %** |

**Règle de décision** : on retient SARIMA s'il a une MAE plus faible en 2025 **et** en moyenne sur 2023-2024. Sinon, on retient la prévision naïve et on le dit. La barre de 2025 est haute, parce que 2025 ressemble beaucoup à 2024.

#### 7. Indicateurs et interprétation
Chacun aura sa cellule markdown dans le notebook (sinon −2 points).

| Indicateur | Comment le lire |
|---|---|
| Accidents prévus par mois en 2026 | « En juin 2026, on attend environ X accidents corporels » |
| Intervalle à 95 % | « Si le modèle est bon, la valeur réelle doit y tomber environ 95 fois sur 100 » |
| Profil saisonnier | « Juin compte 15 % d'accidents de plus qu'un mois moyen » |
| Effet des confinements | « En avril 2020, environ X accidents de moins qu'attendu » |
| MAE et MAPE | « Le modèle se trompe en moyenne de X accidents par mois, soit Y % » |

#### 8. Livrables
- `src/q3_forecasting.py` : fonctions avec l'en-tête `# Fonction / # Input / # Output`.
- `notebooks/07_requete_temporelle_prevision.ipynb`.
- `src/evaluation.py` : MAE, RMSE, MAPE et couverture d'intervalle, partagés par les requêtes.
- `tracer_prevision()`, `tracer_profil_saisonnier()`, `tracer_decomposition()` et `tracer_acf_pacf()`, ajoutées **en fin** de `src/visualization.py`.
- Pour le dashboard : `data/final/q3_serie_mensuelle.csv`, `q3_prevision_2026.csv`, `q3_evaluation.csv`, `q3_profil_saisonnier.csv` et `q3_effets_confinement.csv`.

#### 9. Limites à annoncer
- Série courte : 7 cycles annuels, dont un très perturbé.
- Pas de donnée de trafic : on prévoit un **nombre** d'accidents, pas un **risque** par kilomètre.
- Pas de calendrier (nombre de week-ends, jours fériés, vacances) ni de météo.
- La prévision suppose un contexte inchangé. Elle décrit une régularité, pas une cause.

#### 10. À trancher en séance
Les quatre points sont ✅ **tranchés le 26/11** par D-028, validée en séance :

1. **Série** : accidents seuls, ou aussi les tués ? → **accidents seuls**. Les tués, environ 278 par mois, sont plus bruités ; ils restent un prolongement possible.
2. **Année 2020** : option C du §4 ? → **oui**, une indicatrice par mois de confinement.
3. **Territoire** : D-003 ? → **France entière** (§2).
4. **`config.yaml`** : `forecasting.frequency: "M"` n'est plus accepté par pandas 3 dans `resample`. → **`"MS"`** (début de mois), appliqué.

### Fiche Q4 — Clustering spatial

**Statut** : ✅ validée le 30/11 : méthode HDBSCAN (D-031), points du §10 tranchés par D-034 · **Pilote** : Clément · **Copilote** : Richard · **Barème** : partie spatiale des 4 points « temporel / spatial »

#### 1. Question
**Les accidents corporels se concentrent-ils dans des zones précises de métropole, et la part d'accidents mortels varie-t-elle entre ces zones ?**

Q4 décrit la densité spatiale des accidents et leur mortalité observée. Le nombre d'accidents dans une zone est un volume, pas une mesure du risque routier.

#### 2. Données
- **Source** : `data/processed/accidents.parquet`, colonnes `lat`, `long`, `dep`, `accident_mortel` et `coordonnees_suspectes`. Une ligne = un accident (D-011).
- **Période** : 2019-2025 (D-002), sans jointure.
- **Territoire** : métropole seulement (D-003).
- **Exclusion** : `coordonnees_suspectes == True` (D-014). Sur les 361 593 accidents métropolitains, **4** sont exclus ; il en reste **361 589**, dont **20 384** mortels. La mortalité de base après exclusion est **5,6373 %**, soit **5,64 %**.

#### 3. Ce que montrent déjà les données

La courbe des distances au 5e voisin a été calculée sur les 361 589 points valides. Ses quantiles sont très étalés :

| Distance au 5e voisin | 50e centile | 75e centile | 90e centile | 95e centile | 99e centile |
|---|---:|---:|---:|---:|---:|
| km | 0,1891 | 0,8175 | 2,0389 | 2,8830 | 4,6841 |

Quatre réglages DBSCAN ont été mesurés sur le jeu complet. Pour la silhouette, jusqu'à 1 500 points non-bruités par réglage ont été tirés avec `random_seed: 42` ; le bruit n'entre pas dans ce score. Comme l'échantillon ne contient que des points non-bruités, les points comparés peuvent différer entre réglages. La référence « étiquettes permutées » conserve les mêmes coordonnées et la même fréquence des étiquettes de chaque échantillon, mais attribue celles-ci au hasard. Elle sert de repère exploratoire pour la silhouette, pas de modèle de référence pour le nombre de clusters ou le bruit.

| `eps_km` | `min_samples` | Clusters | Bruit | Silhouette | Référence permutée | Temps DBSCAN | RSS supplémentaire | Plus grand cluster |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0,10 | 5 | 7 460 | 59,33 % | −0,1654 | −0,5019 | 16,06 s | 100,1 MiB | 38 804 |
| 0,1891 | 5 | 5 526 | 45,70 % | −0,1656 | −0,6628 | 16,71 s | 129,0 MiB | 84 472 |
| **0,30** | **5** | **4 313** | **37,16 %** | **−0,0762** | **−0,7824** | **18,42 s** | **145,6 MiB** | **95 493** |
| 0,1891 | 10 | 2 210 | 57,73 % | −0,2203 | −0,7570 | 17,17 s | 63,0 MiB | 72 761 |

Les temps et RSS sont des mesures exploratoires sur cette machine, pas des garanties. Le RSS supplémentaire est mesuré pendant DBSCAN, après chargement du tableau de coordonnées ; le tableau lui-même occupe environ 5,52 MiB.

Le réglage provisoire `eps_km=0,30`, `min_samples=5` a le meilleur score de silhouette testé, mais **−0,0762 est négatif et proche de zéro**. Les quatre scores sont négatifs. Le candidat produit aussi un cluster de 95 493 accidents. Pour les 126 clusters d'au moins 100 accidents, la mortalité médiane est 1,89 % (min.-max. : 0-6,34 %) ; seuls 4 dépassent la base de 5,64 %. Le plus grand cluster compte 938 accidents mortels sur 95 493, soit 0,982 %. Ces mesures illustrent que volume et part mortelle ne racontent pas la même chose ; elles ne mesurent pas un risque par usager ou par kilomètre.

**L'échantillonnage aléatoire n'est pas neutre ici.** Sur 30 000 points (8,3 %, graine 42), les distances au 5e voisin étaient de 0,8859 km au 50e centile et 3,8753 km au 75e, environ 4,7 fois celles du jeu complet. Pour `eps_km=0,1891` et `min_samples=5`, l'échantillon donnait 420 clusters et 86,49 % de bruit, contre 5 526 clusters et 45,70 % sur les données complètes. Le DBSCAN complet a pris environ 19 s, contre 1,15 s sur l'échantillon : le gain de temps ne justifie pas le biais observé.

#### 4. Décisions
- **Périmètre** : métropole et exclusion des coordonnées suspectes, conformément à D-003 et D-014.
- **Distance** : DBSCAN avec `metric="haversine"`, coordonnées latitude/longitude converties en radians et `eps=eps_km/6371`.
- **Paramètres à valider** : proposer `eps_km=0,30` et `min_samples=5`, car cette combinaison obtient le meilleur score de silhouette et la plus faible part de bruit parmi les quatre réglages mesurés. Ce choix reste provisoire : silhouette faible et très grand cluster invitent à la prudence.
- **Échelle** : conserver les 361 589 accidents pour le clustering final. Les mesures montrent qu'un échantillon aléatoire modifie fortement le nombre de clusters et la part de bruit ; le calcul complet reste praticable dans le benchmark exploratoire.

#### 5. Méthode
1. Charger les cinq colonnes du §2 et filtrer le périmètre métropolitain.
2. Exclure les lignes où `coordonnees_suspectes` vaut `True`, puis contrôler l'effectif restant.
3. Examiner la courbe des distances au 5e voisin et comparer plusieurs couples `eps_km` / `min_samples`, en documentant le nombre de clusters, le bruit, la silhouette, le temps et la mémoire.
4. Appliquer DBSCAN aux coordonnées en radians avec la distance haversine. `min_samples` compte le point lui-même. Ne pas échantillonner le calcul final.
5. Pour chaque cluster hors bruit, calculer un centroïde sphérique et agréger le nombre d'accidents, le nombre d'accidents mortels et leur part. Le choix du centroïde sphérique est celui du code actuel, confirmé le 30/11 (D-034).
6. Contrôler que les clusters et le bruit couvrent exactement les accidents retenus, sans perte ni doublon, puis écrire les tables du §8.

#### 6. Évaluation
- **Nombre de clusters** et **part de bruit** : mesurés sur les 361 589 accidents, pour comparer les réglages.
- **Silhouette** : distance haversine, sur 1 500 points non-bruités tirés avec la graine 42. Le score proche de zéro du candidat indique une séparation peu nette ; la silhouette ne suffit donc pas à valider le résultat.
- **Référence** : silhouette après permutation aléatoire des étiquettes sur les points de l'échantillon, en conservant la distribution des tailles de clusters. Pour le candidat, la silhouette mesurée (−0,0762) est supérieure à cette référence (−0,7824), mais demeure négative et faible. La référence ne compare pas le nombre de clusters ni le bruit.
- **Sensibilité et passage à l'échelle** : les quatre réglages du §3 ont été exécutés sur toutes les données. Le calcul complet d'une seule configuration a pris 16 à 20 s et ajouté 63 à 146 MiB de RSS. Le calcul exact des voisins nécessaire à la courbe a pris 178,9 s ; il ne sera pas relancé à chaque exécution de la requête.

#### 7. Indicateurs et interprétation
Chaque indicateur aura une cellule markdown explicative dans le notebook (sinon −2 points).

| Indicateur | Comment le lire |
|---|---|
| `cluster` | Identifiant technique du groupe, sans ordre de danger. |
| `lat`, `long` | Centroïde sphérique du cluster ; choix confirmé le 30/11 (D-034). |
| `nombre_accidents` | Volume d'accidents observés dans le cluster, pas son risque. |
| `nombre_accidents_mortels` | Nombre d'accidents ayant entraîné au moins un tué. |
| `taux_mortalite_accidents_pct` | Accidents mortels ÷ accidents du cluster × 100 ; à comparer aux **5,64 %** de base métropolitaine et à lire avec l'effectif. |
| Part de bruit | Part des accidents valides étiquetés `-1` ; ils restent dans le dénominateur de cette part, mais sont exclus du calcul de silhouette. |
| Silhouette | Cohésion/séparation spatiale ; un score proche de zéro signale des clusters peu séparés. |
| Nombre de clusters | Nombre de groupes détectés pour un réglage donné ; dépend de `eps_km` et `min_samples`. |

#### 8. Livrables
- `src/q4_spatial_clustering.py` : paramètres documentés, fonctions avec l'en-tête `# Fonction / # Input / # Output`, `executer_q4()`, `verifier_q4()`, `ecrire_resultats()` et exécution directe.
- `notebooks/08_requete_spatiale_clustering.ipynb`, appelant le module et expliquant chaque indicateur.
- Métriques silhouette et part de bruit dans `src/evaluation.py`, avec leurs tests dans `tests/test_evaluation.py`.
- `tests/test_q4_spatial_clustering.py` sur des données synthétiques, sans téléchargement ; tests ajoutés à `.github/workflows/tests.yml`.
- Graphiques Q4 ajoutés à la fin de `src/visualization.py`, sans modifier les fonctions existantes ; avec Plotly 7.1.0, utiliser `px.scatter_map` ou `px.density_map`. *28/11 : la carte passe à `px.scatter_geo`, qui s'affiche hors ligne et sans WebGL (cf. `stack_technique.md`).*
- Pour le dashboard, sans modifier `dashboard/app.py` :
  - `data/final/q4_clusters.csv` : une ligne par cluster, avec exactement `cluster`, `lat`, `long`, `nombre_accidents`, `nombre_accidents_mortels`, `taux_mortalite_accidents_pct` ;
  - `data/final/q4_evaluation.csv` : colonnes `métrique`, `valeur`.
  Les deux CSV seront écrits avec des fins de ligne LF ; l'onglet Q4 lit ces tables automatiquement.

#### 9. Limites à annoncer
- Les données ne contiennent pas le trafic ni les kilomètres parcourus : ni le nombre d'accidents ni leur part mortelle ne donnent le risque routier d'un lieu.
- Une mortalité par cluster est une proportion d'accidents, pas une causalité ; toujours la présenter avec son effectif et la base de 5,64 %.
- DBSCAN utilise une densité et un rayon uniques. Les densités routières varient fortement ; les grands clusters peuvent réunir de vastes zones, et le bruit n'est pas une catégorie d'accident.
- La silhouette du réglage provisoire est faible. Le clustering décrit les paramètres choisis, il ne prouve pas l'existence de « points noirs » pertinents pour la prévention.
- L'exclusion de D-014 évite que des coordonnées suspectes créent des groupes artificiels ; elle n'améliore pas les coordonnées ni ne garantit la précision des autres.

#### 10. À trancher en séance
Les points 1, 3, 4 et 5 sont ✅ **tranchés le 30/11** par D-034, le point 2 par D-031, validées en séance :

1. **Question du §1** : cette formulation, qui distingue concentration et gravité observée, répond-elle à la requête ? → **oui**.
2. **Paramètres** : valider `eps_km=0,30`, `min_samples=5` malgré une silhouette de −0,0762 et un groupe de 95 493 accidents, ou demander d'autres réglages / une méthode adaptée aux densités variables ? `config.yaml` contient ces valeurs avec la mention `[À VALIDER]`. → **HDBSCAN** (D-031), `min_cluster_size=100`, `min_samples=5`.
3. **Référence d'évaluation** : conserver la permutation aléatoire des étiquettes comme repère de silhouette, ou définir une autre référence spatiale ? → **la permutation**, conservée.
4. **Centre du cluster** : confirmer le centroïde sphérique utilisé par le code, ou préférer une moyenne arithmétique des latitudes/longitudes ? → **centroïde sphérique**.
5. **Bruit et petits effectifs** : confirmer que le bruit est exclu de `q4_clusters.csv` mais compté dans l'évaluation, et que les taux de tous les clusters sont publiés avec leurs effectifs, sans seuil de taille caché ? → **oui**, confirmé.

#### Mesures complémentaires pour le §10 (Richard, copilote, 27/11)

Mesurées avec le module de la PR #41 et l'échantillonneur de `src/evaluation.py` (1 500 points, graine 42), sans rien modifier au code de Q4.

- **Les points seuls n'expliquent pas la silhouette négative.** Dans l'échantillon, 297 points sur 1 500 (19,8 %) sont les seuls représentants de leur cluster, et `silhouette_score` leur attribue 0 par convention. Sans eux, la silhouette passe de −0,0762 à **−0,0950** : le score négatif vient bien des clusters eux-mêmes.
- **Sur les 126 clusters d'au moins 100 accidents** (180 450 accidents, le reste étant traité comme bruit), la silhouette devient **+0,2986**. Les grands clusters sont donc séparés ; ce sont les milliers de petits groupes qui tirent le score vers le bas. Le cluster parisien pèse alors 52,9 % des accidents retenus.
- **Conséquence proposée pour le point 5** : publier toutes les tables telles quelles, mais **présenter** les clusters d'au moins 100 accidents. C'est le réglage par défaut du dashboard depuis le 27/11 (curseur réglable dans l'onglet Q4). Ce seuil reste une décision d'affichage : il ne change ni le calcul ni `q4_clusters.csv`.
- **Limite** : la silhouette +0,30 est calculée après avoir écarté les petits clusters, donc sur un regroupement plus favorable que celui de DBSCAN. On peut la citer comme description des grands clusters, pas comme une validation de DBSCAN.
- **HDBSCAN, pour comparaison** (`sklearn.cluster.HDBSCAN`, distance haversine, `min_cluster_size=100`, `min_samples=5`, sur les mêmes 361 589 accidents, mesure exploratoire hors du module) :

  | Méthode | Clusters | Bruit | Plus grand cluster | Silhouette (1 500 points, graine 42) | Temps |
  |---|---:|---:|---:|---:|---:|
  | DBSCAN, `eps_km=0,30`, `min_samples=5` (PR #41) | 4 313 | 37,16 % | 95 493 | −0,0762 | ≈ 18 s |
  | DBSCAN, mêmes réglages, clusters d'au moins 100 accidents seulement | 126 | 50,1 % | 95 493 | +0,2986 | — |
  | **HDBSCAN**, `min_cluster_size=100`, `min_samples=5` | **653** | **33,04 %** | **10 034** | **+0,5158** | **39,3 min** |

  HDBSCAN adapte la densité à chaque zone : il ne fusionne plus l'agglomération parisienne en un seul cluster (le plus grand passe de 95 493 à 10 034 accidents), classe moins d'accidents en bruit et obtient une silhouette nettement positive. **Coût** : 39 minutes par réglage sur cette machine (temps quasi quadratique : 4 s pour 10 000 points, 58 s pour 40 000), contre 18 s pour DBSCAN. Un seul réglage a été mesuré, et ses clusters n'ont pas encore été analysés (mortalité, localisation).
- **Pour le point 2**, deux options réalistes avant le gel du 02/12 : **(a)** garder DBSCAN et présenter les clusters d'au moins 100 accidents, avec le cluster parisien comme limite annoncée ; **(b)** passer Q4 à HDBSCAN : `q4_spatial_clustering.py` et le notebook 08 à adapter par Clément, environ 40 minutes par exécution, et les mêmes tables `data/final/q4_*.csv` (le dashboard n'a rien à changer). Le choix revient à la séance.

#### Bascule vers HDBSCAN (Richard, 28/11, en l'absence de Clément)

Clément étant indisponible, l'option (b) a été réalisée pour lui, en gardant sa méthode et son code. Le choix est proposé en **D-031**, validée en séance le 30/11.

- **Code** : `q4_spatial_clustering.py` accepte `method: "dbscan"` ou `"hdbscan"` dans `config.yaml`, avec `min_cluster_size` pour HDBSCAN. La table d'évaluation porte `min_cluster_size` au lieu de `eps_km`, ce qui permet au dashboard de nommer la méthode. Tests ajoutés dans `tests/test_q4_spatial_clustering.py` et `tests/test_dashboard.py`. Avec `method: "dbscan"`, les tables de la PR #41 sont reproduites octet par octet.
- **Analyse des 653 clusters** (tous d'au moins 100 accidents, par construction) :

  | | DBSCAN, clusters ≥ 100 | HDBSCAN |
  |---|---:|---:|
  | Clusters | 126 | 653 |
  | Accidents dans ces clusters | 180 450 | 242 106 |
  | Accidents mortels dans ces clusters (sur 20 384) | 2 600 | 10 782 |
  | Mortalité médiane d'un cluster | 1,89 % | 3,22 % (max. 27,83 %) |
  | Clusters au-dessus de la base de 5,64 % | 4 | 241 (72 964 accidents, 6 713 mortels) |
  | À moins de 30 km de Paris | 10 clusters | 272 clusters, 61 177 accidents, 0,99 % mortels |

- **Les 241 clusters « plus mortels » ne sont pas des points noirs.** Leur rayon médian (distance médiane d'un accident au centre de son cluster) est de **5,23 km** (90ᵉ centile 11,5 km), contre **0,63 km** (90ᵉ centile 3,0 km) pour les autres. Sur les 653 clusters, la corrélation de Spearman entre ce rayon et la mortalité vaut **0,855** :

  | Rayon médian du cluster | Clusters | Accidents | Part de mortels |
  |---|---:|---:|---:|
  | moins de 2 km | 353 | 84 534 | 1,58 % |
  | 2 à 5 km | 165 | 106 193 | 4,83 % |
  | 5 à 10 km | 99 | 39 849 | 7,56 % |
  | plus de 10 km | 36 | 11 530 | 11,38 % |

  Exemples : le cluster le plus mortel (centre 50,36 N, 3,46 E, département 59) compte 212 accidents dont 27,8 % mortels, sur un rayon de 7,9 km ; un cluster autour de Toulouse réunit 3 585 accidents à 7,39 %, sur un rayon de 5,9 km et trois départements.
- **Lecture proposée** : plus une concentration d'accidents est dense, moins ses accidents sont mortels. C'est cohérent avec Q1 (Spearman −0,67 entre accidents par habitant et mortalité des départements) et avec la mortalité hors agglomération (10,4 % contre 3,0 %). Un cluster étendu couvre une zone, pas un lieu précis.
- **Le hors agglomération n'explique qu'une partie de l'écart** (colonne `agg`, mesurée le 28/11) : la part d'accidents hors agglomération est de 28,1 % dans les clusters de moins de 2 km, 26,5 % de 2 à 5 km, 44,6 % de 5 à 10 km et 56,3 % au-delà de 10 km. Les clusters de 2 à 5 km sont donc aussi urbains que les plus compacts, mais trois fois plus mortels (4,83 % contre 1,58 %). D'autres facteurs, non mesurés ici (vitesse, type de route, trafic), entrent en jeu.
- **Limites** : le rayon dépend de la densité locale, donc ce lien décrit la structure spatiale des accidents, pas un risque par kilomètre ou par usager. Un seul réglage HDBSCAN a été calculé, faute de temps (40 à 70 min chacun). La sensibilité à `min_cluster_size` reste à mesurer si l'équipe le demande.
- **Reproductibilité** : le notebook 08, réexécuté le 28/11 (41 min), écrit des `data/final/q4_*.csv` **identiques octet par octet** à ceux du calcul exploratoire. HDBSCAN est déterministe sur ces données.
