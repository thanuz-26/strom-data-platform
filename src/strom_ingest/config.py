"""Static configuration: the SMARD series this platform ingests."""

from dataclasses import dataclass

SMARD_BASE_URL = "https://www.smard.de/app/chart_data"
RESOLUTION = "hour"


@dataclass(frozen=True)
class SmardSeries:
    """One SMARD time series we ingest."""

    name: str  # readable name, used in lake paths and table names
    filter_id: int  # SMARD's numeric code for the series
    region: str  # SMARD region code
    unit: str  # unit of the values


SMARD_SERIES: tuple[SmardSeries, ...] = (
    SmardSeries(name="wind_onshore", filter_id=4067, region="DE", unit="MWh"),
    SmardSeries(name="wind_offshore", filter_id=1225, region="DE", unit="MWh"),
    SmardSeries(name="solar", filter_id=4068, region="DE", unit="MWh"),
    SmardSeries(name="consumption", filter_id=410, region="DE", unit="MWh"),
    SmardSeries(name="day_ahead_price", filter_id=4169, region="DE-LU", unit="EUR/MWh"),
)