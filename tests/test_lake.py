from strom_ingest.config import SmardSeries
from strom_ingest.lake import lake_object_path, upload_raw

WIND = SmardSeries(name="wind_onshore", filter_id=4067, region="DE", unit="MWh")
PRICE = SmardSeries(name="day_ahead_price", filter_id=4169, region="DE-LU", unit="EUR/MWh")


def test_lake_object_path_uses_berlin_date_in_winter():
    assert lake_object_path(WIND, 1795388400000) == (
        "smard/series=wind_onshore/region=DE/resolution=hour/week_start=2026-11-23/data.json"
    )


def test_lake_object_path_uses_berlin_date_in_summer():
    assert lake_object_path(PRICE, 1783288800000) == (
        "smard/series=day_ahead_price/region=DE-LU/resolution=hour/week_start=2026-07-06/data.json"
    )


class FakeBlob:
    """Pretends to be a google.cloud.storage.Blob and records what it receives."""

    def __init__(self, name):
        self.name = name
        self.metadata = None
        self.uploaded = None
        self.content_type = None

    def upload_from_string(self, data, content_type):
        self.uploaded = data
        self.content_type = content_type


class FakeBucket:
    """Pretends to be a google.cloud.storage.Bucket and keeps the blobs it creates."""

    def __init__(self):
        self.blobs = {}

    def blob(self, name):
        self.blobs[name] = FakeBlob(name)
        return self.blobs[name]


def test_upload_raw_stores_bytes_metadata_and_content_type():
    bucket = FakeBucket()
    data = b'{"series":[[1795388400000,12325.34]]}'

    upload_raw(bucket, "smard/x/data.json", data, "https://example.org/x.json")

    blob = bucket.blobs["smard/x/data.json"]
    assert blob.uploaded == data
    assert blob.metadata == {"source_url": "https://example.org/x.json"}
    assert blob.content_type == "application/json"