"""
ajouter_png_figures.py — Ajoute une image PNG à chaque figure Plotly d'un notebook.

Les figures Plotly sont enregistrées au format interactif
(application/vnd.plotly.v1+json). Jupyter, VS Code et nbviewer les affichent,
mais pas GitHub, qui ne montre qu'une case vide. Ce script ajoute, dans la même
sortie, une copie statique au format image/png : Jupyter garde la version
interactive, et GitHub affiche l'image.

Le notebook n'est pas réexécuté : seules les figures déjà calculées sont
converties, donc aucun résultat ne change. Relancer le script remplace les PNG
existants.

Usage (après chaque exécution d'un notebook) :
    python scripts/ajouter_png_figures.py notebooks/04_eda.ipynb deliverables/Richard_kuete_notebook.ipynb

Dépendance : kaleido (outil facultatif, voir requirements.txt), qui utilise
Chrome ou Edge installé sur la machine.

Auteur : Richard (demande de l'équipe, 30/11)
"""

from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

TYPE_PLOTLY = "application/vnd.plotly.v1+json"
TYPE_PNG = "image/png"
LARGEUR_PAR_DEFAUT = 1000   # px, quand la figure ne fixe pas sa largeur
HAUTEUR_PAR_DEFAUT = 550    # px, valeur par défaut de Plotly quand elle n'est pas fixée


# Fonction : convertir une figure Plotly (dictionnaire JSON) en PNG
# Input  : figure (dict) — contenu de la sortie application/vnd.plotly.v1+json
# Output : bytes — l'image PNG
# Note   : la taille fixée par la figure est respectée, sinon 1000 × 550 px.
def rendre_png(figure):
    import plotly.io as pio

    fig = pio.from_json(json.dumps(figure))
    largeur = fig.layout.width or LARGEUR_PAR_DEFAUT
    hauteur = fig.layout.height or HAUTEUR_PAR_DEFAUT
    return pio.to_image(fig, format="png", width=largeur, height=hauteur)


# Fonction : ajouter un PNG à chaque sortie Plotly d'un notebook chargé
# Input  : notebook (dict) — le notebook lu en JSON, modifié sur place
#          rendre (callable) — fonction figure -> bytes PNG (rendre_png par défaut)
# Output : int — nombre de figures converties
def ajouter_png(notebook, rendre=rendre_png):
    nombre = 0
    for cellule in notebook.get("cells", []):
        if cellule.get("cell_type") != "code":
            continue
        for sortie in cellule.get("outputs", []):
            donnees = sortie.get("data", {})
            if TYPE_PLOTLY not in donnees:
                continue
            image = rendre(donnees[TYPE_PLOTLY])
            donnees[TYPE_PNG] = base64.b64encode(image).decode("ascii")
            nombre += 1
    return nombre


# Fonction : traiter un fichier notebook sur disque
# Input  : chemin (Path) — notebook .ipynb à modifier
# Output : int — nombre de figures converties
# Note   : réécrit le fichier en UTF-8 et fins de ligne LF, au format de Jupyter
#          (indentation de 1, caractères non ASCII conservés).
def traiter_fichier(chemin, rendre=rendre_png):
    chemin = Path(chemin)
    notebook = json.loads(chemin.read_text(encoding="utf-8"))
    nombre = ajouter_png(notebook, rendre)
    if nombre:
        texte = json.dumps(notebook, ensure_ascii=False, indent=1) + "\n"
        chemin.write_bytes(texte.encode("utf-8"))
    return nombre


# Fonction : point d'entrée en ligne de commande
# Input  : arguments (list[str]) — chemins des notebooks
# Output : int — code de sortie (0 si tout s'est bien passé)
def main(arguments):
    if not arguments:
        print(__doc__)
        return 1
    for chemin in arguments:
        print(f"{chemin} : {traiter_fichier(chemin)} figure(s) converties")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
