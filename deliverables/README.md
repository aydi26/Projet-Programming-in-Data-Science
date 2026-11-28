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
2. exécuter le notebook en entier depuis `deliverables/`, dans l'environnement figé, pour qu'il contienne ses sorties ;
3. vérifier qu'il n'affiche aucune erreur ni chemin personnel, puis committer le notebook et l'export HTML du dashboard qu'il a écrit.
