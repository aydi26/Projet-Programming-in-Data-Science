"""Tests des fonctions Plotly réutilisables du projet."""

import pandas as pd
import plotly.io as pio
import pytest

from src.visualization import (
    GABARIT,
    calculer_taux,
    compter_modalites,
    libeller,
    tracer_accidents_par_mois,
    tracer_comptage,
    tracer_distribution_numerique,
    tracer_taux,
)


def test_libeller_conserve_les_codes_inconnus_et_signale_les_manquants():
    """Les codes non mappés restent identifiables et les valeurs absentes sont lisibles."""
    valeurs = pd.Series(["1", "9", None])

    resultat = libeller(valeurs, {1: "Plein jour"})

    assert resultat.tolist() == ["Plein jour", "Code 9", "Non renseigné"]


def test_tracer_comptage_retourne_figure_et_limite_aux_modalites_demandees():
    """Le graphique expose les effectifs sans afficher implicitement la figure."""
    frame = pd.DataFrame({"dep": ["01", "01", "59", "75", None]})

    figure = tracer_comptage(frame, "dep", "Accidents par département", top_n=2)

    assert list(figure.data[0].x) == [1, 2]
    assert set(figure.data[0].y) == {"01", "59"}
    assert figure.layout.title.text == "Accidents par département"


def test_tracer_comptage_refuse_parametres_ou_donnees_invalides():
    """Une demande sans modalités ou avec top_n invalide échoue explicitement."""
    with pytest.raises(ValueError, match="top_n"):
        tracer_comptage(pd.DataFrame({"x": ["a"]}), "x", "Test", top_n=0)

    with pytest.raises(ValueError, match="Aucune valeur"):
        tracer_comptage(pd.DataFrame({"x": [None]}), "x", "Test")


def test_tracer_taux_applique_effectif_minimal_et_retourne_taux():
    """Le calcul compare les proportions binaires et exclut les groupes trop petits."""
    frame = pd.DataFrame({
        "zone": ["A", "A", "A", "A", "B"],
        "mortel": [True, False, False, False, True],
    })

    figure = tracer_taux(frame, "zone", "mortel", "Part mortelle", minimum=2)

    assert list(figure.data[0].x) == ["A"]
    assert list(figure.data[0].y) == [25.0]
    assert figure.data[0].customdata[0][0] == 4


def test_tracer_taux_refuse_cible_non_binaire():
    """Le taux n'accepte pas une cible catégorielle dont la moyenne serait trompeuse."""
    frame = pd.DataFrame({"groupe": ["A", "A"], "gravite": [1, 4]})

    with pytest.raises(ValueError, match="doit être binaire"):
        tracer_taux(frame, "groupe", "gravite", "Taux", minimum=1)


def test_tracer_distribution_numerique_conserve_les_intervalles_vides():
    """Les classes explicites gardent un effectif par intervalle."""
    frame = pd.DataFrame({"age": [1, 4, 12]})

    figure = tracer_distribution_numerique(
        frame,
        "age",
        "Âges",
        bornes=[0, 5, 10, 15],
    )

    assert len(figure.data[0].x) == 3
    assert list(figure.data[0].y) == [2, 0, 1]


def test_tracer_accidents_par_mois_retourne_douze_mois_dans_ordre_calendaire():
    """Les accidents de plusieurs années sont agrégés par mois civil."""
    frame = pd.DataFrame({
        "date": pd.to_datetime(["2024-01-03", "2024-01-20", "2025-03-02"])
    })

    figure = tracer_accidents_par_mois(frame, "date", "Accidents par mois")

    assert list(figure.data[0].x) == [
        "Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
        "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre",
    ]
    assert list(figure.data[0].y) == [2, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]


def test_libeller_accepte_les_codes_decimaux():
    """Un code lu en décimal (1.0) retrouve le libellé du code entier."""
    resultat = libeller(pd.Series([1.0, None]), {1: "Plein jour"})

    assert resultat.tolist() == ["Plein jour", "Non renseigné"]


@pytest.mark.parametrize("theme", ["none", "plotly"])
def test_axe_des_codes_est_categoriel_quel_que_soit_le_theme(monkeypatch, theme):
    """Les codes numériques et 2A/2B restent des modalités, pas des nombres."""
    monkeypatch.setattr("plotly.express.defaults.template", theme)
    frame = pd.DataFrame({"dep": ["2A", "75", "974"], "mortel": [True, False, False]})

    comptage = tracer_comptage(frame, "dep", "Test")
    taux = tracer_taux(frame, "dep", "mortel", "Test", minimum=1)

    assert comptage.layout.yaxis.type == "category"
    assert taux.layout.xaxis.type == "category"
    assert set(taux.data[0].x) == {"2A", "75", "974"}


def test_tracer_comptage_ordre_naturel_puis_impose():
    """Les heures suivent leur valeur ; une liste impose son propre ordre."""
    frame = pd.DataFrame({"h": ["10", "10", "2", "0"], "j": ["Mardi", "Mardi", "Lundi", "Mardi"]})

    naturel = tracer_comptage(frame, "h", "Test", ordre="naturel")
    impose = tracer_comptage(frame, "j", "Test", ordre=["Lundi", "Mardi"])

    assert list(naturel.data[0].x) == ["0", "2", "10"]
    assert list(naturel.data[0].y) == [1, 1, 2]
    assert naturel.layout.xaxis.type == "category"
    assert list(impose.data[0].x) == ["Lundi", "Mardi"]


def test_tracer_comptage_refuse_un_ordre_invalide():
    """Un ordre inconnu ou incomplet ne fait disparaître aucune modalité en silence."""
    frame = pd.DataFrame({"j": ["Lundi", "Mardi"]})

    with pytest.raises(ValueError, match="ordre"):
        tracer_comptage(frame, "j", "Test", ordre="inconnu")
    with pytest.raises(ValueError, match="Mardi"):
        tracer_comptage(frame, "j", "Test", ordre=["Lundi"])


def test_calculer_taux_ecrit_les_modalites_sans_decimale():
    """Une vitesse stockée en décimal s'affiche 30 et non 30.0."""
    frame = pd.DataFrame({"vma": [30.0, 30.0, None], "mortel": [True, False, True]})

    resultat = calculer_taux(frame, "vma", "mortel", minimum=1)

    assert resultat["vma"].tolist() == ["30"]
    assert resultat["taux"].tolist() == [0.5]


def test_tracer_distribution_sans_bornes_n_embarque_que_les_effectifs():
    """Sans bornes, la figure contient 30 effectifs et non les valeurs brutes."""
    figure = tracer_distribution_numerique(pd.DataFrame({"x": range(1000)}), "x", "Test")

    assert len(figure.data[0].y) == 30
    assert sum(figure.data[0].y) == 1000


def test_tracer_distribution_etiquette_chaque_intervalle_avec_son_effectif():
    """Chaque libellé porte l'effectif de SON intervalle, pas celui d'un voisin."""
    # Valeurs en ordre décroissant : l'ordre d'apparition diffère de celui des
    # classes. Un alignement par position se verrait ici.
    frame = pd.DataFrame({"x": [95, 95, 95, 55, 55, 5]})

    figure = tracer_distribution_numerique(frame, "x", "Test", bornes=[0, 10, 60, 100])

    assert list(figure.data[0].x) == ["[0 ; 10]", "]10 ; 60]", "]60 ; 100]"]
    assert list(figure.data[0].y) == [1, 2, 3]


def test_compter_modalites_est_la_source_unique_du_comptage():
    """Le constat du notebook et la figure lisent le même comptage normalisé."""
    frame = pd.DataFrame({"vma": [30.0, 30.0, 50.0, None]})

    comptes, total = compter_modalites(frame, "vma")
    figure = tracer_comptage(frame, "vma", "Test")

    assert comptes.index.tolist() == ["30", "50"]      # et non "30.0"
    assert total == 3                                   # le manquant est exclu
    assert set(figure.data[0].y) == set(comptes.index)


def test_compter_modalites_tranche_les_ex_aequo_de_facon_reproductible():
    """À effectif égal, le top_n ne dépend pas de l'ordre interne de pandas."""
    frame = pd.DataFrame({"x": ["b", "b", "c", "a"]})

    premiers = [compter_modalites(frame, "x", top_n=2)[0].index.tolist() for _ in range(5)]

    assert premiers == [["b", "a"]] * 5


def test_tracer_comptage_refuse_de_tronquer_un_axe_en_ordre_naturel():
    """Un axe naturel tronqué aurait des trous : mieux vaut refuser que tromper."""
    frame = pd.DataFrame({"h": ["1"] * 10 + ["2"] * 9 + ["20"] * 8 + ["21"] * 7})

    with pytest.raises(ValueError, match="4 modalités pour top_n=2"):
        tracer_comptage(frame, "h", "Test", top_n=2, ordre="naturel")

    assert list(tracer_comptage(frame, "h", "Test", top_n=4, ordre="naturel").data[0].x) == [
        "1", "2", "20", "21",
    ]


def test_tracer_taux_top_n_garde_les_taux_les_plus_eleves():
    """Avec trop de modalités pour être lues, on ne garde que les taux du haut."""
    frame = pd.DataFrame({
        "dep": ["01"] * 4 + ["02"] * 4 + ["03"] * 4,
        "mortel": [True, True, True, False] + [True, False, False, False] + [False] * 4,
    })

    figure = tracer_taux(frame, "dep", "mortel", "Test", minimum=1, top_n=2)

    assert list(figure.data[0].x) == ["02", "01"]
    assert list(figure.data[0].y) == [25.0, 75.0]


def test_les_figures_imposent_le_meme_gabarit_que_le_dashboard(monkeypatch):
    """Le rendu ne dépend pas du thème ambiant du notebook qui appelle le module."""
    monkeypatch.setattr("plotly.express.defaults.template", "plotly")
    frame = pd.DataFrame({"dep": ["75", "92"], "mortel": [True, False]})

    dates = pd.DataFrame({"d": pd.to_datetime(["2024-01-03"])})
    figures = [
        tracer_comptage(frame, "dep", "Test"),
        tracer_taux(frame, "dep", "mortel", "Test", minimum=1),
        tracer_distribution_numerique(pd.DataFrame({"x": [1, 2, 3]}), "x", "Test"),
        tracer_accidents_par_mois(dates, "d", "Test"),
    ]

    attendu = pio.templates[GABARIT].to_plotly_json()
    for figure in figures:
        assert figure.layout.template.to_plotly_json() == attendu
        assert figure.layout.plot_bgcolor == "white"


# Les tables Parquet n'arrivent pas en types numpy : selon la version de pandas,
# accident_mortel est "boolean" ou "bool[pyarrow]", les codes sont des catégories
# et les tranches d'âge sortent de pd.cut. Ces trois formes sont exactement celles
# que le notebook 04 passe au module, et aucune n'était couverte.
@pytest.mark.parametrize("dtype", ["bool", "boolean", "bool[pyarrow]"])
def test_calculer_taux_accepte_les_cibles_booleennes_des_parquet(dtype):
    """La cible binaire est acceptée quel que soit le dtype issu du Parquet."""
    frame = pd.DataFrame({
        "dep": ["75"] * 4,
        "mortel": pd.array([True, False, False, False], dtype=dtype),
    })

    resultat = calculer_taux(frame, "dep", "mortel", minimum=1)

    assert resultat["taux"].tolist() == [0.25]
    assert resultat["effectif"].tolist() == [4]


def test_calculer_taux_accepte_un_groupe_categoriel_et_des_tranches():
    """Les codes BAAC sont des catégories et les tranches d'âge viennent de pd.cut."""
    frame = pd.DataFrame({
        "grav": pd.Categorical(["2", "4", "4", "2"]),
        "age": [5, 20, 30, 80],
        "tue": [1, 0, 0, 1],
    })
    frame["tranche"] = pd.cut(frame["age"], bins=[0, 17, 110], include_lowest=True)

    par_code = calculer_taux(frame, "grav", "tue", minimum=1)
    par_tranche = calculer_taux(frame, "tranche", "tue", minimum=1)

    assert par_code.set_index("grav")["taux"].to_dict() == {"4": 0.0, "2": 1.0}
    assert par_tranche["effectif"].tolist() == [3, 1]


def test_libeller_accepte_une_colonne_categorielle():
    """grav, lum et catv sortent du nettoyage en catégories, pas en texte."""
    resultat = libeller(pd.Series(pd.Categorical(["2", "9", None])), {2: "Tué"})

    assert resultat.tolist() == ["Tué", "Code 9", "Non renseigné"]


def test_tracer_prevision_affiche_la_bande_seulement_si_elle_existe():
    """Q3 : bande + observé + prévision ; sans intervalle (naïf), pas de bande."""
    from src.visualization import tracer_prevision

    index = pd.date_range("2026-01-01", periods=3, freq="MS")
    historique = pd.Series([1.0, 2.0, 3.0], index=index - pd.DateOffset(years=1))
    avec = pd.DataFrame({"prevision": [1.0, 2, 3], "bas": [0.0, 1, 2], "haut": [2.0, 3, 4]}, index=index)
    sans = avec.assign(bas=float("nan"), haut=float("nan"))

    assert len(tracer_prevision(historique, avec, "t").data) == 3
    assert len(tracer_prevision(historique, sans, "t").data) == 2


def test_tracer_profil_saisonnier_colore_selon_le_signe():
    from src.visualization import (
        COULEUR_AGGRAVANT, COULEUR_PROTECTEUR, tracer_profil_saisonnier,
    )

    profil = pd.DataFrame({"libelle": ["janv.", "juin"], "ecart_pct": [-10.0, 15.0]})

    figure = tracer_profil_saisonnier(profil, "t")

    assert list(figure.data[0].marker.color) == [COULEUR_PROTECTEUR, COULEUR_AGGRAVANT]


def test_tracer_regles_mortalite_affiche_les_deux_effectifs_au_survol():
    """Q2 : « 4 041 mortels sur 24 783 accidents », et non un effectif ambigu."""
    from src.visualization import tracer_regles_mortalite

    regles = pd.DataFrame({
        "circonstances": ["A + B", "C"],
        "lift": [2.83, 0.46],
        "confidence": [0.163, 0.026],
        "accidents_mortels": [4041, 900],
        "accidents_concernes": [24783, 34615],
    })

    figure = tracer_regles_mortalite(regles, "t")

    survols = [texte for trace in figure.data for texte in trace.customdata]
    assert "16.3 % de mortels<br>4 041 mortels sur 24 783 accidents" in survols


# ---------------------------------------------------------------------
# Vues de synthèse du dashboard (ajoutées par Richard)
# ---------------------------------------------------------------------

from src.visualization import (
    COULEUR_REFERENCE,
    COULEUR_SERIE,
    tracer_balayage_support,
    tracer_comparaison_erreurs,
    tracer_effets_estimes,
    tracer_totaux_annuels,
    tracer_volume_gravite,
)


def test_tracer_totaux_annuels_somme_par_annee_et_grise_les_annees_marquees():
    """Une barre par année, son total exact, et 2020 en gris de référence."""
    mois = pd.date_range("2019-01-01", periods=24, freq="MS")
    serie = pd.Series(range(24), index=mois)

    graphique = tracer_totaux_annuels(serie, "Totaux", annees_marquees=[2020])

    assert list(graphique.data[0].x) == ["2019", "2020"]
    assert list(graphique.data[0].y) == [sum(range(12)), sum(range(12, 24))]
    assert list(graphique.data[0].marker.color) == [COULEUR_SERIE, COULEUR_REFERENCE]


def test_tracer_volume_gravite_utilise_une_abscisse_logarithmique():
    """De 19 à 33 000 accidents : l'axe log évite d'écraser les petits territoires."""
    resultat = pd.DataFrame({"dep": ["75", "975", "48"], "n": [33111, 19, 0], "t": [0.8, 5.3, 9.0]})

    graphique = tracer_volume_gravite(resultat, "dep", "n", "t", "Nuage", reference=5.75)

    assert graphique.layout.xaxis.type == "log"
    assert list(graphique.data[0].text) == ["75", "975"]      # volume nul écarté (log)
    assert graphique.layout.shapes[0].y0 == 5.75


def test_tracer_balayage_support_marque_le_seuil_retenu():
    balayage = pd.DataFrame({"support_minimal": [0.05, 0.01], "regles_vers_cible": [0, 77],
                             "accidents_mortels_minimum": [19136, 3827]})

    graphique = tracer_balayage_support(balayage, "Balayage", support_retenu=0.01)

    assert graphique.layout.shapes[0].x0 == 0.01
    assert "3 827" in graphique.data[0].customdata[1]


def test_tracer_comparaison_erreurs_une_serie_par_modele():
    evaluation = pd.DataFrame({
        "modèle": ["SARIMA", "SARIMA", "naïf", "naïf"],
        "période": [2024, 2025, 2024, 2025],
        "MAE": [255.4, 151.1, 319.3, 165.9],
    })

    graphique = tracer_comparaison_erreurs(evaluation, "MAE", "Erreurs")

    assert [trace.name for trace in graphique.data] == ["SARIMA", "naïf"]
    assert graphique.layout.barmode == "group"


def test_tracer_effets_estimes_moustaches_asymetriques():
    """Les moustaches vont de bas à haut, même si l'intervalle n'est pas centré."""
    effets = pd.DataFrame({"mois": ["2020-04"], "effet": [-2985.0], "bas": [-4035.0],
                           "haut": [-1935.0], "effet_pct": [-71.2], "p_valeur": [0.0]})

    graphique = tracer_effets_estimes(effets, "Effets")
    barres = graphique.data[0]

    assert list(barres.error_y.array) == [1050.0]
    assert list(barres.error_y.arrayminus) == [1050.0]
    assert "-71.2 %" in barres.customdata[0]


def test_tracer_clusters_q4_retourne_une_carte_hors_ligne():
    from src.visualization import tracer_clusters_q4

    clusters = pd.DataFrame({
        "cluster": [0, 1],
        "lat": [48.85, 43.30],
        "long": [2.35, 5.37],
        "nombre_accidents": [120, 45],
        "nombre_accidents_mortels": [4, 3],
        "taux_mortalite_accidents_pct": [3.33, 6.67],
    })

    figure = tracer_clusters_q4(clusters)

    assert figure.data[0].type == "scattergeo"   # SVG : pas de WebGL ni de fond en ligne
    assert list(figure.data[0].lat) == [48.85, 43.30]
    assert list(figure.data[0].lon) == [2.35, 5.37]


def test_tracer_clusters_q4_refuse_un_taux_hors_limites():
    from src.visualization import tracer_clusters_q4

    clusters = pd.DataFrame({
        "cluster": [0],
        "lat": [48.85],
        "long": [2.35],
        "nombre_accidents": [10],
        "nombre_accidents_mortels": [11],
        "taux_mortalite_accidents_pct": [110.0],
    })

    with pytest.raises(ValueError, match="compris entre 0 et 100"):
        tracer_clusters_q4(clusters)
