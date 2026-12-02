"""Client for the SMARD chart_data API (Bundesnetzagentur)."""

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from strom_ingest.config import RESOLUTION, SMARD_BASE_URL, SmardSeries

TIMEOUT_SECONDS = 30
USER_AGENT = "strom-data-platform (https://github.com/thanuz-26/strom-data-platform)"


def build_session() -> requests.Session:
    """Create an HTTP session that retries temporary failures with exponential backoff."""
    retry = Retry(
        total=5,
        backoff_factor=1,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
    )
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=retry))
    session.headers["User-Agent"] = USER_AGENT
    return session


def index_url(series: SmardSeries) -> str:
    """URL of the index listing all weekly chunk start timestamps."""
    return f"{SMARD_BASE_URL}/{series.filter_id}/{series.region}/index_{RESOLUTION}.json"


def chunk_url(series: SmardSeries, week_start_ms: int) -> str:
    """URL of one weekly chunk of data."""
    base = f"{SMARD_BASE_URL}/{series.filter_id}/{series.region}"
    return f"{base}/{series.filter_id}_{series.region}_{RESOLUTION}_{week_start_ms}.json"


def fetch_week_starts(session: requests.Session, series: SmardSeries) -> list[int]:
    """Return all available week start timestamps (ms since epoch, UTC), oldest first."""
    response = session.get(index_url(series), timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    return sorted(response.json()["timestamps"])


def fetch_chunk(session: requests.Session, series: SmardSeries, week_start_ms: int) -> bytes:
    """Download one weekly chunk and return the raw response bytes, unchanged."""
    response = session.get(chunk_url(series, week_start_ms), timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    return response.content