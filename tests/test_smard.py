import pytest
import requests

from strom_ingest.config import SmardSeries
from strom_ingest.smard import TIMEOUT_SECONDS, chunk_url, fetch_chunk, fetch_week_starts, index_url

WIND = SmardSeries(name="wind_onshore", filter_id=4067, region="DE", unit="MWh")


class FakeResponse:
    """Pretends to be a requests.Response."""

    def __init__(self, payload=None, content=b"", status_code=200):
        self._payload = payload
        self.content = content
        self.status_code = status_code

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")


class FakeSession:
    """Pretends to be a requests.Session and records every call."""

    def __init__(self, response):
        self.response = response
        self.calls = []

    def get(self, url, timeout):
        self.calls.append((url, timeout))
        return self.response


def test_index_url():
    assert index_url(WIND) == "https://www.smard.de/app/chart_data/4067/DE/index_hour.json"


def test_chunk_url():
    assert chunk_url(WIND, 1795388400000) == (
        "https://www.smard.de/app/chart_data/4067/DE/4067_DE_hour_1795388400000.json"
    )


def test_fetch_week_starts_returns_sorted_timestamps():
    session = FakeSession(FakeResponse(payload={"timestamps": [300, 100, 200]}))

    result = fetch_week_starts(session, WIND)

    assert result == [100, 200, 300]
    assert session.calls == [(index_url(WIND), TIMEOUT_SECONDS)]


def test_fetch_chunk_returns_raw_bytes_unchanged():
    raw = b'{"meta_data":{"version":1},"series":[[1795388400000,12325.34]]}'
    session = FakeSession(FakeResponse(content=raw))

    assert fetch_chunk(session, WIND, 1795388400000) == raw


def test_fetch_chunk_raises_on_http_error():
    session = FakeSession(FakeResponse(status_code=404))

    with pytest.raises(requests.HTTPError):
        fetch_chunk(session, WIND, 1795388400000)