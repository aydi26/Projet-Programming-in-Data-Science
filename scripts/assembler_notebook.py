"""
assembler_notebook.py — Assemble le notebook final livré sur DVLC (étape 14).

Le sujet impose un notebook unique où chaque fonction est définie avec `def`,
précédée de son en-tête nom / input / output, et un bloc `if __name__ ==
"__main__":` final qui appelle toutes les fonctions et lance le dashboard.
Pendant le développement, la source de vérité reste src/ (D-004) : ce script
recopie les modules dans le notebook, pour que celui-ci ne diverge jamais du
code testé. On le relance après chaque modification de src/, au plus tard
après le gel du code (02/12).

Ce qu'il fait :
- une section par module, une cellule par fonction (en-tête compris) ;
- retire les imports internes (from src...) et le réglage de sys.path, et
  regroupe les imports externes dans une seule cellule ;
- renomme les quelques noms définis dans deux modules (ex. ecrire_resultats),
  qui s'écraseraient dans l'espace de noms unique d'un notebook ;
- reprend les fonctions de description du notebook 01 (tâche 1 du sujet) ;
- reprend, par identifiant de cellule, les explications d'indicateurs des
  notebooks 01 et 05 à 08 : un seul texte à maintenir ;
- ajoute les fonctions d'étape et le bloc main.

Usage :  python scripts/assembler_notebook.py
         → deliverables/Richard_kuete_notebook.ipynb (sans sorties ; pour les
           sorties, exécuter le notebook, cf. README)

Auteur : Richard (chef d'équipe, pilote du notebook final), 28/11.
"""

import ast
import io
import json
import re
import sys
import tokenize
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
SORTIE = RACINE / "deliverables" / "Richard_kuete_notebook.ipynb"

# Modules dans l'ordre de dépendance : (fichier, titre, crédits)
MODULES = [
    ("src/data_loading.py", "Chargement des données brutes et du dataset externe INSEE",
     "Pilote : Richard · Copilote : Adrian ; INSEE : Oussama"),
    ("src/data_cleaning.py", "Nettoyage et prétraitement",
     "Pilote : Adrian · Copilote : Richard"),
    ("src/feature_engineering.py", "Variables dérivées communes",
     "Pilote : Adrian · Copilote : Oussama"),
    ("src/evaluation.py", "Métriques d'évaluation (Q3 et Q4)",
     "Pilote : Richard · Copilote : Adrian"),
    ("src/visualization.py", "Graphiques communs au notebook et au dashboard",
     "Pilote : Clément · Copilote : Adrian"),
    ("src/q1_aggregation.py", "Q1 — Requête d'agrégation (+ dataset externe INSEE)",
     "Pilote : Oussama · Copilote : Adrian"),
    ("src/q2_frequent_patterns.py", "Q2 — Motifs fréquents",
     "Pilote : Adrian · Copilote : Oussama"),
    ("src/q3_forecasting.py", "Q3 — Requête temporelle : prévision",
     "Pilote : Richard · Copilote : Clément"),
    ("src/q4_spatial_clustering.py", "Q4 — Requête spatiale : clustering",
     "Pilote : Clément · Copilote : Richard (passage à HDBSCAN : Richard, D-031)"),
    ("dashboard/app.py", "Dashboard Dash",
     "Base : Oussama · Branchement sur les résultats : Richard"),
]

# Noms définis dans deux modules : renommés ici, dans le notebook seulement.
RENOMMAGES = {
    "src/q1_aggregation.py": {"ecrire_resultats": "ecrire_resultats_q1"},
    "src/q2_frequent_patterns.py": {"ecrire_resultats": "ecrire_resultats_q2",
                                    "_exiger_colonnes": "_exiger_colonnes_q2"},
    "src/q3_forecasting.py": {"ecrire_resultats": "ecrire_resultats_q3",
                              "charger_accidents": "charger_accidents_q3",
                              "NOMS_MOIS": "NOMS_MOIS_Q3"},
    "src/q4_spatial_clustering.py": {"ecrire_resultats": "ecrire_resultats_q4",
                                     "charger_accidents": "charger_accidents_q4"},
    "dashboard/app.py": {"TABLES": "TABLES_DASHBOARD"},
}
# Dans tous les modules : la racine du projet s'appelle RACINE dans le notebook.
RENOMMAGE_COMMUN = {"racine_projet": "RACINE"}
REMPLACEMENTS_TEXTE = [
    ('Path(__file__).resolve().parent / "assets"', 'RACINE / "dashboard" / "assets"'),
    ("Path(__file__).resolve().parents[1]", "RACINE"),
]

# Fonctions du notebook 01 reprises pour la tâche 1 (toutes appelées par le main)
FONCTIONS_T1 = [
    "tableau_des_dimensions", "lignes_par_annee", "colonnes_textuelles",
    "est_non_renseigne", "fiche_identite", "comparer_comptages_manquants",
    "en_nombres", "plages_des_mesures", "modalites_des_codes",
    "repartition_metropole_outremer", "synthese_tache_1",
]
CONSTANTES_T1 = ["COLONNES_AJOUTEES", "NATURE_DES_VARIABLES", "GRAINS"]

# Cellules markdown reprises des notebooks : (notebook, [identifiants])
INDICATEURS = {
    "T1": ("01_comprehension_donnees", ["e77f8cde", "1eafcab3", "17d9bfd0", "3f3e12f1",
                                        "8db9ec77", "a6689803"]),
    "EDA": ("04_eda", ["fa955454", "55942ece", "12b1259d", "0adb241a", "14de3c69", "0d8fc811"]),
    "Q1": ("05_requete_agregation", ["d7896992", "f4e9acd9", "b92007b4"]),
    "Q2": ("06_requete_motifs_frequents", ["1d45ec05", "cabfc918", "78138591", "4e67b44a"]),
    "Q3": ("07_requete_temporelle_prevision", ["1537109c", "f7590f69", "58b6c6ee", "7ed9c613",
                                               "44237c4a", "b900fec6", "e7c630b7", "52add3e9",
                                               "72de0c82", "424bd1ac"]),
    "Q4": ("08_requete_spatiale_clustering", ["q4-indicator-explanations", "q4-etendue-intro"]),
}
LECTURES = {
    "T1": ("01_comprehension_donnees", ["bf78624b", "9664b84e", "aa0057d2", "c5c7097b",
                                        "a913f94e", "16b06e16"]),
    "EDA": ("04_eda", ["6630ecab"]),
    "Q1": ("05_requete_agregation", ["26c4487a", "a5f54fc5", "0d1c876c", "b5ad8537"]),
    "Q2": ("06_requete_motifs_frequents", ["5d566156", "60a35ad5", "00689c45", "27fbc38a",
                                           "596f77ea"]),
    "Q3": ("07_requete_temporelle_prevision", ["c25a35c9", "c8a81e89", "843eeb8b", "40473d49",
                                               "6f511891", "a854d18f", "97ed1825", "21ec1a9a",
                                               "4b20e715", "d26904ef", "95b251db", "78ea7233",
                                               "787422b1"]),
    "Q4": ("08_requete_spatiale_clustering", ["q4-sensitivity", "q4-etendue-lecture",
                                              "q4-limits"]),
}
TITRES = {
    "T1": "Tâche 1 — Le jeu de données",
    "EDA": "Exploration des données nettoyées (notebook 04 ; pilote : Oussama)",
    "Q1": "Q1 — Agrégation : où et quand, et avec quelle gravité ?",
    "Q2": "Q2 — Motifs fréquents : quelles circonstances accompagnent la mortalité ?",
    "Q3": "Q3 — Prévision : combien d'accidents par mois en 2026 ?",
    "Q4": "Q4 — Clustering spatial : où se concentrent les accidents, et sont-ils mortels ?",
}


# Fonction : créer une cellule de notebook
# Input  : type_cellule (str) — "markdown" ou "code" ; texte (str) ; ident (str)
# Output : dict — cellule au format nbformat 4.5
def cellule(type_cellule, texte, ident):
    lignes = texte.strip("\n").split("\n")
    source = [ligne + "\n" for ligne in lignes[:-1]] + [lignes[-1]]
    if type_cellule == "markdown":
        return {"cell_type": "markdown", "id": ident, "metadata": {}, "source": source}
    return {"cell_type": "code", "execution_count": None, "id": ident,
            "metadata": {}, "outputs": [], "source": source}


# Fonction : renommer des identifiants Python sans toucher aux attributs ni aux textes
# Input  : source (str) — code ; renommages (dict) — {ancien: nouveau}
# Output : str — code renommé ; les commentaires et chaînes sont inchangés
# Note   : on remplace les jetons NAME, sauf ceux précédés d'un point
#          (attribut d'un autre objet, ex. resultat.ecrire_resultats).
def renommer(source, renommages):
    if not renommages:
        return source
    lignes = source.splitlines(keepends=True)
    positions = []
    precedent = None
    for jeton in tokenize.generate_tokens(io.StringIO(source).readline):
        if (jeton.type == tokenize.NAME and jeton.string in renommages
                and not (precedent is not None and precedent.string == ".")):
            positions.append(jeton.start)
        if jeton.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.COMMENT):
            precedent = jeton
    for ligne, colonne in sorted(positions, reverse=True):
        texte = lignes[ligne - 1]
        ancien = re.match(r"\w+", texte[colonne:]).group(0)
        lignes[ligne - 1] = texte[:colonne] + renommages[ancien] + texte[colonne + len(ancien):]
    return "".join(lignes)


# Fonction : savoir si une instruction de premier niveau est de la « plomberie » à retirer
# Input  : noeud (ast.stmt) — instruction de premier niveau d'un module
# Output : bool — True pour les docstrings, imports, réglages de sys.path et blocs main
def est_plomberie(noeud):
    if isinstance(noeud, (ast.Import, ast.ImportFrom)):
        return True
    if isinstance(noeud, ast.Expr) and isinstance(noeud.value, ast.Constant):
        return True                                            # docstring du module
    if isinstance(noeud, ast.Assign) and any(
            isinstance(cible, ast.Name) and cible.id in ("racine_projet", "RACINE")
            for cible in noeud.targets):
        return True
    if isinstance(noeud, ast.If):
        texte = ast.unparse(noeud.test)
        return "__main__" in texte or "sys.path" in texte
    return False


# Fonction : lister les imports externes d'un module
# Input  : arbre (ast.Module)
# Output : list[str] — instructions d'import, hors src/ et dashboard/ et __future__
def imports_externes(arbre):
    resultat = []
    for noeud in arbre.body:
        if isinstance(noeud, ast.ImportFrom):
            if noeud.module and (noeud.module.split(".")[0] in ("src", "dashboard", "__future__")):
                continue
            resultat.append(ast.unparse(noeud))
        elif isinstance(noeud, ast.Import):
            resultat.append(ast.unparse(noeud))
    return resultat


# Fonction : découper un module en blocs (fonctions et constantes) avec leurs commentaires
# Input  : source (str) — code du module ; arbre (ast.Module)
# Output : list[tuple] — (type, nom, texte) : type « fonction » ou « constantes »
# Note   : chaque bloc emporte les lignes situées entre lui et le bloc précédent
#          (en-tête # Fonction / # Input / # Output, bandeaux de section).
def decouper_module(source, arbre):
    lignes = source.split("\n")
    blocs = []
    fin_precedente = 0
    for noeud in arbre.body:
        debut = min([noeud.lineno] + [d.lineno for d in getattr(noeud, "decorator_list", [])])
        avant = "\n".join(lignes[fin_precedente:debut - 1])
        corps = "\n".join(lignes[debut - 1:noeud.end_lineno])
        fin_precedente = noeud.end_lineno
        if est_plomberie(noeud):
            continue
        texte = (avant.strip("\n") + "\n" + corps).strip("\n") if avant.strip() else corps
        if isinstance(noeud, (ast.FunctionDef, ast.ClassDef)):
            blocs.append(("fonction", noeud.name, texte))
        elif blocs and blocs[-1][0] == "constantes":
            blocs[-1] = ("constantes", "", blocs[-1][2] + "\n\n" + texte)
        else:
            blocs.append(("constantes", "", texte))
    return blocs


# Fonction : lire les cellules d'un notebook par identifiant
# Input  : nom (str) — notebook sans extension, dans notebooks/
# Output : dict — {identifiant: cellule}
def cellules_du_notebook(nom):
    nb = json.loads((RACINE / "notebooks" / f"{nom}.ipynb").read_text(encoding="utf-8"))
    return {c.get("id"): c for c in nb["cells"]}


# Fonction : adapter le markdown d'un notebook d'analyse au notebook final
# Input  : texte (str) ; nom (str) — notebook d'origine
# Output : str — titres descendus de deux niveaux, séparateurs retirés, renvois précisés
def adapter_markdown(texte, nom):
    texte = re.sub(r"^\s*---\s*\n", "", texte)                    # séparateur en tête
    texte = re.sub(r"^(#{1,4}) ", lambda m: "#" * min(len(m.group(1)) + 2, 6) + " ",
                   texte, flags=re.M)
    if nom.startswith("01"):
        texte = re.sub(r"§(\d)", r"§\1 du notebook 01", texte)
    return texte


# Fonction : extraire du notebook 01 les fonctions et constantes de la tâche 1
# Input  : aucun
# Output : list[tuple] — (type, nom, texte), dans l'ordre de FONCTIONS_T1
def blocs_tache_1():
    trouves = {}
    for c in cellules_du_notebook("01_comprehension_donnees").values():
        if c["cell_type"] != "code":
            continue
        source = "".join(c["source"])
        lignes = source.split("\n")
        fin_precedente = 0
        for noeud in ast.parse(source).body:
            avant = "\n".join(lignes[fin_precedente:noeud.lineno - 1])
            corps = "\n".join(lignes[noeud.lineno - 1:noeud.end_lineno])
            fin_precedente = noeud.end_lineno
            # Seuls les commentaires collés au bloc lui appartiennent
            commentaires = []
            for ligne in reversed(avant.split("\n")):
                if ligne.strip().startswith("#"):
                    commentaires.insert(0, ligne)
                elif commentaires or ligne.strip():
                    break
            texte = "\n".join(commentaires + [corps])
            if isinstance(noeud, ast.FunctionDef) and noeud.name in FONCTIONS_T1:
                trouves[noeud.name] = ("fonction", noeud.name, texte)
            elif (isinstance(noeud, ast.Assign) and isinstance(noeud.targets[0], ast.Name)
                  and noeud.targets[0].id in CONSTANTES_T1):
                trouves[noeud.targets[0].id] = ("constantes", "", texte)
    manquants = [n for n in CONSTANTES_T1 + FONCTIONS_T1 if n not in trouves]
    if manquants:
        raise KeyError(f"Introuvables dans le notebook 01 : {manquants}")
    return [trouves[n] for n in CONSTANTES_T1 + FONCTIONS_T1]


# Fonction : résumer les définitions de premier niveau d'un bloc de code
# Input  : texte (str) — code d'un bloc (fonction ou constantes)
# Output : dict — {nom défini: représentation de l'AST}, commentaires exclus
def empreintes(texte):
    resultat = {}
    for noeud in ast.parse(texte).body:
        if isinstance(noeud, (ast.FunctionDef, ast.ClassDef)):
            resultat[noeud.name] = ast.dump(noeud)
        elif isinstance(noeud, ast.Assign):
            for cible in noeud.targets:
                if isinstance(cible, ast.Name):
                    resultat[cible.id] = ast.dump(noeud.value)
    return resultat


# Fonction : lire une section de interpretation.md
# Input  : titre (str) — début du titre de niveau 2 (ex. "1. Le fil rouge")
# Output : str — contenu de la section, titre compris
def section_interpretation(titre):
    texte = (RACINE / "docs" / "interpretation.md").read_text(encoding="utf-8")
    morceaux = re.split(r"^(?=## )", texte, flags=re.M)
    for morceau in morceaux:
        if morceau.startswith(f"## {titre}"):
            return morceau.strip()
    raise KeyError(f"Section « {titre} » absente de docs/interpretation.md")


INTRODUCTION = """
# Accidents corporels de la route en France (BAAC, 2019-2025)

**Notebook final — Programming for Data Science (ESILV A4 DIA, H. Alatrista-Salas)**

## Équipe et dépôt GitHub

{equipe}

**Dépôt GitHub** : <{depot}>

**Jeu de données** : {dataset}, publié sur [data.gouv.fr]({page}) ({licence}). Périmètre : **2019 à 2025**, 382 721 accidents corporels. **Dataset externe** (bonus) : populations INSEE des départements.

## Comment ce notebook est construit

Le sujet demande que chaque méthode soit une fonction (`def`) commentée (nom, entrées, sortie), et qu'un bloc `main`, **à la fin**, appelle toutes les fonctions et lance le dashboard. Le notebook suit exactement ce plan :

| Partie | Contenu |
|---|---|
| 1 | Imports |
| 2 | Définition de toutes les fonctions, module par module, avec leurs auteurs |
| 3 | Les indicateurs : ce qu'ils représentent, comment ils sont calculés |
| 4 | Le bloc `if __name__ == "__main__":` : il exécute tout, du téléchargement au dashboard |
| 5 | Lecture des résultats et conclusion |

Les fonctions sont celles du dossier `src/` du dépôt, testées automatiquement (plus de 200 tests). Ce notebook en est un **assemblage** généré par `scripts/assembler_notebook.py` : il ne contient aucune copie modifiée à la main. Seuls quelques noms définis dans deux modules ont été suffixés pour ne pas s'écraser (par exemple `ecrire_resultats_q1` … `ecrire_resultats_q4`). Les décisions de l'équipe (D-001 à D-031) sont justifiées dans `docs/decisions.md`.

## Exécution

À lancer **depuis un clone du dépôt** (il lit `config/config.yaml`, les données et le style du dashboard), dans l'environnement de `requirements.txt` (Python 3.13 ou plus).

- **Première exécution** : environ **1 h**. Les 28 fichiers BAAC (~223 Mo) sont téléchargés s'ils manquent, et le clustering HDBSCAN de Q4 prend à lui seul 40 à 70 minutes.
- **Exécutions suivantes** : **2 à 3 minutes**. Les étiquettes HDBSCAN sont relues depuis `data/processed/q4_etiquettes.npz`, uniquement si les données, les paramètres et la version de scikit-learn sont identiques (sinon elles sont recalculées).
- Le dashboard s'affiche à la fin du notebook ; son export HTML est écrit dans `deliverables/Richard_kuete_dashboard.html`.
"""

PARTIE_2 = """
# Partie 2 — Définition des fonctions

Chaque section reprend un module de `src/` (ou `dashboard/app.py`) : d'abord sa présentation, ses auteurs et ses paramètres, puis une cellule par fonction. Chaque fonction est précédée de son en-tête `# Fonction / # Input / # Output`. Les fonctions sont seulement **définies** ici : elles sont toutes appelées par le bloc `main` de la partie 4.
"""

PARTIE_3 = """
# Partie 3 — Les indicateurs : définition et calcul

Le sujet demande que chaque indicateur soit expliqué : ce qu'il représente, comment il est calculé, comment le lire. Ces explications sont celles des notebooks d'analyse du dépôt (`notebooks/01` et `05` à `08`), reprises ici telles quelles. Les tableaux et figures correspondants sont produits par le bloc `main` (partie 4), et leur lecture chiffrée est en partie 5.
"""

PARTIE_5 = """
# Partie 5 — Lecture des résultats et conclusion

Les commentaires ci-dessous lisent les tableaux et figures produits par le bloc `main`, dans le même ordre.

Le dashboard affiché à la fin du bloc `main` n'est visible que pendant l'exécution du notebook, car il est servi par Python. Sa version statique, qui fait foi comme preuve de fonctionnement, est `deliverables/Richard_kuete_dashboard.html`.
"""

FONCTIONS_ETAPES = '''
# Fonction : décrire le jeu de données brut (tâche 1 du sujet)
# Input  : config (dict) — configuration du projet
# Output : dict — les 4 tables brutes {nom: DataFrame}, lues en texte
def etape_1_description(config):
    tables = load_all(config, download=True)             # télécharge les fichiers manquants
    codes = {str(code) for code in config["missing_values"]}   # codes « non renseigné »

    print("Dimensions des 4 tables (lignes, colonnes, lignes par accident) :")
    display(tableau_des_dimensions(tables))
    print("Lignes par année :")
    display(lignes_par_annee(tables))

    # Types, valeurs renseignées et manquantes, modalités : une fiche par table
    for nom, df in tables.items():
        print(f"\\n{nom.upper()} — {len(df):,} lignes x {df.shape[1]} colonnes".replace(",", " "))
        display(fiche_identite(df, codes))

    print("Valeurs manquantes : NaN seuls, codes seuls, et les deux réunis :")
    display(comparer_comptages_manquants(tables, codes))

    # Plage de chaque variable : min / médiane / max pour une mesure, modalités pour un code
    for nom, df in tables.items():
        nature = NATURE_DES_VARIABLES[nom]
        print(f"\\n{nom.upper()} — plages de valeurs")
        if nature["mesure"]:
            display(plages_des_mesures(df, nature["mesure"], codes))
        if nature["code"]:
            display(modalites_des_codes(df, nature["code"], codes))

    repartition, _ = repartition_metropole_outremer(tables["caracteristiques"], codes)
    display(repartition)
    print("Synthèse de la tâche 1 :")
    display(synthese_tache_1(tables, codes, GRAINS))
    return tables


# Fonction : nettoyer les données et construire les variables dérivées
# Input  : config (dict) ; brutes (dict) — tables brutes de etape_1_description
# Output : None — écrit les Parquet de data/processed/
def etape_2_preparation(config, brutes):
    ecrire_parquet(nettoyer(config, brutes), config)     # règles D-009 à D-017
    ecrire_parquet(construire(config), config)           # variables D-020 à D-023


# Fonction : explorer les données nettoyées (étape 6 du processus, notebook 04)
# Input  : config (dict)
# Output : None — affiche cinq constats chiffrés et leurs figures
def etape_exploration(config):
    dossier = Path(get_path(config, "processed"))
    accidents = pd.read_parquet(dossier / "accidents.parquet")
    usagers = pd.read_parquet(dossier / "usagers.parquet")

    # 1. Accidents par année : la rupture de 2020 (confinements)
    accidents["Année"] = accidents["date"].dt.year.astype("Int64").astype("string")
    comptes, total = compter_modalites(accidents, "Année", top_n=10)
    print(f"Accidents par année ({total:,} au total) :".replace(",", " "))
    print(comptes.sort_index().to_string())
    tracer_comptage(accidents, "Année", "Accidents corporels par année",
                    top_n=len(comptes), ordre="naturel").show()

    # 2. Saisonnalité : accidents cumulés par mois civil
    tracer_accidents_par_mois(accidents, "date", "Accidents par mois civil (2019-2025)").show()

    # 3. Gravité selon la zone : en ou hors agglomération
    accidents["Zone"] = libeller(accidents["agg"], LIBELLES["agg"])
    display(calculer_taux(accidents, "Zone", "accident_mortel", minimum=500))
    tracer_taux(accidents, "Zone", "accident_mortel",
                "Part d'accidents mortels en et hors agglomération", minimum=500).show()

    # 4. Âge des usagers, et 5. part des usagers tués selon l'âge
    tracer_distribution_numerique(usagers, "age", "Distribution des âges (tranches de 5 ans)",
                                  bornes=list(range(0, 116, 5))).show()
    valides = usagers.loc[usagers["grav"].notna() & usagers["age"].notna()].copy()
    valides["Tranche d'âge"] = pd.cut(
        valides["age"], bins=[0, 17, 24, 34, 44, 54, 64, 74, 110],
        labels=["0-17", "18-24", "25-34", "35-44", "45-54", "55-64", "65-74", "75-110"],
        include_lowest=True)
    tracer_taux(valides, "Tranche d'âge", "est_tue", "Part des usagers tués selon l'âge",
                minimum=500).show()


# Fonction : exécuter Q1, agrégation par département (avec INSEE) et par tranche horaire
# Input  : config (dict)
# Output : None — affiche tableaux et figures, écrit data/final/q1_*.csv
def etape_q1(config):
    libelles = {
        "dep": "Département",
        "nombre_accidents": "Accidents",
        "taux_annuel_moyen_pour_100k": "Accidents par an pour 100 000 hab.",
        "taux_mortalite_accidents_pct": "Part d'accidents mortels (%)",
    }
    accidents = load_accidents(config=config)
    try:                                                 # bonus : dataset externe INSEE
        population = load_insee_population(config, download=True)
    except (RuntimeError, FileNotFoundError, KeyError) as erreur:
        print(f"Population INSEE indisponible ({erreur}) : taux pour 100 000 non calculés")
        population = None
    par_departement, population_disponible = run_q1(accidents, population)
    par_tranche = aggregate_accidents_by_time_band(accidents)

    display(par_departement.head(10).round(2))
    tracer_classement(par_departement, "dep", "nombre_accidents",
                      "Q1 — Top 20 des départements par nombre d'accidents",
                      couleur="taux_mortalite_accidents_pct", libelles=libelles).show()
    if population_disponible:
        display(par_departement.sort_values("taux_annuel_moyen_pour_100k", ascending=False)
                .head(10).round(1))
        tracer_classement(par_departement, "dep", "taux_annuel_moyen_pour_100k",
                          "Q1 — Top 20 des départements, accidents par an pour 100 000 habitants",
                          couleur="taux_mortalite_accidents_pct", libelles=libelles).show()
    display(par_tranche.round(2))
    tracer_volume_et_taux(par_tranche, "tranche_horaire", "nombre_accidents",
                          "taux_mortalite_accidents_pct",
                          "Q1 — Volume et gravité des accidents par tranche horaire").show()

    verifier_q1(par_departement, par_tranche, accidents)
    ecrire_resultats_q1(par_departement, par_tranche, config)


# Fonction : exécuter Q2, règles d'association vers la mortalité
# Input  : config (dict)
# Output : None — affiche le balayage du seuil, les règles et leur figure, écrit data/final/q2_*.csv
def etape_q2(config):
    accidents = pd.read_parquet(Path(get_path(config, "processed")) / "accidents_features.parquet")
    transactions = construire_transactions(accidents)
    print(f"{transactions.shape[1]} items ; mortalité de base : "
          f"{100 * transactions[ITEM_CIBLE].mean():.2f} % des accidents")

    resultat = executer_q2(accidents, support_minimal=SUPPORT_MINIMAL)
    verifier_q2(resultat)
    display(resultat["balayage"])                        # effet du seuil de support
    tracer_balayage_support(resultat["balayage"], "Q2 — Règles selon le seuil de support",
                            support_retenu=SUPPORT_MINIMAL).show()
    colonnes = ["circonstances", "accidents_concernes", "accidents_mortels", "confidence", "lift"]
    display(resultat["regles"].head(10)[colonnes])
    tracer_regles_mortalite(resultat["regles"],
                            "Q2 — Circonstances associées à la mortalité (lift)",
                            top_n=16).show()
    ecrire_resultats_q2(resultat, config)


# Fonction : exécuter Q3, prévision mensuelle des accidents pour 2026
# Input  : config (dict)
# Output : None — affiche diagnostic, évaluation et prévision, écrit data/final/q3_*.csv
def etape_q3(config):
    sortie = executer_q3(config)
    serie = sortie["serie"]
    total = f"{serie.sum():,}".replace(",", " ")         # séparateur de milliers à la française
    print(f"Série : {len(serie)} mois, {total} accidents")

    tracer_decomposition(sortie["decomposition"],
                         "Q3 — Décomposition STL robuste, 2019-2024").show()
    display(sortie["stationnarite"])
    tracer_acf_pacf(sortie["autocorrelations"],
                    "Q3 — ACF et PACF après différence saisonnière").show()

    print("Point de comparaison, la prévision naïve « même mois l'an dernier » :")
    display(evaluer_naive(serie).round(1))
    colonnes = ["modele", "aic", "converge", "a_la_frontiere", "ljung_box_12", "ljung_box_24"]
    display(sortie["grille"][colonnes].head(8).round(3))
    print(f"Modèle retenu : {sortie['modele_retenu']['modele']}")
    display(sortie["evaluation"].round(1))
    print(f"Règle de décision → {sortie['decision']['modele_retenu']}")
    tracer_comparaison_erreurs(sortie["evaluation"].reset_index(), "MAE",
                               "Q3 — MAE du modèle retenu et de la prévision naïve").show()

    annee = ANNEE_TEST
    tracer_prevision(serie.loc[str(annee - 2):str(annee)], sortie["previsions_test"][annee],
                     f"Q3 — Test {annee} : prévision face au réel").show()
    tracer_prevision(serie, sortie["prevision"],
                     "Q3 — Historique 2019-2025 et prévision 2026").show()
    print(f"Total prévu pour 2026 : {sortie['prevision']['prevision'].sum():,.0f} accidents"
          .replace(",", " "))
    display(sortie["effets_confinement"].round(1))
    tracer_profil_saisonnier(sortie["profil"],
                             "Q3 — Écart de chaque mois au mois moyen (hors 2020-2021)").show()

    verifier_q3(sortie)
    ecrire_resultats_q3(sortie, config)


# Fonction : exécuter Q4, clustering spatial des accidents de métropole
# Input  : config (dict)
# Output : None — affiche l'évaluation, la carte et la mortalité selon l'étendue,
#          écrit data/final/q4_*.csv
def etape_q4(config):
    resultat = executer_q4(config, utiliser_cache=True)  # 40 à 70 min sans cache
    verifier_q4(resultat)
    display(resultat["evaluation"])
    tracer_clusters_q4(resultat["clusters"]).show()

    etendue = mesurer_etendue_clusters(resultat)
    display(resumer_mortalite_par_etendue(etendue).round(2))
    spearman = etendue[["rayon_median_km", "taux_mortalite_accidents_pct"]].corr(
        method="spearman").iloc[0, 1]
    print(f"Corrélation de Spearman entre rayon et mortalité : {spearman:.3f}")
    ecrire_resultats_q4(resultat, config)


# Fonction : trouver un port libre pour le dashboard
# Input  : depart (int) — premier port essayé (8050, celui de Dash par défaut)
# Output : int — premier port libre à partir de depart
# Note   : en démo, un dashboard lancé plus tôt occupe souvent le port 8050, et
#          app.run échouerait alors avec « Address already in use ».
def port_libre(depart=8050):
    for port in range(depart, depart + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as essai:
            if essai.connect_ex(("127.0.0.1", port)) != 0:   # personne n'y répond
                return port
    raise OSError(f"Aucun port libre entre {depart} et {depart + 49}.")
'''

MAIN = '''
# Bloc main : appelle toutes les fonctions, dans l'ordre du processus KDD,
# puis lance le dashboard. Durée : environ 1 h la première fois, 2 à 3 min ensuite.
if __name__ == "__main__":
    pio.renderers.default = "plotly_mimetype"            # figures légères et interactives
    # Dash annonce le retrait futur de DataTable : sans effet sur ce projet (version figée)
    warnings.filterwarnings("ignore", category=DeprecationWarning, module="dash")
    pd.set_option("display.width", 160)
    pd.set_option("display.max_columns", 50)
    config = load_config(RACINE / "config" / "config.yaml")

    # Étape 1 — Collecte et description des données (tâche 1)
    brutes = etape_1_description(config)

    # Étape 2 — Nettoyage et variables dérivées → data/processed/
    etape_2_preparation(config, brutes)

    # Étape 3 — Exploration des données nettoyées
    etape_exploration(config)

    # Étape 4 — Les quatre requêtes → data/final/
    etape_q1(config)
    etape_q2(config)
    etape_q3(config)
    etape_q4(config)

    # Étape 5 — Dashboard : export HTML (preuve de fonctionnement), puis affichage
    lancer_dashboard(jupyter_mode="inline", port=port_libre())
'''


# Fonction : construire toutes les cellules du notebook final
# Input  : aucun
# Output : list[dict] — cellules dans l'ordre du notebook
def construire_cellules():
    sys.path.insert(0, str(RACINE))
    from src.data_loading import load_config
    config = load_config(RACINE / "config" / "config.yaml")
    projet, source = config["project"], config["source"]

    cellules = []
    compteur = iter(range(10_000))

    def ajouter(type_cellule, texte):
        cellules.append(cellule(type_cellule, texte, f"final-{next(compteur):03d}"))

    equipe = "\n".join(
        f"- **{membre}**" + (" (chef d'équipe)" if i == 0 else "")
        for i, membre in enumerate(projet["team"]))
    ajouter("markdown", INTRODUCTION.format(
        equipe=equipe, depot=projet["repository"], dataset=projet["dataset_name"],
        page=source["dataset_page"], licence=source["license"]))

    # Partie 1 — imports
    imports, deja_vus = [], set()
    blocs_par_module = []
    for chemin, titre, credits in MODULES:
        source_module = (RACINE / chemin).read_text(encoding="utf-8")
        arbre = ast.parse(source_module)
        for instruction in imports_externes(arbre):
            if instruction not in deja_vus:
                deja_vus.add(instruction)
                imports.append(instruction)
        renommages = {**RENOMMAGE_COMMUN, **RENOMMAGES.get(chemin, {})}
        for ancien, nouveau in REMPLACEMENTS_TEXTE:
            source_module = source_module.replace(ancien, nouveau)
        if "__file__" in source_module:
            raise ValueError(f"{chemin} utilise encore __file__ : ajouter un remplacement.")
        source_module = renommer(source_module, renommages)
        arbre = ast.parse(source_module)
        blocs_par_module.append((chemin, titre, credits, ast.get_docstring(arbre),
                                 decouper_module(source_module, arbre)))

    ajouter("markdown", "# Partie 1 — Imports\n\nToutes les bibliothèques utilisées, regroupées "
            "ici. `RACINE` est le dossier du dépôt : le premier dossier parent qui contient "
            "`src/` et `config/`.")
    ajouter("code", "\n".join([
        "import socket",
        "import warnings",
        *[i for i in imports if i != "import warnings"],
        "from IPython.display import display",
        "",
        "# Racine du dépôt : le notebook peut être lancé depuis deliverables/ ou depuis la racine",
        "RACINE = next(dossier for dossier in (Path.cwd(), *Path.cwd().parents)",
        "              if (dossier / \"src\").is_dir() and (dossier / \"config\").is_dir())",
    ]))

    # Partie 2 — fonctions
    ajouter("markdown", PARTIE_2)
    # Un bloc du notebook 01 déjà présent à l'identique dans src/ n'est pas répété
    dans_src = {}
    for *_, blocs in blocs_par_module:
        for _, _, texte in blocs:
            dans_src.update(empreintes(texte))
    repris, communs = [], []
    for _, _, texte in blocs_tache_1():
        traces = empreintes(texte)
        if all(dans_src.get(nom) == trace for nom, trace in traces.items()):
            communs.extend(traces)
            continue
        conflits = [nom for nom in traces if nom in dans_src]
        if conflits:
            raise ValueError(f"{conflits} : définitions différentes dans le notebook 01 et src/.")
        repris.append(texte)
    ajouter("markdown", "## 2.0 Description du jeu de données (tâche 1)\n\n"
            "*Fonctions du notebook 01 (pilote : Adrian · copilote : Oussama).* "
            "Les données sont lues **en texte**, sans aucune conversion : cette étape "
            "décrit, elle ne corrige rien."
            + (" Déjà définis à l'identique dans `src/data_cleaning.py` (section 2.2), "
               "donc non répétés ici : " + ", ".join(f"`{nom}`" for nom in communs) + "."
               if communs else ""))
    for texte in repris:
        ajouter("code", texte)
    for numero, (chemin, titre, credits, docstring, blocs) in enumerate(blocs_par_module, 1):
        presentation = f"## 2.{numero} {titre} — `{chemin}`\n\n*{credits}*"
        if docstring:
            presentation += "\n\n" + "\n".join(
                "> " + ligne if ligne.strip() else ">" for ligne in docstring.split("\n"))
        ajouter("markdown", presentation)
        for _, _, texte in blocs:
            ajouter("code", texte)
    ajouter("markdown", f"## 2.{len(MODULES) + 1} Les étapes appelées par le bloc main\n\n"
            "Une fonction par étape du processus KDD. Chacune appelle les fonctions "
            "ci-dessus et affiche ses tableaux et figures.")
    for bloc in FONCTIONS_ETAPES.strip("\n").split("\n\n\n"):
        ajouter("code", bloc)

    # Partie 3 — indicateurs
    ajouter("markdown", PARTIE_3)
    for cle, (nom, identifiants) in INDICATEURS.items():
        ajouter("markdown", f"## {TITRES[cle]}")
        cellules_nb = cellules_du_notebook(nom)
        for ident in identifiants:
            ajouter("markdown", adapter_markdown("".join(cellules_nb[ident]["source"]), nom))

    # Partie 4 — main
    ajouter("markdown", "# Partie 4 — Bloc main : exécution complète\n\n"
            "Ce bloc appelle toutes les fonctions définies en partie 2, de la collecte des "
            "données au dashboard.")
    ajouter("code", MAIN)

    # Partie 5 — lecture et conclusion
    ajouter("markdown", PARTIE_5)
    for cle, (nom, identifiants) in LECTURES.items():
        ajouter("markdown", f"## {TITRES[cle]}")
        cellules_nb = cellules_du_notebook(nom)
        for ident in identifiants:
            ajouter("markdown", adapter_markdown("".join(cellules_nb[ident]["source"]), nom))
    ajouter("markdown", "## Conclusion")
    for titre in ("1. Le fil rouge", "2. Les messages clés", "4. Les limites communes"):
        ajouter("markdown", re.sub(r"^## ", "### ", section_interpretation(titre), flags=re.M))
    return cellules


# Fonction : vérifier le notebook assemblé avant de l'écrire
# Input  : cellules (list[dict])
# Output : None — lève une erreur si une règle du sujet n'est pas respectée
# Note   : contrôle (1) que chaque cellule de code compile, (2) qu'aucun nom de
#          premier niveau n'est défini deux fois avec des valeurs différentes, (3) que chaque fonction a son
#          en-tête Fonction / Input / Output, (4) que le main est la dernière
#          cellule de code, (5) que toutes les fonctions sont appelées depuis le main.
def verifier_cellules(cellules):
    codes = ["".join(c["source"]) for c in cellules if c["cell_type"] == "code"]
    definis = {}
    for numero, code in enumerate(codes):
        arbre = ast.parse(code)                          # (1) lève SyntaxError sinon
        lignes = code.split("\n")
        for noeud in arbre.body:
            noms = []
            if isinstance(noeud, (ast.FunctionDef, ast.ClassDef)):
                noms = [noeud.name]
            elif isinstance(noeud, ast.Assign):
                noms = [c.id for c in noeud.targets if isinstance(c, ast.Name)]
            valeur = ast.dump(noeud.value) if isinstance(noeud, ast.Assign) else None
            for nom in noms:                             # (2)
                # Une redéfinition strictement identique (même valeur) est sans effet
                if nom in definis and nom != "RACINE" and (
                        valeur is None or definis[nom][1] != valeur):
                    raise ValueError(f"« {nom} » est défini deux fois (cellules "
                                     f"{definis[nom][0]} et {numero}).")
                definis[nom] = (numero, valeur)
        for noeud in ast.walk(arbre):                    # (3)
            if isinstance(noeud, (ast.FunctionDef, ast.AsyncFunctionDef)):
                debut = min([noeud.lineno] + [d.lineno for d in noeud.decorator_list])
                entete = []
                for ligne in reversed(lignes[:debut - 1]):
                    if not ligne.strip().startswith("#"):
                        break
                    entete.insert(0, ligne)
                texte = "\n".join(entete)
                if not all(mot in texte for mot in ("Fonction", "Input", "Output")):
                    raise ValueError(f"En-tête incomplet pour la fonction {noeud.name}.")
    if "__main__" not in codes[-1]:                      # (4)
        raise ValueError("Le bloc main doit être la dernière cellule de code.")
    oubliees = fonctions_non_appelees(codes)             # (5)
    if oubliees:
        raise ValueError(f"Fonctions jamais appelées depuis le main : {oubliees}")


# Fonction : trouver les fonctions que le bloc main n'atteint pas
# Input  : codes (list[str]) — cellules de code, le main en dernier
# Output : list[str] — fonctions définies mais jamais appelées, même indirectement
# Note   : le sujet exige que toutes les fonctions soient appelées depuis le main.
#          Un nom compte comme utilisé s'il apparaît dans une fonction atteinte
#          (appel, ou passage en argument comme un callback Dash).
def fonctions_non_appelees(codes):
    references, fonctions = {}, set()
    for code in codes[:-1]:
        for noeud in ast.parse(code).body:
            if isinstance(noeud, (ast.FunctionDef, ast.ClassDef)):
                noms = [noeud.name]
                if isinstance(noeud, ast.FunctionDef):
                    fonctions.add(noeud.name)
            else:
                noms = [c.id for c in getattr(noeud, "targets", []) if isinstance(c, ast.Name)]
            for nom in noms:
                references[nom] = {x.id for x in ast.walk(noeud) if isinstance(x, ast.Name)}
    a_visiter = [x.id for x in ast.walk(ast.parse(codes[-1])) if isinstance(x, ast.Name)]
    atteints = set()
    while a_visiter:
        nom = a_visiter.pop()
        if nom in references and nom not in atteints:
            atteints.add(nom)
            a_visiter.extend(references[nom])
    return sorted(fonctions - atteints)


# Fonction : écrire le notebook final
# Input  : chemin (Path) — fichier .ipynb de sortie
# Output : Path — le chemin écrit
def assembler(chemin=SORTIE):
    cellules = construire_cellules()
    verifier_cellules(cellules)
    notebook = {
        "cells": cellules,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n",
                      encoding="utf-8", newline="\n")
    return chemin


if __name__ == "__main__":
    ecrit = assembler()
    print(f"Notebook écrit : {ecrit.relative_to(RACINE)}")
