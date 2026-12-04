from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from dashboard_hurtos import api

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def _fake_fetch(dataset_id, where=None, **kwargs):
    return pd.DataFrame({
        "fecha_hecho": ["2024-01-05T00:00:00.000", "2024-02-06T00:00:00.000", "2024-02-20T00:00:00.000"],
        "tipo_de_hurto": ["MOTOCICLETAS", "AUTOMOTORES", "MOTOCICLETAS"],
        "armas_medios": ["ARMA DE FUEGO", "SIN EMPLEO DE ARMAS", "ARMA DE FUEGO"],
        "cantidad": ["1", "2", "1"],
    })


def test_app_with_api_source_does_not_hit_network(monkeypatch):
    monkeypatch.setattr(api, "fetch_dataset", _fake_fetch)
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    assert len(at.metric) == 4


