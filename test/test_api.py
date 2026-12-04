import pytest

from dashboard_hurtos.api import fetch_dataset


class FakeResponse:
    def __init__(self, data):
        self._data = data

    def raise_for_status(self):
        pass

    def json(self):
        return self._data

class FakeSession:
    def __init__(self, pages):
        self.pages, self.calls = list(pages), []

    def get(self, url, params=None, headers=None, timeout=None):
        self.calls.append({"url": url, "params": params, "headers": headers})
        return FakeResponse(self.pages.pop(0) if self.pages else [])

def test_pagination_collects_all_rows():
    s = FakeSession([[{"a": 1}, {"a": 2}], [{"a": 3}]])
    df = fetch_dataset("abcd-1234", page_size=2, session=s)
    assert len(df) == 3 and len(s.calls) == 2
    assert s.calls[1]["params"]["$offset"] == 2

def test_max_rows_and_params():
    s = FakeSession([[{"a": i} for i in range(5)]])
    df = fetch_dataset("abcd-1234", where="x=1", page_size=5, max_rows=3, app_token="T", session=s)
    assert len(df) == 3
    assert s.calls[0]["params"]["$where"] == "x=1"
    assert s.calls[0]["headers"] == {"X-App-Token": "T"}
    assert s.calls[0]["url"].endswith("/resource/abcd-1234.json")

def test_requires_dataset_id():
    with pytest.raises(ValueError):
        fetch_dataset("")

