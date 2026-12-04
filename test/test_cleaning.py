import pandas as pd
import pytest

from dashboard_hurtos.cleaning import clean, standardize


def test_clean_report_counts(raw_dirty):
    df, rep = clean(standardize(raw_dirty))
    assert rep["filas_iniciales"] == 5
    assert rep["fechas_invalidas"] == 1
    assert rep["cantidades_invalidas"] == 1
    assert rep["duplicados_detectados"] == 1
    assert rep["duplicados_eliminados"] == 1
    assert rep["filas_finales"] == len(df) == 2


def test_keep_duplicates_option(raw_dirty):
    df, rep = clean(standardize(raw_dirty), drop_duplicates=False)
    assert rep["duplicados_detectados"] == 1 and rep["duplicados_eliminados"] == 0
    assert len(df) == 3


def test_text_is_normalized(raw_dirty):
    df, _ = clean(standardize(raw_dirty))
    assert set(df["medio"]) == {"Arma de fuego"}


def test_both_date_formats_parsed(raw_dirty):
    df, _ = clean(standardize(raw_dirty))
    assert pd.Timestamp("2024-02-05") in set(df["fecha"])  # dd/mm/YYYY
    assert pd.Timestamp("2024-01-05") in set(df["fecha"])


def test_missing_medio_becomes_sin_dato():
    raw = pd.DataFrame({"fecha": ["2024-01-01"], "categoria": ["X"], "medio": [None]})
    df, rep = clean(standardize(raw))
    assert df["medio"].iloc[0] == "Sin dato" and rep["medios_sin_dato"] == 1


def test_standardize_maps_columns_and_defaults_cantidad():
    raw = pd.DataFrame({"f": ["2024-01-01"], "c": ["Z"], "m": ["A"]})
    out = standardize(raw, {"fecha": "f", "categoria": "c", "medio": "m"})
    assert out["cantidad"].iloc[0] == 1


def test_standardize_missing_required_raises():
    with pytest.raises(ValueError, match="Faltan columnas"):
        standardize(pd.DataFrame({"fecha": ["2024-01-01"]}))

