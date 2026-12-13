"""Paths of raw files in the data lake bucket."""

from datetime import datetime
from zoneinfo import ZoneInfo

from google.cloud import storage

from strom_ingest.config import RESOLUTION, SmardSeries

BERLIN = ZoneInfo("Europe/Berlin")


def lake_object_path(series: SmardSeries, week_start_ms: int) -> str:
    """Return the bucket path for one weekly SMARD chunk."""
    week_start = datetime.fromtimestamp(week_start_ms / 1000, tz=BERLIN).date().isoformat()
    return (
        f"smard/series={series.name}/region={series.region}/"
        f"resolution={RESOLUTION}/week_start={week_start}/data.json"
    )


def upload_raw(bucket: storage.Bucket, object_path: str, data: bytes, source_url: str) -> None:
    """Upload raw API bytes to the lake, overwriting any previous version of the object."""
    blob = bucket.blob(object_path)
    blob.metadata = {"source_url": source_url}
    blob.upload_from_string(data, content_type="application/json")