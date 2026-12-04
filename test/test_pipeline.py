import pandas as pd

from dashboard_hurtos import pipeline
from dashboard_hurtos.config import DEFAULT_DATASET_ID, DEFAULT_WHERE


def test_synthetic_pipeline_cleans_everything():
    df, rep = pipeline.run("synthetic", n=500, save=False)
    assert rep["filas_iniciales"] == 500 and rep["filas_finales"] < 500
    assert not df.duplicated().any()
    assert (df["cantidad"] >= 0).all()
    assert df["fecha"].notna().all()


def _fake_api(monkeypatch):
    calls = {}
    raw = pd.DataFrame({
        "fecha_hecho": ["2024-01-05T00:00:00.000"] * 2 + ["2024-01-06T00:00:00.000"],
        "tipo_de_hurto": ["MOTOCICLETAS"] * 3,
        "armas_medios": ["ARMA DE FUEGO"] * 3,
        "cantidad": ["1", "1", "2"],
        "municipio": ["FUNZA"] * 3,
    })

    def fake_fetch(dataset_id, where=None, **kw):
        calls.update(dataset_id=dataset_id, where=where)
        return raw

    monkeypatch.setattr(pipeline, "fetch_dataset", fake_fetch)
    return calls


def test_api_pipeline_uses_defaults_and_keeps_duplicates(monkeypatch):
    calls = _fake_api(monkeypatch)
    df, rep = pipeline.run("api", save=False)
    assert calls == {"dataset_id": DEFAULT_DATASET_ID, "where": DEFAULT_WHERE}
    assert len(df) == 3 and rep["duplicados_detectados"] == 1 and rep["duplicados_eliminados"] == 0
    assert df["cantidad"].sum() == 4
    assert set(df["medio"]) == {"Arma de fuego"}


def test_api_pipeline_can_drop_duplicates(monkeypatch):
    _fake_api(monkeypatch)
    df, _ = pipeline.run("api", drop_duplicates=True, save=False)
    assert len(df) == 2