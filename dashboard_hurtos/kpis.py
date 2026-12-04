"""Indicadores clave y agregaciones."""
from __future__ import annotations

import pandas as pd

from .config import SIN_DATO


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby("periodo", as_index=False)
              .agg(cantidad=("cantidad", "sum"))
              .sort_values("periodo"))


def by_medio(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby("medio", as_index=False)
              .agg(cantidad=("cantidad", "sum"))
              .sort_values("cantidad", ascending=False))


def by_categoria(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby("categoria", as_index=False)
              .agg(cantidad=("cantidad", "sum"))
              .sort_values("cantidad", ascending=False))


def medio_categoria_matrix(df: pd.DataFrame) -> pd.DataFrame:
    return df.pivot_table(index="medio", columns="categoria", values="cantidad",
                          aggfunc="sum", fill_value=0)


def compute_kpis(df: pd.DataFrame) -> dict:
    """KPIs principales. Con un dataframe vacío devuelve ceros/None sin fallar."""
    if df.empty:
        return {"total_casos": 0, "promedio_mensual": None, "medio_top": None,
                "categoria_top": None, "variacion_mensual_pct": None,
                "ultimo_mes": None, "ultimo_mes_casos": None}

    monthly = monthly_trend(df)
    variacion = None
    if len(monthly) >= 2:
        last, prev = monthly["cantidad"].iloc[-1], monthly["cantidad"].iloc[-2]
        if prev:
            variacion = round(float((last - prev) / prev * 100), 1)

    medios = by_medio(df[df["medio"] != SIN_DATO])
    cats = by_categoria(df)
    return {
        "total_casos": int(df["cantidad"].sum()),
        "promedio_mensual": round(float(monthly["cantidad"].mean()), 1),
        "medio_top": medios["medio"].iloc[0] if not medios.empty else None,
        "categoria_top": cats["categoria"].iloc[0] if not cats.empty else None,
        "variacion_mensual_pct": variacion,
        "ultimo_mes": monthly["periodo"].iloc[-1],
        "ultimo_mes_casos": int(monthly["cantidad"].iloc[-1]),
    }

