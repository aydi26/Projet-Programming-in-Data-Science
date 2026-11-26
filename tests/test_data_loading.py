"""
Tests du chargement des données BAAC.

Pilote : Clément — Copilote : Richard.
Ces tests utilisent des données synthétiques et ne téléchargent rien depuis Internet.
"""

import sys
from pathlib import Path

import pytest

# Permet aussi de résoudre src lorsque le fichier de test est lancé directement.
racine_projet = Path(__file__).resolve().parents[1]
if str(racine_projet) not in sys.path:
    sys.path.insert(0, str(racine_projet))

from src import data_loading


def creer_config(tmp_path):
    """Crée une configuration minimale avec des chemins temporaires."""
    return {
        "_root": tmp_path,
        "paths": {
            "raw": "data/raw",
            "processed": "data/processed",
            "final": "data/final",
            "external": "data/external",
            "figures": "reports/figures",
            "models": "models",
        },
        "scope": {"years": [2024, 2025]},
        "source": {
            "files": {
                2024: {table: f"https://example.test/{table}-2024.csv"
                       for table in data_loading.TABLES},
                2025: {table: f"https://example.test/{table}-2025.csv"
                       for table in data_loading.TABLES},
            }
        },
    }


def test_load_config_resout_la_racine_du_projet(tmp_path):
    """Vérifie que load_config charge le YAML et renseigne sa racine."""
    dossier_config = tmp_path / "config"
    dossier_config.mkdir()
    chemin = dossier_config / "config.yaml"
    chemin.write_text(
        "scope:\n  years: [2024, 2025]\n",
        encoding="utf-8",
    )

    config = data_loading.load_config(chemin)

    assert config["scope"]["years"] == [2024, 2025]
    assert config["_root"] == tmp_path


def test_load_config_avec_config_inexistante_raises(tmp_path):
    """Vérifie qu'une configuration absente provoque une erreur explicite."""
    with pytest.raises(FileNotFoundError):
        data_loading.load_config(tmp_path / "config.yaml")


def test_get_path_cree_le_dossier_demande(tmp_path):
    """Vérifie la création d'un chemin brut temporaire."""
    config = creer_config(tmp_path)

    chemin = data_loading.get_path(config, "raw")

    assert chemin == tmp_path / "data" / "raw"
    assert chemin.is_dir()


@pytest.mark.parametrize(
    ("contenu", "encodage"),
    [
        ("Num_Acc;dep\nA;59\n".encode("utf-8"), "utf-8"),
        ("Num_Acc;dep\nA;2A\n".encode("utf-8-sig"), "utf-8"),
        (b"Num_Acc;dep\nA;\xe0", "latin-1"),
    ],
)
def test_decode_bytes_reconnait_encodage(contenu, encodage):
    """Vérifie les décodages UTF-8, BOM UTF-8 et Latin-1."""
    texte, resultat = data_loading.decode_bytes(contenu)

    assert resultat == encodage
    assert isinstance(texte, str)


@pytest.mark.parametrize(
    ("entete", "separateur"),
    [
        ("Num_Acc;dep;lat", ";"),
        ("Num_Acc,dep,lat", ","),
        ("Num_Acc\tdep\tlat", "\t"),
    ],
)
def test_detect_separator(entete, separateur):
    """Vérifie la détection des trois séparateurs pris en charge."""
    assert data_loading.detect_separator(entete) == separateur


def test_clean_column_names_supprime_espaces_et_corrige_accident_id():
    """Vérifie les noms de colonnes corrigés sans toucher aux valeurs."""
    colonnes = ["Num_Acc", "id_vehicule\n", "Accident_Id"]

    resultat = data_loading.clean_column_names(colonnes)

    assert resultat == ["Num_Acc", "id_vehicule", "Num_Acc"]


def test_read_baac_table_lit_le_csv_sans_convertir(tmp_path):
    """Vérifie le bon séparateur, les textes préservés et les lignes vides."""
    chemin = tmp_path / "caracteristiques_2025.csv"
    chemin.write_text(
        "Num_Acc;dep;lat\n"
        '"202500000001";"2A";"41,9192100"\n'
        '"202500000002";"";"50,5573700"\n'
        '"";"";""\n',
        encoding="utf-8",
    )

    table = data_loading.read_baac_table(chemin)

    assert table.shape == (2, 3)
    assert table["Num_Acc"].tolist() == ["202500000001", "202500000002"]
    assert table["dep"].tolist() == ["2A", ""]
    assert table["lat"].tolist() == ["41,9192100", "50,5573700"]


def test_get_year_urls_retourne_les_quatre_tables(tmp_path):
    """Vérifie la récupération des URLs d'une année complète."""
    config = creer_config(tmp_path)

    urls = data_loading.get_year_urls(config, 2025)

    assert set(urls) == set(data_loading.TABLES)


def test_get_year_urls_refuse_annee_absente(tmp_path):
    """Vérifie qu'une année non configurée échoue clairement."""
    config = creer_config(tmp_path)
    config["source"]["files"].pop(2025)

    with pytest.raises(KeyError, match="Aucune URL"):
        data_loading.get_year_urls(config, 2025)


def test_get_year_urls_refuse_table_manquante(tmp_path):
    """Vérifie qu'une année avec une table absente échoue clairement."""
    config = creer_config(tmp_path)
    del config["source"]["files"][2025]["usagers"]

    with pytest.raises(KeyError, match="URL manquante"):
        data_loading.get_year_urls(config, 2025)


def test_download_file_retourne_fichier_existant(tmp_path):
    """Vérifie qu'un fichier déjà téléchargé n'est pas retéléchargé."""
    destination = tmp_path / "test.csv"
    destination.write_text("Num_Acc\nA\n", encoding="utf-8")

    resultat = data_loading.download_file(
        "https://example.test/test.csv",
        destination,
    )

    assert resultat == destination
    assert destination.read_text(encoding="utf-8") == "Num_Acc\nA\n"


def test_download_file_telecharge_et_renomme(tmp_path, monkeypatch):
    """Vérifie le téléchargement complet vers un fichier final."""
    class Reponse:
        headers = {"Content-Length": "10"}

        def __enter__(self):
            return self

        def __exit__(self, type_erreur, valeur, trace):
            return False

        def read(self, taille):
            if hasattr(self, "_debut"):
                return b""
            self._debut = True
            return b"Num_Acc\nA\n"

    monkeypatch.setattr(
        data_loading.urllib.request,
        "urlopen",
        lambda request, timeout: Reponse(),
    )
    destination = tmp_path / "test.csv"

    resultat = data_loading.download_file(
        "https://example.test/test.csv",
        destination,
        retries=1,
    )

    assert resultat == destination
    assert destination.read_text(encoding="utf-8") == "Num_Acc\nA\n"
    assert not destination.with_suffix(".csv.part").exists()


def test_download_file_reessaie_sur_erreur(tmp_path, monkeypatch):
    """Vérifie qu'un échec réseau déclenche les tentatives configurées."""
    appels = []

    def echouer(request, timeout):
        appels.append(timeout)
        raise OSError("réseau indisponible")

    monkeypatch.setattr(data_loading.urllib.request, "urlopen", echouer)
    monkeypatch.setattr(data_loading.time, "sleep", lambda secondes: None)

    with pytest.raises(RuntimeError, match="Impossible de télécharger"):
        data_loading.download_file(
            "https://example.test/test.csv",
            tmp_path / "test.csv",
            retries=2,
        )

    assert len(appels) == 2


def test_load_year_charge_les_quatre_tables_sans_reseau(tmp_path):
    """Vérifie la lecture locale d'une année et la colonne d'année."""
    config = creer_config(tmp_path)
    dossier_raw = tmp_path / "data" / "raw"
    dossier_raw.mkdir(parents=True)

    for table in data_loading.TABLES:
        (dossier_raw / f"{table}_2025.csv").write_text(
            "Num_Acc;dep\n"
            '"202500000001";"59"\n',
            encoding="utf-8",
        )

    tables = data_loading.load_year(2025, config, download=False)

    assert set(tables) == set(data_loading.TABLES)
    assert all(table["annee_fichier"].tolist() == [2025] for table in tables.values())


def test_load_year_refuse_un_fichier_manquant(tmp_path):
    """Vérifie qu'un chargement hors réseau échoue si un CSV est absent."""
    config = creer_config(tmp_path)
    with pytest.raises(FileNotFoundError, match="absent"):
        data_loading.load_year(2025, config, download=False)


def test_load_all_concatene_toutes_les_tables(tmp_path, monkeypatch):
    """Vérifie la concaténation de deux années en conservant leurs lignes."""
    config = creer_config(tmp_path)

    import pandas as pd

    def fausse_load_year_dataframe(year, config, download=True):
        return {
            table: pd.DataFrame({
                "Num_Acc": [f"{year}-A"],
                "annee_fichier": [year],
            })
            for table in data_loading.TABLES
        }

    monkeypatch.setattr(data_loading, "load_year", fausse_load_year_dataframe)

    tables = data_loading.load_all(config, years=[2024, 2025], download=False)

    assert all(len(table) == 2 for table in tables.values())
    assert all(
        table["annee_fichier"].tolist() == [2024, 2025]
        for table in tables.values()
    )


def test_load_insee_population_normalise_les_codes(tmp_path):
    """Le fichier externe est agrégé au niveau département et sans octets insécables."""
    chemin = tmp_path / "population.csv"
    chemin.write_text(
        "Code département;population\n"
        "1;80000\n"
        "59;2600000\n"
        "59;100000\n",
        encoding="utf-8",
    )
    config = creer_config(tmp_path)

    population = data_loading.load_insee_population(config, path=chemin)

    assert population.set_index("dep").loc["01", "population"] == 80000
    assert population.set_index("dep").loc["59", "population"] == 2700000

def test_load_insee_population_lit_le_format_officiel_insee(tmp_path):
    """Le fichier INSEE donnees_departements.csv (DEP, PMUN) est lu, Corse comprise."""
    chemin = tmp_path / "donnees_departements.csv"
    chemin.write_text(
        "REG;Région;DEP;Département;NBARR;NBCAN;NBCOM;PMUN;PTOT\n"
        "84;Auvergne-Rhône-Alpes;01;Ain;4;23;392;671289;686804\n"
        "94;Corse;2A;Corse-du-Sud;2;11;124;163387;166148\n",
        encoding="utf-8",
    )
    config = creer_config(tmp_path)

    population = data_loading.load_insee_population(config, path=chemin)

    assert population.set_index("dep").loc["01", "population"] == 671289
    assert population.set_index("dep").loc["2A", "population"] == 163387
