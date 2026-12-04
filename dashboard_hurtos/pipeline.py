from __future__ import annotations

import argparse
import json

import pandas as pd

from .api import fetch_dataset
from .cleaning import clean, standardize
from .config import DEFAULT_COLUMN_MAP, DEFAULT_DATASET_ID, DEFAULT_WHERE, PROCESSED_DIR, RAW_DIR


def run(source: str = "synthetic", dataset_id: str | None = None, where: str | None = None,
        column_map: dict[str, str] | None = None, n: int = 500, seed: int = 42,
        drop_duplicates: bool | None = None, save: bool = True) -> tuple[pd.DataFrame, dict]:
    """drop_duplicates=None -> True para sintéticos, False para datos reales de la API."""
    if source == "synthetic":
        raw = generate(n=n, seed=seed)
        mapping = None
        drop = True if drop_duplicates is None else drop_duplicates
    elif source == "api":
        raw = fetch_dataset(dataset_id or DEFAULT_DATASET_ID, where=where or DEFAULT_WHERE)
        mapping = {**DEFAULT_COLUMN_MAP, **(column_map or {})}
        drop = False if drop_duplicates is None else drop_duplicates
    else:
        raise ValueError("source debe ser 'synthetic' o 'api'")

    if raw.empty:
        raise ValueError("La fuente no devolvió filas. Revisa el ID o el filtro.")

    df, report = clean(standardize(raw, mapping), drop_duplicates=drop)
    if save:
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        raw.to_csv(RAW_DIR / f"{source}_raw.csv", index=False)
        df.to_csv(PROCESSED_DIR / f"{source}_clean.csv", index=False)
    return df, report


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--source", choices=["synthetic", "api"], default="synthetic")
    p.add_argument("--dataset-id")
    p.add_argument("--where")
    p.add_argument("--map", action="append", default=[], metavar="interno=origen")
    p.add_argument("--n", type=int, default=500)
    p.add_argument("--drop-duplicates", action="store_true", help="eliminar filas duplicadas")
    args = p.parse_args()
    column_map = dict(m.split("=", 1) for m in args.map) or None
    _, report = run(args.source, args.dataset_id, args.where, column_map, n=args.n,
                    drop_duplicates=True if args.drop_duplicates else None)
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

