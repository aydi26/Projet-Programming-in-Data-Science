"""Tests du script qui ajoute un PNG aux figures Plotly des notebooks.

Ajoutés par Richard le 30/11. Le rendu réel (kaleido + Chrome) n'est pas
testé ici, pour que la CI n'en dépende pas : une fausse fonction de rendu le
remplace.
"""

import base64
import importlib.util
import json
from pathlib import Path

racine_projet = Path(__file__).resolve().parents[1]
specification = importlib.util.spec_from_file_location(
    "ajouter_png_figures", racine_projet / "scripts" / "ajouter_png_figures.py"
)
script = importlib.util.module_from_spec(specification)
specification.loader.exec_module(script)

FAUX_PNG = b"\x89PNG faux"


# Fonction : fausse fonction de rendu, qui note les figures reçues
# Input  : figure (dict) — figure Plotly au format JSON
# Output : bytes — un faux PNG
def faux_rendu(figure, recues=None):
    if recues is not None:
        recues.append(figure)
    return FAUX_PNG


# Fonction : fabriquer un notebook minimal
# Input  : aucun
# Output : dict — une cellule Markdown, une cellule avec une figure Plotly,
#          une cellule avec une simple sortie texte
def notebook_minimal():
    figure = {"data": [{"type": "bar", "x": [1], "y": [2]}], "layout": {}}
    return {
        "cells": [
            {"cell_type": "markdown", "metadata": {}, "source": ["# Titre"]},
            {"cell_type": "code", "metadata": {}, "execution_count": 1, "source": [],
             "outputs": [{"output_type": "display_data", "metadata": {},
                          "data": {script.TYPE_PLOTLY: figure, "text/html": ["<div></div>"]}}]},
            {"cell_type": "code", "metadata": {}, "execution_count": 2, "source": [],
             "outputs": [{"output_type": "stream", "name": "stdout", "text": ["ok\n"]}]},
        ],
        "metadata": {}, "nbformat": 4, "nbformat_minor": 5,
    }


def test_ajoute_un_png_a_chaque_figure_et_garde_la_version_interactive():
    notebook = notebook_minimal()
    recues = []

    nombre = script.ajouter_png(notebook, lambda f: faux_rendu(f, recues))

    donnees = notebook["cells"][1]["outputs"][0]["data"]
    assert nombre == 1
    assert base64.b64decode(donnees[script.TYPE_PNG]) == FAUX_PNG
    assert script.TYPE_PLOTLY in donnees and "text/html" in donnees
    assert recues == [donnees[script.TYPE_PLOTLY]]
    assert notebook["cells"][2]["outputs"] == [
        {"output_type": "stream", "name": "stdout", "text": ["ok\n"]}]


def test_relancer_le_script_remplace_le_png_sans_le_dupliquer(tmp_path):
    chemin = tmp_path / "nb.ipynb"
    chemin.write_text(json.dumps(notebook_minimal(), ensure_ascii=False, indent=1) + "\n",
                      encoding="utf-8")

    assert script.traiter_fichier(chemin, faux_rendu) == 1
    premier = chemin.read_bytes()
    assert script.traiter_fichier(chemin, faux_rendu) == 1

    assert chemin.read_bytes() == premier
    assert b"\r\n" not in premier


def test_un_notebook_sans_figure_n_est_pas_reecrit(tmp_path):
    chemin = tmp_path / "nb.ipynb"
    notebook = notebook_minimal()
    del notebook["cells"][1]
    chemin.write_text(json.dumps(notebook), encoding="utf-8")
    avant = chemin.read_bytes()

    assert script.traiter_fichier(chemin, faux_rendu) == 0
    assert chemin.read_bytes() == avant
