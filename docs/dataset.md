# Étude du dataset — Accidents corporels de la circulation routière (BAAC)

> 🎯 **Périmètre retenu (D-002, 18/11/2026) : années 2019 à 2025**, soit 7 ans et 28 fichiers. Les informations sur 2005-2018 qui figurent ci-dessous (§2, §4, §8) sont conservées **pour mémoire** : elles justifient ce choix.
>
> Document de référence de l'équipe. Tout ce qui est marqué **✅ vérifié** a été constaté directement sur les fichiers téléchargés les **17 et 18/11/2026**. Ce qui est marqué **📄 notice** provient de la notice officielle. Ce qui est marqué **🔎 à vérifier** sera contrôlé à l'étape 3 (exploration initiale).

---

## 1. Provenance officielle

| | |
|---|---|
| **Producteur** | ONISR — Observatoire national interministériel de la sécurité routière |
| **Diffuseur** | Ministère de l'Intérieur, sur **data.gouv.fr** |
| **Page** | [Bases de données annuelles des accidents corporels de la circulation routière — Années de 2005 à 2025](https://www.data.gouv.fr/fr/datasets/bases-de-donnees-annuelles-des-accidents-corporels-de-la-circulation-routiere-annees-de-2005-a-2025/) |
| **API (métadonnées)** | `https://www.data.gouv.fr/api/1/datasets/53698f4ca3a729239d2036df/` |
| **Licence** | Licence Ouverte / Open Licence (Etalab) : réutilisation libre avec citation de la source ✅ |
| **Dernière mise à jour** | 30/10/2026 (ajout de l'année 2025) ✅ |
| **Notice de référence** | « Description des bases de données annuelles… Années de 2005 à 2025 », ONISR, 21/10/2026 ✅ |

**Origine des données (📄 notice).** Pour chaque accident corporel, l'unité des forces de l'ordre (police, gendarmerie…) intervenue sur place remplit un **Bulletin d'Analyse d'Accident Corporel (BAAC)**. L'ensemble de ces bulletins forme le *fichier national BAAC*. La base open data en est un **extrait annuel, partiellement anonymisé** (avis CADA du 2 janvier 2012).

**Définitions officielles (📄 notice), indispensables pour interpréter les indicateurs :**
- **Accident corporel** : il survient sur une voie ouverte à la circulation publique, implique au moins un véhicule et fait au moins une victime ayant nécessité des soins.
- **Tué** : personne décédée sur le coup ou dans les **30 jours** qui suivent l'accident.
- **Blessé hospitalisé** : victime hospitalisée **plus de 24 h**.
- **Blessé léger** : victime soignée, mais pas hospitalisée plus de 24 h.
- **Indemne** : personne impliquée qui n'a besoin d'aucun soin.

➡️ Les **accidents purement matériels ne figurent pas** dans la base.

---

## 2. Années disponibles

| Période | Contenu | Remarque |
|---|---|---|
| **2005 → 2025** | 4 fichiers CSV par an | 21 années disponibles ✅, dont **2019 → 2025 retenues** (D-002) |
| 2009 → 2025 | Fichier complémentaire « véhicules immatriculés » | Âge du véhicule, code CNIT, motorisation ✅ |
| 2005-2010 et 2006-2011 | Anciennes bases **agrégées** | Obsolètes : remplacées par les bases annuelles, **à ignorer** |

**Couverture géographique (📄 notice) :**
- France métropolitaine ;
- DOM (Guadeloupe, Martinique, Guyane, La Réunion, et Mayotte depuis 2012) ;
- autres territoires d'outre-mer (Saint-Pierre-et-Miquelon, Saint-Barthélemy, Saint-Martin, Wallis-et-Futuna, Polynésie, Nouvelle-Calédonie) **seulement depuis 2019**.

---

## 3. Structure : 4 tables reliées

Chaque année est découpée en **4 rubriques** (📄 notice) :

| Table | Grain (1 ligne = …) | Contenu |
|---|---|---|
| **CARACTÉRISTIQUES** | 1 accident | Quand, où et dans quelles conditions (date, heure, lumière, météo, collision, commune, GPS) |
| **LIEUX** | ⚠️ 1 **voie** concernée par l'accident (1 à 5 lignes par accident, cf. ci-dessous) | Type de route, profil, tracé, état de surface, infrastructure, vitesse max autorisée |
| **VÉHICULES** | 1 véhicule impliqué | Catégorie, obstacle heurté, point de choc, manœuvre, motorisation |
| **USAGERS** | 1 personne impliquée | Place, catégorie d'usager, **gravité**, sexe, année de naissance, motif du trajet, équipements de sécurité |

### Relations (modèle en étoile autour de l'accident)

```
                 ┌──────────────────┐
                 │ CARACTERISTIQUES │  1 ligne / accident
                 │   PK: Num_Acc    │
                 └────────┬─────────┘
     1 ── N (⚠️ pas 1-1)  │        1 ── N
        ┌─────────────────┼──────────────────┐
┌───────▼──────┐                    ┌────────▼────────┐
│    LIEUX     │                    │    VEHICULES    │  1 ligne / véhicule
│ FK: Num_Acc  │                    │  FK: Num_Acc    │
└──────────────┘                    │  PK: id_vehicule│
                                    └────────┬────────┘
                                             │ 1 ── N
                                    ┌────────▼────────┐
                                    │     USAGERS     │  1 ligne / usager
                                    │  FK: Num_Acc    │
                                    │  FK: id_vehicule│
                                    │  PK: id_usager* │
                                    └─────────────────┘
```

- `Num_Acc` relie les 4 tables (📄 notice ✅).
- `id_vehicule` relie un usager à son véhicule. **Un piéton est rattaché au véhicule qui l'a heurté** (📄 notice).
- `id_vehicule` est présent dans les 7 années du périmètre ✅. Il n'existait pas avant 2019, ce qui fait partie des raisons du choix de 2019 comme borne de départ.
- \* `id_usager` est **absent en 2019 et 2020** et présent à partir de 2021 ✅ (en-têtes des 28 fichiers vérifiés le 18/11). ➡️ Pour 2019-2020, un identifiant d'usager devra être fabriqué dans `data_cleaning.py`.
- ⚠️ **Relation accident ↔ lieux : 1 ↔ N, et non 1 ↔ 1** ✅. La notice parle du « lieu principal », mais en 2025 LIEUX compte **71 116 lignes pour 55 093 accidents** :

  | Lignes LIEUX par accident | 1 | 2 | 3 | 4 | 5 |
  |---|---|---|---|---|---|
  | Nombre d'accidents | 39 262 | 15 656 | 159 | 15 | 1 |

  Ce ne sont pas des doublons (0 ligne strictement identique) : un accident à une **intersection** a une ligne **par voie concernée**. Par exemple, l'accident `202500021876` (Marseille) a 5 lignes, une pour chaque rue (Canebière, Libération…). ➡️ **Une jointure naïve CARACTÉRISTIQUES × LIEUX gonfle le nombre d'accidents de 29 %.** Il faudra soit choisir une voie par accident, soit agréger (décision à prendre à l'étape 5).

  ⚠️ **Rupture de structure en 2023** ✅ (vérifié le 18/11 sur les 7 années) : jusqu'en 2022, LIEUX a **exactement une ligne par accident** ; le passage à plusieurs lignes par accident date de 2023.

  | Année | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
  |---|---|---|---|---|---|---|---|
  | Accidents (CARACTÉRISTIQUES) | 58 840 | 47 744 | 56 518 | 55 302 | 54 822 | 54 402 | 55 093 |
  | Lignes LIEUX | 58 840 | 47 744 | 56 518 | 55 302 | **70 860** | **70 248** | **71 116** |

  ➡️ Une analyse des LIEUX qui compte des lignes et non des accidents ferait apparaître une **fausse hausse d'environ 29 % en 2023**. La règle de l'étape 5 (une voie par accident, ou une agrégation) doit ramener les 7 années au même grain : 1 ligne = 1 accident.
- Intégrité des clés en 2025 ✅ : les 55 093 accidents de CARACTÉRISTIQUES se retrouvent tous dans LIEUX et dans VÉHICULES, sans orphelin.
- Un véhicule présent dans VÉHICULES mais absent d'USAGERS correspond à un **conducteur en fuite non créé** dans la base (📄 notice : 4 cas en 2025).

> 💡 **Conséquence importante pour nos analyses.** Selon la table choisie, on compte des choses différentes : des accidents (CARACTÉRISTIQUES), des véhicules ou des personnes (USAGERS). Une jointure maladroite **multiplie les lignes**. Par exemple, joindre USAGERS à CARACTÉRISTIQUES puis compter les lignes donne un nombre de *personnes impliquées*, pas un nombre d'accidents. Chaque indicateur devra préciser son **unité de compte**.

---

## 4. Formats des fichiers ✅ (constatés sur les fichiers réels)

Il y a une **rupture majeure en 2019** : la base a été refondue. **Notre périmètre (2019-2025) se trouve entièrement dans la colonne de droite** : les 28 fichiers ont le même séparateur, le même encodage et les mêmes colonnes ✅ (à deux exceptions près : `Accident_Id` en 2022 et `id_usager` absent en 2019-2020).

| Aspect | 2005 → 2018 | 2019 → 2025 |
|---|---|---|
| Séparateur | `,` | `;` |
| Guillemets | aucun | tous les champs entre `"` |
| Encodage | Latin-1 / ISO-8859-1 (caract. 2018) | UTF-8 (fichiers ASCII purs pour certaines tables) |
| Année `an` | 2 chiffres (`18`, `5` pour 2005) | 4 chiffres (`2025`) |
| Heure `hrmn` | entier `1505` | texte `"15:05"` |
| Latitude / longitude | entiers ×100 000 (`5055737` = 50,55737) | décimaux **à virgule** (`"48,8962100"`) |
| Département `dep` | 3 caractères (`590` = Nord, 59) | code INSEE (`"59"`, `"2A"`, `"971"`) |
| Commune `com` | 3 chiffres (sans le département) | code INSEE à 5 caractères (`"93053"`) |
| Colonne `gps` | présente (zone géographique) | supprimée |
| Équipements de sécurité | `secu` (1 code à 2 chiffres) | `secu1`, `secu2`, `secu3` |
| Nouvelles variables | — | `id_vehicule`, `vma`, `motor` (+ `id_usager` dès 2021) |
| Variable supprimée | `env1` (lieux) | — |
| Ordre des colonnes | différent | différent → **lire par nom, jamais par position** |

**Nommage des fichiers incohérent ✅** : `caracteristiques_2016.csv`, `caracteristiques-2019.csv`, `carcteristiques-2021.csv` (*sic*, faute de frappe), `caract-2023.csv`… ➡️ Les 28 URLs exactes sont listées dans `config/config.yaml` (section `source.files`), extraites de l'API le 18/11/2026.

**Volume :** entre 4,5 et 14 Mo par fichier, **~223 Mo** au total pour 2019-2025 ✅ (contre ~600 Mo pour 2005-2025). C'est largement manipulable en mémoire avec pandas.

---

## 5. Dictionnaire des variables (format 2019+)

Les codes complets de chaque modalité sont dans la notice officielle (§ « Liste complète des champs »). Ci-dessous : leur signification et leur intérêt pour le projet.

### 5.1 CARACTÉRISTIQUES (15 colonnes)

| Variable | Signification | Type | Dimension |
|---|---|---|---|
| `Num_Acc` | Identifiant de l'accident (année + n° d'ordre) | clé | — |
| `jour`, `mois`, `an` | Date | entier | ⏱ temporelle |
| `hrmn` | Heure et minute (`HH:MM`) | texte | ⏱ temporelle |
| `lum` | Luminosité : 1 plein jour, 2 crépuscule/aube, 3 nuit sans éclairage, 4 nuit éclairage éteint, 5 nuit éclairage allumé | catégorielle | 📊 analytique |
| `dep` | Département (code INSEE) | catégorielle | 🌍 spatiale |
| `com` | Commune (code INSEE) | catégorielle | 🌍 spatiale |
| `agg` | 1 hors agglomération / 2 en agglomération | catégorielle | 📊 / 🌍 |
| `int` | Type d'intersection (hors intersection, X, T, Y, giratoire, place, passage à niveau…) | catégorielle | 📊 |
| `atm` | Météo : 1 normale, 2 pluie légère, 3 pluie forte, 4 neige/grêle, 5 brouillard, 6 vent fort, 7 éblouissant, 8 couvert, 9 autre | catégorielle | 📊 |
| `col` | Type de collision : frontale, par l'arrière, par le côté, en chaîne, multiple, autre, sans collision | catégorielle | 📊 |
| `adr` | Adresse postale (texte libre, renseignée surtout en agglomération) | texte | 🌍 |
| `lat`, `long` | Coordonnées GPS (WGS84) | décimal | 🌍 spatiale |

### 5.2 LIEUX (18 colonnes)

| Variable | Signification |
|---|---|
| `catr` | Catégorie de route : autoroute, nationale, départementale, communale, hors réseau public, parking, métropole urbaine, autre |
| `voie`, `v1`, `v2` | Numéro de la route et ses indices |
| `circ` | Régime de circulation : sens unique, bidirectionnelle, chaussées séparées, voies à affectation variable |
| `nbv` | Nombre de voies |
| `vosp` | Voie réservée : piste cyclable, bande cyclable, voie réservée |
| `prof` | Profil : plat, pente, sommet de côte, bas de côte |
| `pr`, `pr1` | Point de repère (borne) et distance à ce point en mètres |
| `plan` | Tracé : rectiligne, courbe à gauche, courbe à droite, en S |
| `lartpc`, `larrout` | Largeur du terre-plein central et de la chaussée (en m) |
| `surf` | État de la surface : normale, mouillée, flaques, inondée, enneigée, boue, verglacée, corps gras |
| `infra` | Infrastructure : tunnel, pont, bretelle, voie ferrée, carrefour aménagé, zone piétonne, péage, chantier |
| `situ` | Situation : chaussée, bande d'arrêt d'urgence, accotement, trottoir, piste cyclable… |
| `vma` | Vitesse maximale autorisée (km/h) |

### 5.3 VÉHICULES (11 colonnes)

| Variable | Signification |
|---|---|
| `id_vehicule`, `num_veh` | Identifiant numérique du véhicule et code alphanumérique (`A01`, `B01`…) |
| `senc` | Sens de circulation |
| `catv` | Catégorie de véhicule (~40 codes : vélo, VL, VU, PL, motos par cylindrée, EDP, VAE…). Plusieurs codes sont **inutilisés depuis 2006** |
| `obs` / `obsm` | Obstacle fixe heurté (arbre, glissière, poteau…) / obstacle mobile (piéton, véhicule, animal) |
| `choc` | Point de choc initial |
| `manv` | Manœuvre principale avant l'accident (26 modalités) |
| `motor` | Motorisation : hydrocarbures, hybride, électrique, hydrogène, humaine |
| `occutc` | Nombre d'occupants (transport en commun uniquement) |

### 5.4 USAGERS (16 colonnes)

| Variable | Signification |
|---|---|
| `id_usager`, `id_vehicule`, `num_veh` | Identifiants |
| `place` | Place dans le véhicule (10 = piéton) |
| `catu` | 1 conducteur, 2 passager, 3 piéton |
| **`grav`** | **1 indemne, 2 tué, 3 blessé hospitalisé, 4 blessé léger**. C'est la variable cible naturelle. ⚠️ Les codes ne sont **pas ordonnés** par gravité |
| `sexe` | 1 masculin, 2 féminin |
| `an_nais` | Année de naissance. L'âge se déduit avec `an − an_nais` |
| `trajet` | Motif : domicile-travail, domicile-école, courses, professionnel, loisirs |
| `secu1..3` | Équipements utilisés : ceinture, casque, dispositif enfant, gilet, airbag, gants… |
| `locp`, `actp`, `etatp` | Piéton : localisation, action, seul ou en groupe |

### 5.5 Variables dérivées (créées par le projet, absentes des fichiers source)

Aucune ne vient des fichiers BAAC : elles sont **calculées**, et se régénèrent par
`python -m src.data_cleaning` puis `python -m src.feature_engineering`.

**Produites par `src/data_cleaning.py`** (étape 5) — tables `accidents` et `usagers` :

| Variable | Table | Type | Définition |
|---|---|---|---|
| `date_heure`, `date`, `heure` | accidents, usagers | datetime, Int64 | Reconstruites depuis `jour`, `mois`, `an` et `hrmn` |
| `jour_semaine` | accidents, usagers | Int64 | **0 = lundi** (convention pandas), 6 = dimanche |
| `age` | usagers | float64 | `date.dt.year − an_nais`, borné à [0 ; 110] ; hors bornes → manquant (D-013) |
| `est_tue` | usagers | bool | `grav == 2`. Gravité non renseignée → `False` (**D-018**) |
| `nb_vehicules`, `nb_usagers`, `nb_tues` | accidents | int64 | Comptages issus des tables VÉHICULES et USAGERS |
| `accident_mortel` | accidents | bool | `nb_tues > 0` |
| `nb_voies_accident` | accidents | int64 | Nombre de lignes LIEUX de l'accident avant réduction (D-011) |
| `nb_vehicules_sans_usager` | accidents | Int64 | Véhicules signalés sans usager rattaché (D-012) |
| `coordonnees_suspectes` | accidents | bool | Latitude hors fenêtre française, ou inversion lat/long probable (D-014) |
| `id_usager_reconstruit` | usagers | bool | `True` pour les 238 272 usagers de 2019-2020 dont l'identifiant a été fabriqué (D-010) |

**Produites par `src/feature_engineering.py`** (étape 9) — tables `accidents_features`
et `usagers_features`. Les découpages sont les propositions **D-020 à D-023** :

| Variable | Table | Type | Définition |
|---|---|---|---|
| `tranche_age` | usagers | catégorie **ordonnée** | 8 tranches, `0-17` à `75-110`, bornes fermées à droite, la première incluant 0. Identiques au constat 12 du notebook 04 (**D-020**) |
| `tranche_horaire` | les deux | catégorie **ordonnée** | 5 tranches lues dans les données : `Nuit (22h-05h)`, `Pointe du matin (06h-09h)`, `Milieu de journée (10h-15h)`, `Pointe du soir (16h-19h)`, `Soirée (20h-21h)` (**D-021**) |
| `est_weekend` | les deux | bool | Samedi ou dimanche. Le vendredi reste en semaine (**D-022**) |
| `est_jour_ferie` | les deux | bool | Un des 11 jours fériés légaux français, Pâques calculée par comput grégorien. Hors particularités d'Alsace-Moselle et d'outre-mer |
| `famille_vehicule` | usagers | catégorie | 9 familles regroupant les 32 codes `catv` : `Vélo ou EDP`, `Deux ou trois-roues motorisé`, `Quad`, `Voiture`, `Utilitaire`, `Poids lourd`, `Transport en commun`, `Engin spécial ou agricole`, `Autre ou indéterminé` (**D-023**). Un code imprévu vaut **manquant**, pas « Autre » |

⚠️ Les encodages propres à **une seule** requête ne sont pas ici : les transactions
d'Apriori vivent dans `q2_frequent_patterns.py`, la série mensuelle dans
`q3_forecasting.py`, les coordonnées en radians dans `q4_spatial_clustering.py`
(cf. `docs/repartition.md`).

---

## 6. Problèmes de qualité constatés ✅

| # | Problème | Où | Conséquence / traitement envisagé |
|---|---|---|---|
| Q1 | **Plusieurs codes pour « non renseigné »** : `-1`, `" -1"` (avec une espace), `0`, `.`, `""`, `"N/A"` | toutes tables | Les convertir en valeurs manquantes **variable par variable**. Attention : pour certaines variables, `0` est une vraie modalité (`vosp`, `infra`, `obs`…). |
| Q2 | Identifiants avec **espaces insécables** comme séparateurs de milliers : `"138 306 524"` | `id_vehicule`, `id_usager` | Retirer les espaces avant toute jointure, sinon les clés ne correspondent pas. |
| Q3 | **Retour à la ligne dans un nom de colonne** : `"id_vehicule\n"` | `vehicules-2025.csv` | Nettoyer systématiquement les noms de colonnes après lecture. |
| Q4 | **Clé renommée** : `Accident_Id` au lieu de `Num_Acc` | `carcteristiques-2022.csv` | Renommer avant de concaténer les années. |
| Q5 | **`;` à l'intérieur d'une adresse** (`"D15 ; PK 029.200"`) : 3 lignes en 2025 | `caract-2025.csv` | Sans risque avec un vrai lecteur CSV (champs entre guillemets), mais il **ne faut jamais découper les lignes à la main**. |
| Q6 | **Ligne vide finale** | `caract-2025.csv` | À supprimer à la lecture. |
| Q7 | **Décimales à virgule** pour lat/long, `lartpc` et `larrout` | 2019+ | Paramétrer le séparateur décimal à la lecture. |
| Q8 | Zéros de tête incohérents : `jour="5"` mais `mois="05"` (2023+), `mois="3"` (2020) | caract. | Convertir en entiers. |
| Q9 | Adresse non renseignée (`"N/A"`) : **2 079 accidents en 2025** (3,8 %) | `adr` | Sans gravité : on travaille avec lat/long. |
| Q10 | Base **brute, non corrigée des erreurs de saisie** (📄 notice) | tout | Contrôles de vraisemblance : coordonnées hors du territoire, âges impossibles… |
| Q11 | **`vma` aberrantes** : 3 accidents à **500 km/h**, d'autres à 1, 2 ou 5 km/h ; 4 250 `-1` (6 %) | LIEUX 2025 | Considérer comme manquantes les valeurs hors de l'ensemble des vitesses réglementaires. |
| Q12 | **Plusieurs lignes LIEUX par accident, mais seulement à partir de 2023** (cf. §3) | LIEUX 2023+ | Choisir une règle explicite avant toute jointure, pour que les 7 années aient le même grain. |
| Q13 | Codes sans zéro de tête en 2025 (`catv="7"`) alors que la notice écrit `07` | VÉHICULES | Comparer en **entiers**, jamais en texte. |
| **Q14** | 🔴 **`dep` change de convention en cours de période** ✅ : écrit **sans** zéro de tête en **2019** (`"1"`), **avec** de **2020 à 2025** (`"01"`). Les 9 premiers départements existent donc sous **deux écritures** → **116 modalités** au lieu d'une centaine (mesuré sur 2019-2025 le 18/11) | CARACTÉRISTIQUES | **Priorité haute.** `dep` est comparé en **texte** : un `groupby("dep")` compte l'Ain deux fois et la jointure INSEE (bonus +1) échoue **silencieusement** sur ces 9 départements. À harmoniser à l'étape 5. |
| **Q15** | **`mois` a le même défaut, mais à une autre date** ✅ : sans zéro de tête en **2019-2020**, avec de **2021 à 2025** → **21 modalités** pour 12 mois. `jour` n'est **pas** affecté (31 modalités sur les 7 années) | CARACTÉRISTIQUES | Faible : `mois` étant utilisé comme un **nombre**, `int("03") == int("3")` et le défaut s'annule. À ne jamais grouper en texte. |

| **Q16** | 🔴 **Latitudes et longitudes inversées sur 10 accidents** ✅ (mesuré sur 2019-2025 le 18/11) : Mayotte lue `45,16 / -12,79` au lieu de `-12,79 / 45,16`, Haute-Corse lue `9,44 / 42,68` au lieu de `42,68 / 9,44`, Martinique en 2019. **Seules 2 des 10 ont une latitude hors du territoire français** : les 8 autres passent un filtre de vraisemblance sans être détectées | CARACTÉRISTIQUES | **Important pour Q4.** Un filtre de vraisemblance sur la latitude est **insuffisant**. Il faut un contrôle de **cohérence point / département** (comparer chaque point à la médiane de son département, et tester si l'échange lat↔long le rapproche). 10 points suffisent à créer un faux « point noir » dans un DBSCAN. |
| Q17 | `voie` est du **texte libre**, pas un code : noms de rue et numéros mêlés (« Rue Edmond Locard », « BD PERIPHERIQUE INTERIEUR »), >14 000 modalités par année ✅ | LIEUX | Inutilisable comme clé ou comme catégorie. Non retenue pour nos 4 requêtes. |
| **Q18** | 🔴 **Le couple `(Num_Acc, num_veh)` n'est PAS unique dans VÉHICULES** ✅ : **112 lignes en collision** (106 en 2019, 4 en 2022, 2 en 2024). Exemple : l'accident `201900002640` a deux véhicules `A01`, d'`id_vehicule` 138301575 et 138301576. À l'inverse, **`id_vehicule` est unique** (653 712 valeurs distinctes pour 653 712 lignes) et couvre **100 % des usagers, sans aucun orphelin** | VÉHICULES ↔ USAGERS | **Joindre les usagers aux véhicules sur `id_vehicule`, jamais sur `(Num_Acc, num_veh)`** — ce couple multiplierait des lignes d'usagers. La notice suggère pourtant ce couple, mais c'est valable pour les années **antérieures à 2019** seulement, où `id_vehicule` n'existe pas. Notre périmètre étant 2019-2025, `id_vehicule` est toujours disponible. |
| **Q19** | 🔴 **Non-renseignés déguisés dans LIEUX** ✅ (mesuré le 20/11, notebook 03 §3) : `"(1)"` dans `pr` (54 073 lignes) et `pr1` (54 819 lignes) de 2019 à 2022 — c'est **−1 au format comptable d'Excel** (négatifs entre parenthèses), donc le code « PR non renseigné » ; et `"#VALEURMULTI"` (128) / `"#ERREUR"` (1) dans `nbv`, marqueurs d'erreur de tableur | LIEUX | Absents des codes de `config.yaml` : ils deviennent manquants par **échec de conversion**, sans règle explicite. À nommer dans D-009 (séance du 26/11). |
| **Q20** | **Milliers avec espace insécable dans des mesures** ✅ : `pr` et `pr1` écrivent `"1 000"`, `"3 900"` (même séparateur U+00A0 que les identifiants, Q2) | LIEUX | Corrigé le 20/11 dans `en_nombre()` (`src/data_cleaning.py`) : les blancs sont retirés avant conversion. Avant correction, **1 790 valeurs valides** étaient perdues. |

> 💡 **Comment Q18 a été trouvé** : la jointure de `data_cleaning.py` est protégée par `validate="many_to_one"`. pandas a donc **refusé** la jointure au lieu de multiplier silencieusement les lignes. C'est l'argument pour mettre `validate=` sur **toutes** les jointures du projet.

> ⚠️ Q13, Q14 et Q15 sont trois manifestations du **même problème de fond** : la convention d'écriture des codes n'est pas stable d'une année à l'autre. La règle à retenir pour tout le projet est celle de Q13 : **comparer et grouper les codes en entiers, jamais en texte** — sauf pour `dep`, qui contient `"2A"` et `"2B"` et ne peut donc pas être converti en entier. Pour lui, il faut une normalisation explicite (remplissage sur 2 ou 3 caractères).

**Volumes du périmètre complet 2019-2025 ✅** (chargés par `src/data_loading.py` le 18/11/2026) :

| Table | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | **Total** |
|---|---|---|---|---|---|---|---|---|
| CARACTÉRISTIQUES | 58 840 | 47 744 | 56 518 | 55 302 | 54 822 | 54 402 | 55 093 | **382 721** |
| LIEUX | 58 840 | 47 744 | 56 518 | 55 302 | 70 860 | 70 248 | 71 116 | **430 628** |
| VÉHICULES | 100 710 | 81 066 | 97 315 | 94 493 | 93 585 | 92 678 | 93 865 | **653 712** |
| USAGERS | 132 977 | 105 295 | 129 248 | 126 662 | 125 789 | 125 187 | 126 376 | **871 534** |

L'effet COVID est visible dès ce premier comptage : **−19 % d'accidents en 2020** par rapport à 2019.

**Profil rapide 2025 ✅ :**

| Table | Lignes | Grain |
|---|---|---|
| CARACTÉRISTIQUES | **55 093** | 1 par accident (`Num_Acc` unique) |
| LIEUX | **71 116** | 1,29 par accident en moyenne |
| VÉHICULES | **93 865** | 1,70 véhicule par accident en moyenne |
| USAGERS | **126 376** | 2,29 personnes impliquées par accident en moyenne |

- **Gravité** (USAGERS, France entière, DOM et COM compris) : **3 515 tués**, 19 601 blessés hospitalisés, 49 983 blessés légers et 53 277 indemnes. **3 323 accidents mortels** (6,0 % des accidents). ➡️ La classe « mortel » est **rare** : il faudra gérer ce déséquilibre pour la fouille de motifs et le ML.
- **Usagers** : 74 % de conducteurs, 18 % de passagers, 7 % de piétons. Sexe non renseigné pour 2 220 usagers (1,8 %) ; année de naissance vide pour 2 468 (2,0 %), ce qui est cohérent avec les usagers en fuite.
- **Intégrité VÉHICULES → USAGERS** : **4 véhicules sans aucun usager**, exactement les 4 conducteurs en fuite annoncés par la notice ✅.

- **Coordonnées GPS** : aucune latitude ni longitude vide ou égale à 0.
- **Hors métropole** : **3 256 accidents** (5,9 %), en DOM (971-976) et COM (977-988).
- **Météo** : 80 % « normale », 10 % pluie légère, 2 % pluie forte.
- **Lumière** : 66 % en plein jour, 15 % de nuit avec éclairage allumé, 11 % de nuit sans éclairage.
- **Mois** : de 3 503 accidents (février) à 5 281 (juin). La saisonnalité est visible.
- **Routes** (lignes LIEUX) : 44 % de voies communales, 39 % de départementales, 7 % d'autoroutes.
- **Vitesse maximale autorisée** : le plus souvent 50 km/h (44 %), puis 30 km/h (20 %) et 80 km/h (12 %).
- **Véhicules** : VL 58 %, motos de plus de 125 cm³ 8,5 %, VU 7,4 %, vélos 5,4 %, EDP motorisés (trottinettes) 3,9 %.
- **Motorisation** : électrique 7,9 %, hybride 4,8 %.

---

## 7. Limites et précautions d'exploitation

1. **Rupture de comparabilité de « blessé hospitalisé » à partir de 2018** (📄 notice, avertissement en rouge). La saisie par les forces de l'ordre a changé, et l'indicateur n'est plus labellisé depuis 2019. ➡️ Ne pas comparer le nombre de blessés hospitalisés avant et après 2018.
2. **Usagers en fuite ajoutés à partir de 2021** (📄 notice) : sexe, âge, voire gravité manquants pour eux. ➡️ Il y a une hausse artificielle des valeurs manquantes à partir de 2021.
3. **Refonte de 2019** : formats, variables et modalités changent (cf. §4). Fusionner 2005-2018 avec 2019+ demande un travail d'harmonisation important et risqué.
4. **Effet COVID-19 en 2020** : confinements et baisse du trafic. ➡️ Il y a une **rupture dans la série temporelle**, à traiter explicitement dans la prévision (variable indicatrice, exclusion ou commentaire).
5. **Géolocalisation de précision variable** (📄 notice) : « a minima seule la commune est fournie ». ➡️ Le clustering spatial doit filtrer les coordonnées incohérentes, par exemple un point situé hors de son département.
6. **Périmètre territorial** : mélanger la métropole et l'outre-mer fausse les cartes et les distances. ➡️ La métropole est recommandée pour la carte et le clustering.
7. **Pas de données d'exposition** : la base ne contient pas de trafic ni de kilomètres parcourus. Un département a plus d'accidents *parce qu'il a plus d'habitants ou de trafic*. ➡️ Il faut **normaliser** les comptages, par exemple avec la population INSEE (c'est le dataset externe bonus).
8. **Données sensibles anonymisées** (avis CADA) : certaines informations sur le comportement (alcool, stupéfiants…) **ne sont pas publiées**. On ne peut pas les étudier.
9. **Biais de déclaration** : seuls les accidents ayant donné lieu à un BAAC par les forces de l'ordre sont présents. Les accidents légers non déclarés sont absents.
10. **Indicateurs labellisés** : l'ONISR publie des indicateurs officiels. Nos chiffres devront être cohérents avec eux ; c'est un bon test de validation.

---

## 8. Harmoniser 2005-2018 au format 2019+ : faisabilité *(étude archivée)*

> 📁 **Non retenu** : l'équipe a choisi le périmètre 2019-2025 le 18/11/2026 (D-002). Cette étude est conservée car elle **justifie ce choix** et répond à la question « pourquoi ne pas avoir pris toutes les années ? », probable lors des questions-réponses de la soutenance.

> Étude réalisée à partir des deux notices officielles (2005-2018 du 14/10/2018 et 2005-2025 du 21/10/2026) et de mesures sur les fichiers 2005, 2009, 2015 et 2018 ✅.

**Verdict : c'est possible pour la majorité des variables, mais c'est une *harmonisation* et non une conversion parfaite.** Il y a 5 niveaux de difficulté :

| Niveau | Variables | Règle de passage vers le format 2019+ |
|---|---|---|
| **A. Format pur (sans perte)** | séparateur, encodage, `an`, `hrmn`, `lat`/`long`, ordre des colonnes | `an` : 2000 + an. `hrmn` : entier de 1 à 4 chiffres (`5`, `30`, `815`, `1505`) complété à 4 chiffres puis formaté en `HH:MM`. `lat`/`long` : divisés par 100 000. Colonnes lues par nom. |
| **B. Recodage de codes** | `dep`, `com` | `dep` : `590` → `59`, `201` → `2A`, `202` → `2B`, mais les DOM `971` à `976` restent tels quels (leur dernier chiffre n'est pas un 0 ajouté). `com` = département + commune sur 3 chiffres → code INSEE. 🔎 La règle est à vérifier pour les DOM, dont le code INSEE de commune a une structure différente. |
| | modalités « non renseigné » | Avant 2019 : cellule vide, `0` ou `.` (📄). Après : `-1`. À unifier. |
| | `catr`, `infra`, `situ` | Les anciens codes sont un **sous-ensemble** des nouveaux, donc il n'y a pas de recodage. Mais les modalités créées en 2019 (`catr=7` « métropole urbaine », `infra=8` chantier, `situ=6/8`) **n'existent pas avant**. Pour une série longue, il faut les regrouper (par exemple `catr` 7 avec 4). |
| | `secu` → `secu1` | Ancien code sur 2 chiffres : *équipement* (1 ceinture, 2 casque, 3 enfant, 4 réfléchissant, 9 autre) + *utilisé ?* (1 oui, 2 non, 3 indéterminable). Règle : si utilisé = oui → `secu1` = l'équipement ; si non → `0` ; si indéterminable → `8`. `secu2` et `secu3` → `-1`. **Perte** : les modalités airbag et gants n'existent pas avant 2019. |
| **C. Clés à fabriquer** | `id_vehicule`, `id_usager` | Absentes avant 2019. On crée une clé synthétique : `Num_Acc` + `num_veh` (+ un rang pour l'usager). |
| **D. Impossible à reconstruire** | `vma` (vitesse maximale), `motor` (motorisation) | Ces informations n'ont **jamais été collectées** avant 2019, donc il y aura 14 ans de valeurs manquantes. `env1` (proximité d'une école) existe seulement avant 2019 et doit être supprimée. |
| **E. Ruptures de sens** (aucun mapping ne les corrige) | `grav` = 3 | La définition de « blessé hospitalisé » n'est pas comparable avant et après 2018 (📄 les deux notices). |
| | trottinettes, rollers | Jusqu'en 2017 : *usager* `catu=4`. En 2018 : *véhicule* `catv=99`. À partir de 2019 : `catv=50/60` (EDP). Il faut un regroupement manuel et le résultat reste approximatif. |
| | **couverture GPS** | Mesurée ✅ (voir le tableau ci-dessous) |

**Couverture GPS mesurée** (part des accidents dont la latitude et la longitude sont renseignées, non nulles) :

| Année | 2005 | 2009 | 2015 | 2018 | 2025 |
|---|---|---|---|---|---|
| Accidents | 87 026 | 74 409 | 58 654 | 57 783 | 55 093 |
| GPS renseigné | **31 %** | **4 %** | **63 %** | **97 %** | **100 %** |

➡️ Le clustering spatial sur les anciennes années porterait sur un **échantillon très biaisé** : les accidents géolocalisés ne sont pas tirés au hasard. Il faut s'en tenir aux années récentes pour l'analyse spatiale fine.

**Autres pièges de format découverts ✅ :**
- `caracteristiques_2009.csv` est séparé par des **tabulations** (et non des virgules), avec des fins de ligne Windows.
- Les accents de ce fichier sont **déjà corrompus à la source**.
- ➡️ Chaque année doit être lue avec des paramètres **détectés ou vérifiés un par un**. On ne peut pas appliquer une règle unique pour 2005-2018.

**Coût et intérêt selon l'usage :**

| Usage | Variables nécessaires | Coût de l'harmonisation | Gain |
|---|---|---|---|
| **Série temporelle** (Q3) : accidents et tués par mois | `Num_Acc`, `an`, `mois`, `dep` + `grav` = 2 | **Faible** (niveaux A et B seulement) | **Fort** : 252 mois au lieu de 84, tendance longue, modèle plus robuste |
| Agrégations simples (Q1) | lumière, météo, agglomération, route | Moyen | Moyen |
| Motifs fréquents (Q2) | nombreuses variables catégorielles | Élevé (niveaux B, D et E) | Faible : les modalités ne sont pas homogènes |
| Clustering spatial (Q4) | `lat` / `long` | — | **Nul ou négatif** (GPS lacunaire avant 2018) |

---

## 9. Correspondance avec les exigences du projet (proposition à valider)

| Exigence du guide | Dimension | Piste avec ce dataset |
|---|---|---|
| Dataset multidimensionnel | ⏱ + 🌍 + 📊 | ✅ date/heure + lat/long/département + ~60 variables descriptives |
| Requête d'agrégation (1 pt) | 📊 | Ex. nombre de tués par catégorie de route et par luminosité ; départements les plus touchés |
| Motifs fréquents (2 pts) | 📊 | Apriori / FP-Growth sur les conditions d'un accident (lumière, météo, surface, route, agglomération, catégorie de véhicule) ➜ règles associées aux accidents mortels |
| Requête temporelle (2 pts) | ⏱ | Série mensuelle des accidents ➜ prévision SARIMA (avec traitement de la rupture COVID) |
| Requête spatiale (2 pts) | 🌍 | Clustering DBSCAN sur lat/long ➜ zones de concentration (« points noirs ») |
| Dataset externe (+1 pt) | 🌍 | Population INSEE par département ➜ taux d'accidents pour 100 000 habitants |

Ces choix seront **discutés et validés en équipe** (cf. `docs/decisions.md`) **et par l'enseignant** (validation obligatoire du dataset, selon le guide).
