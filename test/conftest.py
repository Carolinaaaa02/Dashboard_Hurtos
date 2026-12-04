import pandas as pd
import pytest


@pytest.fixture
def raw_dirty():
    return pd.DataFrame({
        "fecha": ["2024-01-05", "05/02/2024", "2024-01-05", "no-es-fecha", "2024-03-10T00:00:00.000"],
        "categoria": ["Motocicletas", "Motocicletas", "Motocicletas", "Automotores", "Automotores"],
        "medio": ["  arma de fuego ", "ARMA DE FUEGO", "  arma de fuego ", "Llave maestra", None],
        "cantidad": [10, 5, 10, 3, -2],
    })

