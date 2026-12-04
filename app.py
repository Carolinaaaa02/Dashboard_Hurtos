"""Dashboard interactivo: hurto de motocicletas y automotores en Funza (Streamlit)."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard_hurtos import charts, kpis
from dashboard_hurtos.api import fetch_dataset
from dashboard_hurtos.cleaning import clean, standardize
from dashboard_hurtos.config import (
    CATEGORIA_LABEL,
    DEFAULT_COLUMN_MAP,
    DEFAULT_DATASET_ID,
    DEFAULT_WHERE,
    MEDIO_LABEL,
)

# 1. Configuración de página
st.set_page_config(
    page_title="Funza en Datos · Seguridad Ciudadana",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# 2. Estilos CSS personalizados
st.markdown(
    """
    <style>
    /* Contenedor principal */
    .block-container {
        padding-top: 2.2rem;
        padding-bottom: 3rem;
        max-width: 1280px;
    }

    /* Encabezado principal */
    .dashboard-header {
        margin-bottom: 1.5rem;
        padding-bottom: 1rem;
        border-bottom: 1px solid rgba(128, 128, 128, 0.2);
    }
    .dashboard-title {
        font-size: 2.1rem;
        font-weight: 800;
        letter-spacing: -0.6px;
        margin: 0;
        line-height: 1.2;
    }
    .dashboard-subtitle {
        font-size: 0.95rem;
        opacity: 0.72;
        margin-top: 0.3rem;
    }

    /* Tarjetas de Métricas (KPIs) */
    [data-testid="stMetric"] {
        border: 1px solid rgba(128, 128, 128, 0.2);
        border-radius: 14px;
        padding: 18px 20px;
        background: rgba(128, 128, 128, 0.04);
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.03);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 14px rgba(0, 0, 0, 0.06);
    }
    [data-testid="stMetricLabel"] p {
        font-size: 0.82rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.4px;
        opacity: 0.7;
        margin-bottom: 4px;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.75rem;
        font-weight: 800;
        letter-spacing: -0.5px;
    }
    [data-testid="stMetricValue"] > div {
        white-space: normal;
        line-height: 1.15;
    }

    /* Pestañas (Tabs) */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1.5rem;
        margin-bottom: 1rem;
    }
    .stTabs [data-baseweb="tab"] {
        font-weight: 600;
        font-size: 0.95rem;
        padding-bottom: 0.6rem;
    }

    /* Ocultar elementos innecesarios de Streamlit */
    #MainMenu, footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

MAP_FIELDS = {
    "fecha": "Columna de fecha",
    "categoria": f"Columna de {CATEGORIA_LABEL.lower()}",
    "medio": f"Columna de {MEDIO_LABEL.lower()}",
    "cantidad": "Columna de cantidad (opcional)",
}


def fmt_int(n: int) -> str:
    return f"{n:,}".replace(",", ".")  # 1.234 (formato colombiano)


def fmt_pct(x: float) -> str:
    return f"{x:+.1f}%".replace(".", ",")  # +12,5%


def polish_chart(fig: go.Figure, height: int = 380, legend_bottom: bool = False) -> go.Figure:
    """Corrige superposición de títulos y leyendas en Plotly."""
    if legend_bottom:
        legend_cfg = dict(
            orientation="h",
            yanchor="top",
            y=-0.08,
            xanchor="center",
            x=0.5,
        )
        margins = dict(t=55, b=70, l=20, r=20)
    else:
        legend_cfg = dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
        )
        margins = dict(t=68, b=40, l=45, r=25)

    fig.update_layout(
        height=height,
        margin=margins,
        title=dict(
            x=0.01,
            xanchor="left",
            y=0.96,
            yanchor="top",
            font=dict(size=16, family="sans-serif"),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        legend=legend_cfg,
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="rgba(128,128,128,0.15)", zeroline=False)
    return fig


@st.cache_data(show_spinner="Consultando datos.gov.co...", ttl=3600)
def load_api(dataset_id: str, where: str, mapping: tuple, max_rows: int, drop_dups: bool):
    raw = fetch_dataset(dataset_id, where=where or None, max_rows=max_rows)
    if raw.empty:
        raise ValueError("La API no devolvió filas. Revisa el ID del dataset o el filtro.")
    return clean(standardize(raw, dict(mapping)), drop_duplicates=drop_dups)


# ---------- Configuración de la fuente (barra lateral) ----------
st.sidebar.header("Fuente de datos")
source = st.sidebar.radio("Origen", ["API datos.gov.co", "Subir CSV"])

try:
    if source == "API datos.gov.co":
        dataset_id = st.sidebar.text_input("ID del dataset", value=DEFAULT_DATASET_ID)
        where = st.sidebar.text_input("Filtro SoQL ($where)", value=DEFAULT_WHERE)
        max_rows = st.sidebar.number_input("Máximo de filas", 100, 100_000, 20_000, step=1000)
        drop_dups = st.sidebar.checkbox(
            "Eliminar filas duplicadas",
            value=False,
            help="En datos oficiales agregados, filas idénticas pueden ser hechos distintos.",
        )
        with st.sidebar.expander("Mapeo de columnas"):
            mapping = {
                k: st.text_input(label, value=DEFAULT_COLUMN_MAP.get(k, ""))
                for k, label in MAP_FIELDS.items()
            }
        mapping = tuple((k, v) for k, v in mapping.items() if v)
        df, report = load_api(dataset_id, where, mapping, int(max_rows), drop_dups)
        fuente = (
            "Policía Nacional (DIJIN) vía datos.gov.co"
            if dataset_id == DEFAULT_DATASET_ID
            else f"datos.gov.co · dataset {dataset_id}"
        )
    else:
        up = st.sidebar.file_uploader(
            "CSV con columnas fecha, categoria, medio[, cantidad]", type="csv"
        )
        if up is None:
            st.info("Abre el panel lateral y sube un archivo CSV para comenzar.")
            st.stop()
        drop_dups = st.sidebar.checkbox("Eliminar filas duplicadas", value=False)
        df, report = clean(standardize(pd.read_csv(up)), drop_duplicates=drop_dups)
        fuente = "CSV cargado por el usuario"
except Exception as exc:
    st.error(f"No se pudieron cargar los datos: {exc}")
    st.stop()

if df.empty:
    st.warning("Después de la limpieza no quedaron filas válidas.")
    st.stop()

# ---------- Encabezado Profesional ----------
st.markdown(
    """
    <div class="dashboard-header">
        <div class="dashboard-title">Funza en Datos</div>
        <div class="dashboard-subtitle">
            Observatorio de Seguridad Ciudadana · Hurto de motocicletas y automotores
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- Panel de Filtros ----------
fmin, fmax = df["fecha"].min().date(), df["fecha"].max().date()
opts_cat, opts_medio = sorted(df["categoria"].unique()), sorted(df["medio"].unique())

with st.container(border=True):
    f1, f2, f3 = st.columns([2, 2, 3])
    rango = f1.date_input("Periodo de análisis", (fmin, fmax), min_value=fmin, max_value=fmax)
    cats = f2.multiselect(CATEGORIA_LABEL, opts_cat, default=opts_cat)
    medios = f3.multiselect(MEDIO_LABEL, opts_medio, default=opts_medio)

mask = df["medio"].isin(medios) & df["categoria"].isin(cats)
if isinstance(rango, tuple) and len(rango) == 2:
    mask &= df["fecha"].between(pd.Timestamp(rango[0]), pd.Timestamp(rango[1]))
view = df[mask]

if view.empty:
    st.warning("Los filtros seleccionados no arrojan registros. Ajusta los criterios arriba.")
    st.stop()

# ---------- Contenido Principal ----------
tab_resumen, tab_detalle = st.tabs(["Resumen Ejecutivo", "Detalle y Calidad de Datos"])

with tab_resumen:
    k = kpis.compute_kpis(view)
    var = k["variacion_mensual_pct"]

    # Fila de Tarjetas KPI
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total de casos", fmt_int(k["total_casos"]))
    c2.metric("Promedio mensual", fmt_int(round(k["promedio_mensual"])))
    c3.metric(
        f"Último mes ({k['ultimo_mes']:%b %Y})",
        fmt_int(k["ultimo_mes_casos"]),
        delta=None if var is None else f"{fmt_pct(var)} vs. mes anterior",
        delta_color="inverse",
    )
    c4.metric(f"{MEDIO_LABEL} más frecuente", k["medio_top"] or "—")

    st.write("")

    # Gráfico principal en tarjeta con borde
    with st.container(border=True):
        fig_trend = polish_chart(charts.trend_chart(kpis.monthly_trend(view)), height=370)
        st.plotly_chart(fig_trend, use_container_width=True)

    # Gráficos secundarios en dos columnas con tarjetas
    left, right = st.columns([3, 2])
    with left:
        with st.container(border=True):
            fig_medio = polish_chart(charts.medio_chart(kpis.by_medio(view)), height=360)
            st.plotly_chart(fig_medio, use_container_width=True)
    with right:
        with st.container(border=True):
            fig_cat = polish_chart(
                charts.categoria_chart(kpis.by_categoria(view)),
                height=360,
                legend_bottom=True,
            )
            st.plotly_chart(fig_cat, use_container_width=True)

with tab_detalle:
    with st.container(border=True):
        fig_heat = polish_chart(
            charts.heatmap_chart(kpis.medio_categoria_matrix(view)), height=420
        )
        st.plotly_chart(fig_heat, use_container_width=True)

    with st.expander("Reporte técnico de limpieza y calidad de datos"):
        st.json(report)

    st.markdown("#### Registros filtrados")
    cols_to_drop = [c for c in ["anio", "mes", "periodo"] if c in view.columns]
    st.dataframe(view.drop(columns=cols_to_drop), use_container_width=True, hide_index=True)

    st.download_button(
        "Descargar base filtrada (CSV)",
        view.to_csv(index=False).encode("utf-8"),
        "funza_datos_filtrados.csv",
        "text/csv",
    )

# ---------- Pie de página ----------
st.divider()
st.caption(
    f"**Fuente:** {fuente} · **Corte de datos:** {fmax:%d/%m/%Y} · "
    f"**Registros activos:** {fmt_int(len(view))}"
)