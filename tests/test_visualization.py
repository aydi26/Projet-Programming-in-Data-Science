"""Tests des fonctions Plotly réutilisables du projet."""

import pandas as pd
import pytest

from src.visualization import (
    libeller,
    tracer_accidents_par_mois,
    tracer_comptage,
    tracer_distribution_numerique,
    tracer_taux_mortel,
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


def test_tracer_taux_mortel_applique_effectif_minimal_et_retourne_taux():
    """Le calcul compare les proportions binaires et exclut les groupes trop petits."""
    frame = pd.DataFrame({
        "zone": ["A", "A", "A", "A", "B"],
        "mortel": [True, False, False, False, True],
    })

    figure = tracer_taux_mortel(frame, "zone", "mortel", "Part mortelle", minimum=2)

    assert list(figure.data[0].x) == ["A"]
    assert list(figure.data[0].y) == [25.0]
    assert figure.data[0].customdata[0][0] == 4


def test_tracer_taux_mortel_refuse_cible_non_binaire():
    """Le taux n'accepte pas une cible catégorielle dont la moyenne serait trompeuse."""
    frame = pd.DataFrame({"groupe": ["A", "A"], "gravite": [1, 4]})

    with pytest.raises(ValueError, match="doit être binaire"):
        tracer_taux_mortel(frame, "groupe", "gravite", "Taux", minimum=1)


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
