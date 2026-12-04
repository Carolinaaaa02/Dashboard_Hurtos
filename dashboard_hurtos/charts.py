from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from .config import CATEGORIA_LABEL, MEDIO_LABEL

PRIMARY = "#1F4E79"
ACCENT = "#E07A1F"
SEQUENCE = [PRIMARY, ACCENT, "#5B8DB8", "#9AA5B1", "#2E8B7A"]
LABELS = {"periodo": "Mes", "cantidad": "Casos", "medio": MEDIO_LABEL, "categoria": CATEGORIA_LABEL}


def _style(fig: go.Figure, title: str) -> go.Figure:
    """Estilo común: título a la izquierda, márgenes compactos, rejilla suave."""
    fig.update_layout(
        title=dict(text=title, x=0, font=dict(size=16)),
        margin=dict(l=10, r=10, t=55, b=10),
        font=dict(size=13),
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="rgba(128,128,128,0.2)", zeroline=False)
    return fig


def trend_chart(monthly: pd.DataFrame) -> go.Figure:
    m = monthly.copy()
    m["promedio_movil"] = m["cantidad"].rolling(3, min_periods=1).mean().round(1)
    fig = go.Figure()
    fig.add_bar(x=m["periodo"], y=m["cantidad"], name="Casos por mes",
                marker_color=PRIMARY, opacity=0.85)
    fig.add_scatter(x=m["periodo"], y=m["promedio_movil"], name="Promedio móvil (3 meses)",
                    mode="lines", line=dict(color=ACCENT, width=3))
    _style(fig, "Evolución mensual de casos")
    fig.update_xaxes(tickformat="%b %Y")
    fig.update_layout(hovermode="x unified", legend=dict(orientation="h", y=1.15, x=0))
    return fig


def medio_chart(data: pd.DataFrame) -> go.Figure:
    fig = px.bar(data.sort_values("cantidad"), x="cantidad", y="medio", orientation="h",
                 text="cantidad", labels=LABELS)
    fig.update_traces(marker_color=PRIMARY, textposition="outside", cliponaxis=False)
    _style(fig, f"Casos por {MEDIO_LABEL.lower()}")
    fig.update_xaxes(visible=False)
    fig.update_yaxes(title=None)
    return fig


def categoria_chart(data: pd.DataFrame) -> go.Figure:
    fig = px.pie(data, names="categoria", values="cantidad", hole=0.55,
                 color_discrete_sequence=SEQUENCE, labels=LABELS)
    fig.update_traces(textinfo="percent", textposition="inside")
    _style(fig, f"Distribución por {CATEGORIA_LABEL.lower()}")
    fig.update_layout(legend=dict(orientation="h", y=-0.05, x=0.5, xanchor="center"))
    return fig


def heatmap_chart(matrix: pd.DataFrame) -> go.Figure:
    fig = px.imshow(matrix, text_auto=True, aspect="auto", color_continuous_scale="Blues",
                    labels={"x": CATEGORIA_LABEL, "y": MEDIO_LABEL, "color": "Casos"})
    _style(fig, f"{MEDIO_LABEL} × {CATEGORIA_LABEL.lower()}")
    fig.update_layout(coloraxis_showscale=False)
    return fig