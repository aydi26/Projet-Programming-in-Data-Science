"""
Tableau de bord Dash — Accidents corporels de la circulation routière en France.

Pilote : Oussama — Copilote : Clément.
"""

from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
from dash import Dash, dash_table, dcc, html

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.q1_aggregation import run_q1

TEAM_MEMBERS = ["Richard", "Clément", "Adrian", "Oussama"]
DATASET_NAME = "BAAC — ONISR / Ministère de l'Intérieur"
ACCIDENTS_PATH = PROJECT_ROOT / "data" / "processed" / "accidents.parquet"


# Fonction : charger Q1 depuis les données nettoyées
# Input  : aucune
# Output : tuple (DataFrame ou None, bool données_disponibles)
def load_q1():
    if not ACCIDENTS_PATH.exists():
        return None, False
    accidents = pd.read_parquet(ACCIDENTS_PATH)
    result, population_available = run_q1(accidents)
    return result, population_available


q1, _ = load_q1()


def title(text):
    """Crée un titre Markdown lisible dans le dashboard."""
    return html.H2(text, style={"marginBottom": "8px"})


if q1 is None:
    q1_content = html.Div(
        [
            html.Div(
                "Q1 — Agrégation",
                style={"fontWeight": "bold", "fontSize": "20px"},
            ),
            html.P(
                "Les données nettoyées ne sont pas encore disponibles. "
                "Exécutez `python -m src.data_cleaning` pour produire "
                "data/processed/accidents.parquet.",
                style={"color": "#a33", "maxWidth": "700px"},
            ),
        ],
        style={"padding": "24px"},
    )
else:
    top_departments = q1.head(20)
    figure = px.bar(
        top_departments,
        x="dep",
        y="nombre_accidents",
        color="nombre_accidents_mortels",
        title="Top 20 des départements par nombre d'accidents",
        labels={
            "dep": "Département",
            "nombre_accidents": "Accidents",
            "nombre_accidents_mortels": "Accidents mortels",
        },
    )
    q1_content = html.Div(
        [
            dcc.Graph(figure=figure),
            dash_table.DataTable(
                data=q1.to_dict("records"),
                columns=[{"name": column, "id": column} for column in q1.columns],
                page_size=12,
                sort_action="native",
                style_table={"overflowX": "auto"},
                style_cell={"textAlign": "left", "padding": "8px"},
            ),
        ]
    )

app = Dash(__name__, title="Dashboard BAAC")

app.layout = html.Div(
    [
        html.Header(
            [
                html.H1("Accidents corporels — tableau de bord BAAC"),
                html.P(DATASET_NAME),
                html.P("Équipe : " + " · ".join(TEAM_MEMBERS)),
            ],
            style={"background": "#17324d", "color": "white", "padding": "20px"},
        ),
        dcc.Tabs(
            [
                dcc.Tab(label="Q1 — Agrégation", children=q1_content),
                dcc.Tab(
                    label="Q2 — Motifs fréquents",
                    children=html.Div(
                        "À alimenter par src/q2_frequent_patterns.py.",
                        style={"padding": "24px"},
                    ),
                ),
                dcc.Tab(
                    label="Q3 — Prévision",
                    children=html.Div(
                        "À alimenter par src/q3_forecasting.py.",
                        style={"padding": "24px"},
                    ),
                ),
                dcc.Tab(
                    label="Q4 — Clustering spatial",
                    children=html.Div(
                        "À alimenter par src/q4_spatial_clustering.py.",
                        style={"padding": "24px"},
                    ),
                ),
            ]
        ),
    ],
    style={"fontFamily": "Arial, sans-serif"},
)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port="8050", debug=False)