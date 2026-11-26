"""
data_loading.py — Récupération des données brutes BAAC (accidents corporels).

Rôle de ce module : obtenir les fichiers bruts et les lire FIDÈLEMENT.
Il ne nettoie et ne convertit rien (types, codes "non renseigné", recodages) :
c'est le rôle de data_cleaning.py. Toutes les colonnes sont donc lues en texte.

Pilote : Richard — Copilote : Clément (cf. docs/repartition.md)

Format attendu dans config/config.yaml (une URL par année et par table) :

    source:
      files:
        2025:
          caracteristiques: "https://static.data.gouv.fr/.../caract-2025.csv"
          lieux:            "https://static.data.gouv.fr/.../lieux-2025.csv"
          vehicules:        "https://static.data.gouv.fr/.../vehicules-2025.csv"
          usagers:          "https://static.data.gouv.fr/.../usagers-2025.csv"
        2024:
          ...
"""

import io                       # lecture d'un texte déjà décodé comme un fichier
import time                     # pause entre deux tentatives de téléchargement
import unicodedata
import urllib.request           # téléchargement HTTP (bibliothèque standard : aucune dépendance en plus)
import zipfile                  # extraction du fichier INSEE des départements depuis son archive
from pathlib import Path        # chemins indépendants du système (Windows / macOS / Linux)

import pandas as pd
import yaml

# Les 4 tables qui composent chaque année du BAAC (cf. docs/dataset.md §3)
TABLES = ("caracteristiques", "lieux", "vehicules", "usagers")

# Renommages de colonnes constatés sur les fichiers réels (cf. docs/dataset.md §6, Q4)
COLUMN_RENAMES = {"Accident_Id": "Num_Acc"}   # carcteristiques-2022.csv utilise "Accident_Id"

# Séparateurs possibles. Les 28 fichiers du périmètre 2019-2025 utilisent tous ";" (vérifié le 18/11),
# mais la détection reste active par sécurité : l'ONISR a déjà changé de format sans prévenir
# (",", ";" et même des tabulations en 2009).
CANDIDATE_SEPARATORS = (";", ",", "\t")


# Fonction : charger la configuration du projet
# Input  : config_path (str | Path) — chemin vers config/config.yaml
# Output : dict — la configuration, enrichie de la clé "_root" (racine du projet)
#          qui sert à résoudre les chemins relatifs de la section "paths"
def load_config(config_path="config/config.yaml"):
    config_path = Path(config_path).resolve()
    with open(config_path, encoding="utf-8") as f:
        config = yaml.safe_load(f)                  # safe_load : n'exécute jamais de code contenu dans le YAML
    config["_root"] = config_path.parent.parent     # config/ est à la racine → la racine est le parent de config/
    return config


# Fonction : transformer un chemin de la section "paths" de la config en chemin absolu
# Input  : config (dict) — configuration issue de load_config
#          key (str)     — nom du chemin, ex. "raw", "processed"
# Output : Path — chemin absolu du dossier, créé s'il n'existe pas
def get_path(config, key):
    path = Path(config["_root"]) / config["paths"][key]
    path.mkdir(parents=True, exist_ok=True)         # évite une erreur si le dossier n'existe pas encore chez un membre
    return path


# Fonction : renommer un fichier en réessayant s'il est momentanément verrouillé
# Input  : src (Path)      — fichier à renommer
#          dest (Path)     — nouveau nom
#          attempts (int)  — nombre d'essais
# Output : None
# Note   : sous Windows, l'antivirus analyse tout fichier fraîchement écrit et le verrouille
#          quelques instants → "WinError 32" (constaté le 18/11 sur 7 fichiers sur 28).
#          On attend et on réessaie le RENOMMAGE seul, sans retélécharger le fichier.
def rename_with_retry(src, dest, attempts=10):
    for attempt in range(1, attempts + 1):
        try:
            src.replace(dest)                       # renommage atomique
            return
        except PermissionError:                     # WinError 32 : fichier utilisé par un autre processus
            if attempt == attempts:
                raise
            time.sleep(0.5 * attempt)               # attente croissante : 0,5 s, 1 s, 1,5 s…


# Fonction : télécharger un fichier de façon fiable
# Input  : url (str)        — adresse du fichier
#          dest (Path)      — chemin du fichier local à créer
#          retries (int)    — nombre de tentatives en cas d'échec
#          timeout (int)    — délai maximal d'attente du serveur, en secondes
#          overwrite (bool) — True pour retélécharger même si le fichier existe
# Output : Path — chemin du fichier téléchargé (ou déjà présent)
# Note   : un téléchargement interrompu ne laisse JAMAIS un fichier tronqué sous le nom final
#          (problème constaté le 17/11 : 2 fichiers sur 4 tronqués sur une connexion lente)
def download_file(url, dest, retries=3, timeout=120, overwrite=False):
    dest = Path(dest)
    if dest.exists() and dest.stat().st_size > 0 and not overwrite:
        return dest                                 # déjà téléchargé : on ne refait pas le travail

    tmp = dest.with_suffix(dest.suffix + ".part")   # fichier temporaire, renommé seulement si complet
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; baac-loader)"})

    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response, open(tmp, "wb") as out:
                expected = response.headers.get("Content-Length")   # taille annoncée par le serveur
                written = 0
                while chunk := response.read(1024 * 1024):          # lecture par blocs de 1 Mo
                    out.write(chunk)
                    written += len(chunk)
            if expected is not None and written != int(expected):  # fichier incomplet → on réessaie
                raise IOError(f"téléchargement incomplet ({written}/{expected} octets)")
            rename_with_retry(tmp, dest)                            # le fichier final est forcément complet
            return dest
        except (OSError, IOError) as error:                         # erreurs réseau, délai dépassé, fichier incomplet
            print(f"  !! tentative {attempt}/{retries} échouée pour {dest.name} : {error}", flush=True)
            if attempt < retries:
                time.sleep(5 * attempt)                             # attente croissante : 5 s, 10 s…

    tmp.unlink(missing_ok=True)                                     # on ne laisse pas de fichier partiel
    raise RuntimeError(f"Impossible de télécharger {url} après {retries} tentatives")


# Fonction : décoder le contenu brut d'un fichier en texte
# Input  : raw (bytes) — contenu binaire du fichier
# Output : tuple (str, str) — le texte décodé et le nom de l'encodage utilisé
# Note   : les fichiers 2019-2025 sont en UTF-8 ; le repli Latin-1 est un filet de sécurité
#          (format des fichiers d'avant 2019, hors périmètre)
def decode_bytes(raw):
    try:
        return raw.decode("utf-8-sig"), "utf-8"     # utf-8-sig retire un éventuel BOM en début de fichier
    except UnicodeDecodeError:
        return raw.decode("latin-1"), "latin-1"     # Latin-1 décode n'importe quel octet : repli toujours possible


# Fonction : détecter le séparateur de colonnes d'un CSV
# Input  : text (str) — contenu du fichier
# Output : str — le séparateur le plus fréquent dans la ligne d'en-tête
# Note   : on ne peut pas se fier à l'année (le fichier 2009 utilise des tabulations)
def detect_separator(text):
    header = text.split("\n", 1)[0]                 # la 1re ligne contient les noms de colonnes
    return max(CANDIDATE_SEPARATORS, key=header.count)


# Fonction : nettoyer les NOMS de colonnes (pas les valeurs)
# Input  : columns (Index) — noms de colonnes tels que lus
# Output : list[str] — noms sans espaces ni retours à la ligne, renommés si nécessaire
# Note   : vehicules-2025.csv contient la colonne "id_vehicule\n" (constaté)
def clean_column_names(columns):
    cleaned = ["".join(str(col).split()) for col in columns]   # supprime tout caractère blanc (espace, \n, \r, \t)
    return [COLUMN_RENAMES.get(col, col) for col in cleaned]


# Fonction : lire une table BAAC brute, quelle que soit son année
# Input  : path (str | Path) — chemin du fichier CSV
# Output : DataFrame — toutes les colonnes en TEXTE, valeurs strictement identiques au fichier
# Note   : - dtype=str garde les codes intacts ("2A", "01445", zéros de tête)
#          - keep_default_na=False : "N/A" et "" restent du texte ; c'est data_cleaning.py
#            qui décidera de ce qui est une valeur manquante (cf. docs/dataset.md §6, Q1)
def read_baac_table(path):
    path = Path(path)
    text, encoding = decode_bytes(path.read_bytes())    # fichiers ≤ 15 Mo : lecture en mémoire sans problème
    separator = detect_separator(text)

    df = pd.read_csv(
        io.StringIO(text),
        sep=separator,
        dtype=str,                  # aucune conversion de type à ce stade
        keep_default_na=False,      # aucune interprétation des valeurs manquantes à ce stade
        quotechar='"',              # gère les ";" à l'intérieur des adresses entre guillemets (Q5)
    )
    df.columns = clean_column_names(df.columns)

    empty_rows = (df == "").all(axis=1)                 # lignes entièrement vides (ex. fin de caract-2025.csv, Q6)
    df = df.loc[~empty_rows].reset_index(drop=True)

    print(f"  OK {path.name:<28} {len(df):>8} lignes x {df.shape[1]:>2} colonnes "
          f"(sep={separator!r}, {encoding})", flush=True)
    return df


# Fonction : récupérer la liste des URLs d'une année depuis la configuration
# Input  : config (dict) — configuration issue de load_config
#          year (int)    — année voulue
# Output : dict — {nom_de_table: url} pour les 4 tables
def get_year_urls(config, year):
    files = config.get("source", {}).get("files", {})
    if year not in files:
        raise KeyError(f"Aucune URL pour l'année {year} dans config.yaml (section source.files)")
    missing = [table for table in TABLES if table not in files[year]]
    if missing:
        raise KeyError(f"Année {year} : URL manquante pour {missing} dans config.yaml")
    return files[year]


# Fonction : télécharger (si besoin) puis lire les 4 tables d'une année
# Input  : year (int)       — année voulue
#          config (dict)    — configuration issue de load_config
#          download (bool)  — False pour travailler uniquement avec les fichiers déjà présents
# Output : dict — {nom_de_table: DataFrame}, avec une colonne "annee_fichier" ajoutée
# Note   : les fichiers sont enregistrés sous un nom uniforme "<table>_<année>.csv"
#          car les noms officiels sont incohérents (caract-, carcteristiques-, caracteristiques_…)
def load_year(year, config, download=True):
    raw_dir = get_path(config, "raw")
    urls = get_year_urls(config, year) if download else {}
    tables = {}
    print(f"Année {year}", flush=True)
    for table in TABLES:
        dest = raw_dir / f"{table}_{year}.csv"
        if download:
            download_file(urls[table], dest)
        elif not dest.exists():
            raise FileNotFoundError(f"{dest} absent (relancer avec download=True)")
        df = read_baac_table(dest)
        df["annee_fichier"] = year      # traçabilité : de quel fichier vient chaque ligne
        tables[table] = df
    return tables


# Fonction : charger les 4 tables pour toutes les années du périmètre
# Input  : config (dict)          — configuration issue de load_config
#          years (list[int]|None) — années voulues ; par défaut celles de config["scope"]["years"]
#          download (bool)        — False pour ne pas accéder au réseau
# Output : dict — {nom_de_table: DataFrame} concaténé sur toutes les années
# Note   : sur 2019-2025, les colonnes sont identiques d'une année à l'autre, SAUF "id_usager"
#          (absent en 2019 et 2020) : pour ces deux années, il vaut NaN après concaténation.
#          Sa reconstruction est faite dans data_cleaning.py, pas ici.
def load_all(config, years=None, download=True):
    years = years if years is not None else config["scope"]["years"]
    per_year = [load_year(year, config, download=download) for year in years]
    all_tables = {
        table: pd.concat([tables[table] for tables in per_year], ignore_index=True)
        for table in TABLES
    }
    print("Total : " + " | ".join(f"{t} {len(df):,}".replace(",", " ") for t, df in all_tables.items()), flush=True)
    return all_tables


# Fonction : charger les populations INSEE utilisées pour normaliser les taux
# Input  : config (dict) — configuration du projet
#          path (str | Path | None) — fichier CSV local facultatif
#          download (bool) — télécharge source.external.insee_population_url si True
# Output : DataFrame — colonnes ["dep", "population"] normalisées
# Note   : le fichier INSEE externe reste séparé du BAAC. Cette fonction accepte
#          plusieurs noms usuels de colonnes afin de tolérer les fichiers INSEE
#          exportés sous des versions légèrement différentes.
def load_insee_population(config, path=None, download=False):
    if path is None:
        external_dir = get_path(config, "external")
        path = external_dir / "population_departements.csv"
    path = Path(path)

    if download:
        url = config.get("source", {}).get("external", {}).get(
            "insee_population_url"
        )
        if not url:
            raise KeyError(
                "URL INSEE absente : ajouter source.external.insee_population_url "
                "dans config/config.yaml"
            )
        if url.lower().endswith(".zip"):
            # L'INSEE diffuse une archive : on la télécharge puis on n'en extrait
            # que le fichier des départements (une ligne par département).
            member = config["source"]["external"].get(
                "insee_population_member", "donnees_departements.csv"
            )
            archive = download_file(url, path.with_suffix(".zip"))
            if not path.exists() or path.stat().st_size == 0:
                with zipfile.ZipFile(archive) as zipped:
                    path.write_bytes(zipped.read(member))
        else:
            download_file(url, path)

    if not path.exists() or path.stat().st_size == 0:
        raise FileNotFoundError(
            f"Données INSEE absentes : {path}. Téléchargez le CSV INSEE ou "
            "appelez load_insee_population(config, download=True) avec une URL configurée."
        )

    # dtype=str : les codes département ("01", "2A") ne doivent pas devenir des nombres
    df = pd.read_csv(path, sep=None, engine="python", encoding="utf-8-sig", dtype=str)
    df.columns = [
        unicodedata.normalize("NFKD", "".join(str(col).split()).lower())
        .encode("ascii", "ignore")
        .decode("ascii")
        for col in df.columns
    ]

    dep_column = next(
        (name for name in ("dep", "codedepartement", "codedept", "departement")
         if name in df.columns),
        None,
    )
    population_column = next(
        (name for name in (
            "population", "pmun", "nbhabitants", "populationmunicipale",
            "populationtotale", "ptot",
        ) if name in df.columns),
        None,
    )
    if dep_column is None or population_column is None:
        raise ValueError(
            "Le CSV INSEE doit contenir une colonne département et une colonne "
            "population. Colonnes reçues : " + ", ".join(df.columns)
        )

    result = pd.DataFrame({
        "dep": df[dep_column].astype("string").str.replace(r"\.0$", "", regex=True).str.zfill(2),
        "population": pd.to_numeric(
            df[population_column].astype("string").str.replace(" ", "", regex=False).str.replace(",", ".", regex=False),
            errors="coerce",
        ),
    })
    result = result.dropna(subset=["dep", "population"])
    result = result.groupby("dep", as_index=False, observed=True)["population"].sum()
    return result


# Exécution directe (python -m src.data_loading) : vérification rapide du chargement
if __name__ == "__main__":
    cfg = load_config("config/config.yaml")
    data = load_all(cfg)
    for name, frame in data.items():
        print(f"{name:<18} {frame.shape}")
