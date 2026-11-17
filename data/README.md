# Données

| Dossier | Contenu | Produit par | Versionné |
|---|---|---|---|
| `raw/` | CSV bruts BAAC téléchargés depuis data.gouv.fr, **jamais modifiés** | `src/data_loading.py` | ❌ |
| `processed/` | Tables nettoyées, typées et jointes (Parquet) | `src/data_cleaning.py` | ❌ |
| `final/` | Tables prêtes pour les 4 requêtes et le dashboard | `src/feature_engineering.py`, `src/analysis.py` | ✅ (< 50 Mo) |
| `external/` | Données complémentaires (population INSEE par département…) | `src/data_loading.py` | ❌ |

**Règle** : rien n'est déposé ou modifié à la main ici. Tout fichier doit pouvoir être régénéré par le code.

Source, structure et qualité des données : voir [`docs/dataset.md`](../docs/dataset.md).
