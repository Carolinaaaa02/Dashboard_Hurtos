from __future__ import annotations

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .config import SOCRATA_DOMAIN

def build_session() -> requests.Session:
    retry = Retry(total=3, backoff_factor=1, status_forcelist=(429, 500, 502, 503, 504))
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session

def fetch_dataset(
    dataset_id: str,
    where: str | None = None,
    page_size: int = 1000,
    max_rows: int = 50_000,
    app_token: str | None = None,
    session: requests.Session | None = None,
    timeout: int = 30,
) -> pd.DataFrame:
    if not dataset_id:
        raise ValueError("Debes indicar el ID del dataset.")
    session = session or build_session()
    url = f"https://{SOCRATA_DOMAIN}/resource/{dataset_id}.json"
    headers = {"X-App-Token": app_token} if app_token else {}

    rows: list[dict] = []
    offset = 0
    while len(rows) < max_rows:
        params = {"$limit": page_size, "$offset": offset, "$order": ":id"}
        if where:
            params["$where"] = where
        response = session.get(url, params=params, headers=headers, timeout=timeout)
        response.raise_for_status()
        batch = response.json()
        if not batch:
            break
        rows.extend(batch)
        offset += page_size
        if len(batch) < page_size:
            break
    return pd.DataFrame(rows[:max_rows])

