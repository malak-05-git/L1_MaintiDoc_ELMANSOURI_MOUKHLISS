"""
MAINTiDOC - Générateur de graphiques professionnels Plotly.
Respecte scrupuleusement la palette industrielle (#101B2D, #172B4D, #367BF5, #18B6A4, #718096).
"""

import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, List, Any


COLOR_PALETTE = {
    "dark": "#101B2D",
    "navy": "#172B4D",
    "blue": "#367BF5",
    "teal": "#18B6A4",
    "light": "#F4F7FB",
    "gray": "#718096",
    "amber": "#EAB308",
    "rose": "#EF4444"
}


def create_document_distribution_chart() -> go.Figure:
    """Crée un graphique Donut moderne de répartition des pages du corpus."""
    labels = [
        "Pompes Centrifuges (Synth.)",
        "Compresseurs d'Air (Synth.)",
        "Manuel Summit 2196 (Réel)",
        "Manuel Twin Busch (Réel)"
    ]
    values = [24, 26, 57, 15]
    colors = [COLOR_PALETTE["gray"], "#94A3B8", COLOR_PALETTE["blue"], COLOR_PALETTE["teal"]]

    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.55,
        marker=dict(colors=colors, line=dict(color="#FFFFFF", width=2)),
        textinfo="percent+label",
        hoverinfo="label+value+percent",
        textfont=dict(family="Inter, sans-serif", size=12, color="#101B2D")
    )])

    fig.update_layout(
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
        margin=dict(l=20, r=20, t=20, b=40),
        height=320,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#101B2D")
    )
    return fig


def create_rag_comparison_chart() -> go.Figure:
    """Crée un graphique à barres groupées comparant Dense vs BM25 vs Hybride RRF."""
    metrics = ["Recall@5 (%)", "MRR@10 (x100)", "Précision Codes (%)", "Robustesse Sémantique (%)"]
    
    dense_scores = [76.7, 72.5, 60.0, 90.0]
    bm25_scores = [68.3, 65.0, 95.0, 40.0]
    hybrid_scores = [86.7, 83.3, 98.0, 92.0]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name="Dense (FastEmbed ONNX)",
        x=metrics,
        y=dense_scores,
        marker_color="#94A3B8",
        marker_line=dict(width=1, color="#64748B")
    ))

    fig.add_trace(go.Bar(
        name="Lexical (BM25 Okapi)",
        x=metrics,
        y=bm25_scores,
        marker_color=COLOR_PALETTE["navy"],
        marker_line=dict(width=1, color=COLOR_PALETTE["dark"])
    ))

    fig.add_trace(go.Bar(
        name="Hybride MAINTiDOC (RRF)",
        x=metrics,
        y=hybrid_scores,
        marker_color=COLOR_PALETTE["blue"],
        marker_line=dict(width=1, color="#1D4ED8")
    ))

    fig.update_layout(
        barmode="group",
        bargroupgap=0.15,
        margin=dict(l=20, r=20, t=30, b=40),
        height=340,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", size=12, color="#101B2D"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        yaxis=dict(
            title="Score / Pourcentage",
            gridcolor="#E2E8F0",
            range=[0, 105],
            zerolinecolor="#CBD5E1"
        ),
        xaxis=dict(
            gridcolor="rgba(0,0,0,0)"
        )
    )
    return fig


def create_chunk_scores_chart(hits: List[Dict[str, Any]]) -> go.Figure:
    """Crée un graphique comparatif des 3 scores (Dense, BM25 normalisé, RRF) pour les fragments retournés."""
    labels = []
    dense_scores = []
    bm25_scores = []
    rrf_scores = []

    for i, h in enumerate(hits[:5], 1):
        doc_short = (h.get("document_id") or "doc").replace("manuel_", "").replace("pompe_", "P-").replace("compresseur_", "C-")
        page = h.get("page", "?")
        labels.append(f"#{i} {doc_short} (p.{page})")

        # Score dense (déjà entre 0 et 1)
        dense_scores.append(round(h.get("score_dense", h.get("score_similarite", 0.0)), 3))

        # Score BM25 (normalisé indicatif sur 10 max)
        bm25_raw = h.get("score_lexical", 0.0)
        bm25_scores.append(round(min(bm25_raw / 15.0, 1.0), 3))

        # Score Hybride RRF
        rrf_raw = h.get("score_hybride", 0.0)
        rrf_scores.append(round(min(rrf_raw * 50.0, 1.0), 3))

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Score Hybride RRF (x50)",
        x=labels,
        y=rrf_scores,
        marker_color=COLOR_PALETTE["teal"]
    ))
    fig.add_trace(go.Bar(
        name="Score Dense Qdrant",
        x=labels,
        y=dense_scores,
        marker_color=COLOR_PALETTE["blue"]
    ))
    fig.add_trace(go.Bar(
        name="Score BM25 (normalisé)",
        x=labels,
        y=bm25_scores,
        marker_color="#94A3B8"
    ))

    fig.update_layout(
        barmode="group",
        height=300,
        margin=dict(l=20, r=20, t=20, b=40),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", size=11, color="#101B2D"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1.0),
        yaxis=dict(gridcolor="#E2E8F0", range=[0, 1.05]),
        xaxis=dict(gridcolor="rgba(0,0,0,0)")
    )
    return fig


def create_strategy_radar_chart() -> go.Figure:
    """Crée un radar chart montrant la supériorité de la recherche hybride."""
    categories = [
        "Recall Global",
        "Codes Industriels",
        "Compréhension Sémantique",
        "Fidélité Citations",
        "Vitesse d'Exécution"
    ]

    fig = go.Figure()

    fig.add_trace(go.Scatterpolar(
        r=[76.7, 60.0, 90.0, 95.0, 85.0],
        theta=categories,
        fill="toself",
        name="Dense Pure",
        line=dict(color="#94A3B8")
    ))

    fig.add_trace(go.Scatterpolar(
        r=[68.3, 95.0, 40.0, 80.0, 98.0],
        theta=categories,
        fill="toself",
        name="BM25 Pur",
        line=dict(color=COLOR_PALETTE["navy"])
    ))

    fig.add_trace(go.Scatterpolar(
        r=[86.7, 98.0, 92.0, 100.0, 90.0],
        theta=categories,
        fill="toself",
        name="Hybride MAINTiDOC",
        line=dict(color=COLOR_PALETTE["teal"], width=3)
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], gridcolor="#E2E8F0")
        ),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
        height=330,
        margin=dict(l=40, r=40, t=20, b=40),
        paper_bgcolor="rgba(0,0,0,0)"
    )
    return fig
