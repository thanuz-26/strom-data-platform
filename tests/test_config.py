import re

from strom_ingest.config import SMARD_SERIES


def test_series_names_are_unique():
    names = [s.name for s in SMARD_SERIES]
    assert len(names) == len(set(names))


def test_filter_region_pairs_are_unique():
    pairs = [(s.filter_id, s.region) for s in SMARD_SERIES]
    assert len(pairs) == len(set(pairs))


def test_series_names_are_snake_case():
    for s in SMARD_SERIES:
        assert re.fullmatch(r"[a-z][a-z0-9_]*", s.name), f"bad name: {s.name}"