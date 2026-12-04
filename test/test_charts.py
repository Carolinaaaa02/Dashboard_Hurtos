import pandas as pd

from dashboard_hurtos import charts, kpis
from dashboard_hurtos.cleaning import clean, standardize


def _df():
    raw = pd.DataFrame({
        "fecha": ["2024-01-10", "2024-02-10", "2024-03-11"],
        "categoria": ["Motocicletas", "Automotores", "Motocicletas"],
        "medio": ["Arma de fuego", "Sin empleo de armas", "Arma de fuego"],
        "cantidad": [3, 2, 5],
    })
    return clean(standardize(raw))[0]


def test_trend_chart_has_bars_and_moving_average():
    fig = charts.trend_chart(kpis.monthly_trend(_df()))
    assert [t.type for t in fig.data] == ["bar", "scatter"]
    assert list(fig.data[1].y) == [3.0, 2.5, 3.3]  # promedio móvil de 3 meses


def test_other_charts_build():
    df = _df()
    assert charts.medio_chart(kpis.by_medio(df)).data
    assert charts.categoria_chart(kpis.by_categoria(df)).data
    assert charts.heatmap_chart(kpis.medio_categoria_matrix(df)).data