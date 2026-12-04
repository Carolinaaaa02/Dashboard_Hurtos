from __future__ import annotations

import pandas as pd

from .config import OPTIONAL_COLUMNS, REQUIRED_COLUMNS, SIN_DATO

def standardize(df: pd.DataFrame, column_map: dict[str, str] | None = None) -> pd.DataFrame:
    out = df.copy()
    if column_map:
        out = out.rename(columns={src: internal for internal, src in column_map.items()})
    missing = [c for c in REQUIRED_COLUMNS if c not in out.columns]
    if missing:
        raise ValueError(f"Faltan columnas requeridas: {missing}. Disponibles: {list(out.columns)}")
    if "cantidad" not in out.columns:
        out["cantidad"] = 1
    return out[REQUIRED_COLUMNS + OPTIONAL_COLUMNS]

def _clean_text(s: pd.Series) -> pd.Series:
    s = s.astype("string").str.strip().str.replace(r"\s+", " ", regex=True).str.capitalize()
    s = s.replace({"": pd.NA, "Nan": pd.NA, "None": pd.NA, "Null": pd.NA})
    return s.fillna(SIN_DATO)


def _parse_dates(s: pd.Series) -> pd.Series:
    s = s.astype("string").str.strip()
    iso = pd.to_datetime(s, format="ISO8601", errors="coerce")  # 2024-03-05 o 2024-03-05T00:00:00.000
    latam = pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")
    return iso.fillna(latam)


def clean(df: pd.DataFrame, drop_duplicates: bool = True) -> tuple[pd.DataFrame, dict]:
    """Devuelve (dataframe limpio, reporte de calidad).

    drop_duplicates: con datos oficiales agregados, dos filas idénticas pueden ser hechos
    distintos y legítimos; por eso en datos reales conviene dejarlo en False.
    """
    out = df.copy()
    report = {"filas_iniciales": len(out)}

    out["categoria"] = _clean_text(out["categoria"])
    out["medio"] = _clean_text(out["medio"])
    report["medios_sin_dato"] = int((out["medio"] == SIN_DATO).sum())

    out["fecha"] = _parse_dates(out["fecha"])
    report["fechas_invalidas"] = int(out["fecha"].isna().sum())
    out = out.dropna(subset=["fecha"])

    out["cantidad"] = pd.to_numeric(out["cantidad"], errors="coerce")
    invalid_qty = out["cantidad"].isna() | (out["cantidad"] < 0)
    report["cantidades_invalidas"] = int(invalid_qty.sum())
    out = out[~invalid_qty]

    report["duplicados_detectados"] = int(out.duplicated().sum())
    if drop_duplicates:
        out = out.drop_duplicates()
    report["duplicados_eliminados"] = report["duplicados_detectados"] if drop_duplicates else 0

    out["cantidad"] = out["cantidad"].astype(int)
    out["anio"] = out["fecha"].dt.year
    out["mes"] = out["fecha"].dt.month
    out["periodo"] = out["fecha"].dt.to_period("M").dt.to_timestamp()
    out = out.sort_values("fecha").reset_index(drop=True)

    report["filas_finales"] = len(out)
    report["pct_conservado"] = round(100 * len(out) / max(report["filas_iniciales"], 1), 1)
    return out, report
