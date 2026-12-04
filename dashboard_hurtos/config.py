from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"

SOCRATA_DOMAIN = "www.datos.gov.co"
DEFAULT_DATASET_ID = "9vha-vh9n"
DEFAULT_WHERE = "upper(municipio) like '%FUNZA%'"

DEFAULT_COLUMN_MAP = {
    "fecha": "fecha_hecho",
    "categoria": "tipo_de_hurto",
    "medio": "armas_medios",
    "cantidad": "cantidad",
}

REQUIRED_COLUMNS = ["fecha", "categoria", "medio"]
OPTIONAL_COLUMNS = ["cantidad"]
SIN_DATO = "Sin dato"

MEDIO_LABEL = "Arma / medio"
CATEGORIA_LABEL = "Tipo de hurto"