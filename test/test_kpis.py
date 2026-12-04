import pandas as pd

from dashboard_hurtos.cleaning import clean, standardize
from dashboard_hurtos.kpis import by_medio, compute_kpis, monthly_trend


def _df():
    raw = pd.DataFrame({
        "fecha": ["2024-01-10", "2024-01-20", "2024-02-10", "2024-02-11"],
        "categoria": ["Motocicletas", "Automotores", "Motocicletas", "Motocicletas"],
        "medio": ["Arma de fuego", "Arma de fuego", "Sin empleo de armas", None],
        "cantidad": [10, 10, 30, 10],
    })
    return clean(standardize(raw))[0]


def test_compute_kpis_values():
    k = compute_kpis(_df())
    assert k["total_casos"] == 60
    assert k["promedio_mensual"] == 30.0
    assert k["variacion_mensual_pct"] == 100.0       # ene=20 -> feb=40
    assert k["medio_top"] == "Sin empleo de armas"   # 'Sin dato' no cuenta como medio top
    assert k["categoria_top"] == "Motocicletas"
    assert k["ultimo_mes_casos"] == 40
    assert str(k["ultimo_mes"].date()) == "2024-02-01"


def test_monthly_and_medio_aggregations():
    df = _df()
    assert monthly_trend(df)["cantidad"].tolist() == [20, 40]
    assert by_medio(df).iloc[0]["medio"] == "Sin empleo de armas"


def test_empty_dataframe_is_safe():
    k = compute_kpis(_df().iloc[0:0])
    assert k["total_casos"] == 0 and k["medio_top"] is None

