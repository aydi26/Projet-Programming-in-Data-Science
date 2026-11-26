"""
Tests du dashboard (dashboard/app.py).

Base du dashboard : Oussama — version branchée sur data/final/ : Richard.
Ces tests lisent les tables versionnées de data/final/ : aucun téléchargement,
aucune donnée brute, aucun serveur lancé.
"""

import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import pytest

racine_projet = Path(__file__).resolve().parents[1]
for chemin in (racine_projet, racine_projet / "dashboard"):
    if str(chemin) not in sys.path:
        sys.path.insert(0, str(chemin))

import app as dashboard

# Dash 4.5 annonce le retrait de DataTable pour une FUTURE version majeure :
# la version figée (requirements.txt) le fournit, l'avertissement est sans effet ici.
pytestmark = pytest.mark.filterwarnings(
    "ignore::DeprecationWarning:dash.development.base_component"
)


@pytest.fixture(scope="module")
def tables():
    return dashboard.charger_tables()


# Fonction : rassembler tous les identifiants d'un arbre de composants Dash
# Input  : composant (composant Dash, liste ou texte)
# Output : set[str] — identifiants trouvés
def identifiants(composant):
    trouves = set()
    if getattr(composant, "id", None):
        trouves.add(composant.id)
    enfants = getattr(composant, "children", None)
    if isinstance(enfants, (list, tuple)):
        for enfant in enfants:
            trouves |= identifiants(enfant)
    elif enfants is not None and not isinstance(enfants, str):
        trouves |= identifiants(enfants)
    # Les libellés des contrôles portent le composant dans leur liste d'enfants
    return trouves


def test_charger_tables_lit_les_codes_departement_en_texte(tables):
    """« 2A » et « 01 » restent des codes : lus en nombre, ils seraient perdus."""
    codes = set(tables["q1_departements"]["dep"])

    assert {"2A", "2B", "01", "971"} <= codes
    assert isinstance(tables["q3_serie_mensuelle"].index, pd.DatetimeIndex)


def test_charger_tables_signale_le_module_a_relancer(tmp_path):
    """Une table absente donne le module qui la produit, pas une erreur pandas obscure."""
    with pytest.raises(FileNotFoundError, match="q1_aggregation"):
        dashboard.charger_tables(tmp_path)


def test_les_tables_des_requetes_comptent_les_memes_accidents(tables):
    """Q1 et Q3 portent sur les mêmes 382 721 accidents."""
    dashboard.verifier_tables(tables)
    chiffres = dashboard.chiffres_cles(tables)

    assert chiffres["accidents"] == 382_721
    assert chiffres["mortels"] == 22_021
    assert chiffres["taux_base"] == pytest.approx(5.7538, abs=1e-4)


def test_verifier_tables_detecte_une_table_perimee(tables):
    """Une série Q3 qui ne totalise plus comme Q1 est refusée."""
    perimees = dict(tables)
    perimees["q3_serie_mensuelle"] = tables["q3_serie_mensuelle"].iloc[:-1]

    with pytest.raises(ValueError, match="incohérents"):
        dashboard.verifier_tables(perimees)


def test_filtrer_departements_separe_metropole_et_outre_mer(tables):
    """96 départements en métropole ; les codes à 3 caractères sont outre-mer."""
    departements = tables["q1_departements"]
    metropole = dashboard.filtrer_departements(departements, "metropole")
    outre_mer = dashboard.filtrer_departements(departements, "outre_mer")

    assert len(metropole) == 96
    assert len(metropole) + len(outre_mer) == len(departements)
    assert (outre_mer["dep"].str.len() == 3).all()


def test_filtrer_departements_applique_l_effectif_minimal(tables):
    """Sous le seuil, un territoire n'est pas classé (taux trop instables)."""
    retenus = dashboard.filtrer_departements(tables["q1_departements"], "tous", 1000)

    assert (retenus["nombre_accidents"] >= 1000).all()
    assert "975" not in set(retenus["dep"])


def test_vues_q1_respecte_le_nombre_de_territoires_demande(tables):
    """Le classement montre top_n barres ; la table garde tous les territoires retenus."""
    classement, dispersion, table = dashboard.vues_q1(
        tables, "taux_annuel_moyen_pour_100k", "metropole", top_n=10
    )

    assert len(classement.data[0].x) == 10
    assert isinstance(dispersion, go.Figure)
    assert len(table) == len(dashboard.filtrer_departements(
        tables["q1_departements"], "metropole", dashboard.EFFECTIF_MINIMAL))


def test_vues_q1_refuse_un_indicateur_inconnu(tables):
    with pytest.raises(ValueError, match="Indicateur"):
        dashboard.vues_q1(tables, "population")


def test_filtrer_regles_par_lift_famille_et_recherche(tables):
    """Les trois filtres de Q2 se cumulent."""
    regles = tables["q2_regles_mortalite"]

    aggravantes = dashboard.filtrer_regles(regles, lift_min=1.0)
    meteo = dashboard.filtrer_regles(regles, familles=["Météo"])
    nuit = dashboard.filtrer_regles(regles, recherche="nuit")

    assert (aggravantes["lift"] >= 1).all() and len(aggravantes) < len(regles)
    assert meteo["circonstances"].str.contains("Météo=").all()
    assert nuit["circonstances"].str.lower().str.contains("nuit").all()
    assert len(nuit) > 0


def test_vues_q2_sans_regle_ne_plante_pas(tables):
    """Des filtres trop stricts donnent un message, pas une exception."""
    figure, table, resume = dashboard.vues_q2(tables, lift_min=50, lift_max=60)

    assert figure is None and table.empty
    assert "Aucune règle" in resume


def test_vue_prevision_limite_la_fenetre(tables):
    """La fenêtre « 3 dernières années » ne garde que l'historique récent."""
    figure = dashboard.vue_prevision(tables, depuis=2023)
    observe = next(trace for trace in figure.data if trace.name == "Observé")

    assert pd.Timestamp(min(observe.x)).year == 2023


def test_onglet_q4_en_attente_annonce_le_contrat():
    """Sans tables Q4, l'onglet dit ce qu'il attend au lieu de planter."""
    texte = " ".join(bloc[1] for bloc in dashboard.blocs_q4({}) if bloc[0] == "texte")

    assert "q4_clusters.csv" in texte
    assert "en attente" in texte


def test_onglet_q4_affiche_une_carte_des_que_les_clusters_existent():
    """Une table q4 avec lat et long suffit à produire la carte."""
    clusters = pd.DataFrame({
        "cluster": [0, 1], "lat": [48.85, 45.76], "long": [2.35, 4.83],
        "nombre_accidents": [5000, 2000], "taux_mortalite_accidents_pct": [0.8, 1.9],
    })

    blocs = dashboard.blocs_q4({"q4_clusters": clusters})
    figures = [bloc[1] for bloc in blocs if bloc[0] == "figure"]

    assert len(figures) == 1
    assert figures[0].data[0].type == "scattermap"


def test_markdown_vers_html_echappe_et_met_en_forme():
    """Le texte est échappé AVANT la mise en forme : pas d'injection HTML."""
    rendu = dashboard.markdown_vers_html("**Gras** <b>x</b>\n\n- un `code`\n- deux")

    assert "<strong>Gras</strong>" in rendu
    assert "&lt;b&gt;" in rendu
    assert "<ul><li>un <code>code</code></li><li>deux</li></ul>" in rendu


def test_creer_app_relie_chaque_callback_a_des_composants_existants(tables):
    """Chaque Input et Output des callbacks désigne un composant du layout."""
    app = dashboard.creer_app(tables)
    presents = identifiants(app.layout)

    assert len(app.callback_map) == 3
    for sorties, definition in app.callback_map.items():
        for entree in definition["inputs"]:
            assert entree["id"] in presents
        # Clé à plusieurs sorties : "..q1-classement.figure...q1-table.data.."
        for sortie in sorties.strip(".").split("..."):
            assert sortie.split(".")[0] in presents


def test_creer_app_affiche_equipe_dataset_et_six_onglets(tables):
    """Exigence T3 : les noms des membres et le nom du dataset sont affichés."""
    app = dashboard.creer_app(tables)
    entete = str(app.layout.children[0])

    for membre in ["Richard", "Clément", "Adrian", "Oussama"]:
        assert membre in entete
    assert "BAAC" in entete
    assert len(app.layout.children[1].children) == 6


def test_exporter_html_produit_une_page_autonome(tables, tmp_path):
    """L'export contient les 6 sections, l'équipe et Plotly intégré une seule fois."""
    chemin = dashboard.exporter_html(tables, tmp_path / "dashboard.html")
    page = chemin.read_text(encoding="utf-8")

    for cle, _ in dashboard.ONGLETS:
        assert f'<section id="{cle}">' in page
    assert "Oussama" in page and "BAAC" in page
    assert page.count("plotly.js v") == 1          # bibliothèque intégrée une fois
    assert "<script src=" not in page              # aucun script externe : s'ouvre hors ligne
    assert "\r\n" not in page
