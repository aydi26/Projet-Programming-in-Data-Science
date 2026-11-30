# Livrables (dépôt DVLC)

À déposer par le **chef d'équipe, Richard** (D-006), **avant le mardi 08/12/2026** ; dépôt visé le lundi 07/12. Préfixe des fichiers fixé par le chef d'équipe le 26/11 : **`Richard_kuete`** (D-006).

| Fichier | Contenu | Obligatoire |
|---|---|---|
| `Richard_kuete_notebook.ipynb` | Notebook complet : membres et lien GitHub, imports, fonctions commentées (nom / input / output), cellules markdown pour chaque indicateur, bloc `if __name__ == "__main__":` qui exécute tout et lance le dashboard | ✅ |
| `Richard_kuete_slides.pdf` | Présentation de 5 minutes | ✅ |
| `Richard_kuete_dashboard.html` ou `.pdf` | Preuve que le dashboard fonctionne | Recommandé (sinon −2 pts si aucune preuve) |

## Le notebook final est généré, pas écrit à la main

`python scripts/assembler_notebook.py` le reconstruit depuis `src/`, `dashboard/app.py`, les fonctions de description du notebook 01 et les explications d'indicateurs des notebooks 01 et 04 à 08. Le script refuse d'écrire le notebook si une règle du sujet n'est pas respectée : fonction sans en-tête, nom défini deux fois, fonction jamais appelée par le `main`, `main` qui n'est pas la dernière cellule (contrôlé aussi par `tests/test_assembler_notebook.py`, dans la CI).

**Avant le dépôt (J5, 06/12)**, après le gel du code :
1. `python scripts/assembler_notebook.py` ;
2. exécuter le notebook en entier, **avec le noyau de l'environnement figé** (environ 2 min) :
   `jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=baac --ExecutePreprocessor.timeout=1800 deliverables/Richard_kuete_notebook.ipynb`.
   ⚠️ Sans `kernel_name`, Jupyter prend le noyau `python3`, souvent un autre Python : le cache des étiquettes de Q4, lié à la version de scikit-learn, ne sert plus, et HDBSCAN recalcule tout pendant environ 40 minutes. `baac` est le nom du noyau chez Richard ; chacun met le sien. Remettre ensuite le noyau `python3` dans les métadonnées du notebook, pour qu'il s'ouvre chez n'importe qui ;
3. `python scripts/ajouter_png_figures.py deliverables/Richard_kuete_notebook.ipynb` : ajoute une copie PNG de chaque figure, que GitHub affiche à la place des figures interactives (outil facultatif `kaleido`, voir `requirements.txt`) ;
4. vérifier qu'il n'affiche aucune erreur ni chemin personnel, puis committer le notebook et l'export HTML du dashboard qu'il a écrit.
