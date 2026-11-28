"""Tests du script qui assemble le notebook final (sans données ni téléchargement).

Ajoutés par Richard le 28/11 : ils échouent si une modification de src/ casse
une règle du sujet dans le notebook livré (en-tête manquant, nom défini deux
fois, fonction jamais appelée par le main).
"""

import importlib.util
import json
from pathlib import Path

import pytest

racine_projet = Path(__file__).resolve().parents[1]
specification = importlib.util.spec_from_file_location(
    "assembler_notebook", racine_projet / "scripts" / "assembler_notebook.py"
)
assembleur = importlib.util.module_from_spec(specification)
specification.loader.exec_module(assembleur)


# Fonction : fabriquer une liste de cellules de code minimale
# Input  : codes (list[str]) — sources des cellules, le main en dernier
# Output : list[dict] — cellules au format nbformat
def cellules_de_code(codes):
    return [assembleur.cellule("code", code, f"t{i}") for i, code in enumerate(codes)]


def test_le_notebook_du_depot_respecte_les_regles_du_sujet(tmp_path):
    chemin = assembleur.assembler(tmp_path / "notebook.ipynb")
    notebook = json.loads(chemin.read_text(encoding="utf-8"))
    codes = [c for c in notebook["cells"] if c["cell_type"] == "code"]

    assert "if __name__ == \"__main__\":" in "".join(codes[-1]["source"])
    assert len(codes) > 100
    assert b"\r\n" not in chemin.read_bytes()


def test_renommer_change_les_noms_mais_ni_les_attributs_ni_les_textes():
    source = (
        "def ecrire_resultats(x):\n"
        "    # ecrire_resultats reste dans ce commentaire\n"
        "    return objet.ecrire_resultats(x), 'ecrire_resultats'\n"
        "ecrire_resultats(1)\n"
    )

    renomme = assembleur.renommer(source, {"ecrire_resultats": "ecrire_resultats_q1"})

    assert renomme.count("ecrire_resultats_q1") == 2
    assert "objet.ecrire_resultats(x)" in renomme
    assert "# ecrire_resultats reste" in renomme
    assert "'ecrire_resultats'" in renomme


def test_verifier_refuse_une_fonction_sans_entete():
    cellules = cellules_de_code([
        "def sans_entete():\n    return 1",
        'if __name__ == "__main__":\n    sans_entete()',
    ])

    with pytest.raises(ValueError, match="En-tête incomplet"):
        assembleur.verifier_cellules(cellules)


def test_verifier_refuse_un_nom_defini_deux_fois_avec_deux_valeurs():
    cellules = cellules_de_code([
        "SEUIL = 1",
        "SEUIL = 2",
        'if __name__ == "__main__":\n    print(SEUIL)',
    ])

    with pytest.raises(ValueError, match="défini deux fois"):
        assembleur.verifier_cellules(cellules)


def test_verifier_refuse_une_fonction_que_le_main_n_appelle_pas():
    entete = "# Fonction : f\n# Input  : rien\n# Output : rien\n"
    cellules = cellules_de_code([
        entete + "def utilisee():\n    return aidee()",
        entete + "def aidee():\n    return 1",
        entete + "def oubliee():\n    return 2",
        'if __name__ == "__main__":\n    utilisee()',
    ])

    with pytest.raises(ValueError, match="oubliee"):
        assembleur.verifier_cellules(cellules)
