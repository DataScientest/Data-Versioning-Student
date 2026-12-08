"""Exam test verifying that late-arriving measurements do not leak before available_at."""

from __future__ import annotations

import pandas as pd
from feast import FeatureStore

FEATURE_REFS = [
    "silice_sensors:silica_feed",
    "silice_sensors:ore_pulp_pH",
]


def test_available_at_boundary() -> None:
    """Verify that Feast only joins features with available_at <= event_timestamp."""
    store = FeatureStore(repo_path="feature_repo")
    src = pd.read_parquet("data/features/silice_features.parquet")
    query_ts = pd.Timestamp("2026-06-15T10:00:00+00:00")

    entity_df = pd.DataFrame({"line_id": [1], "event_timestamp": [query_ts]})
    joined = store.get_historical_features(entity_df=entity_df, features=FEATURE_REFS).to_df()
    assert len(joined) == 1

    matched = src[
        (src["silica_feed"] == joined.loc[0, "silica_feed"])
        & (src["ore_pulp_pH"] == joined.loc[0, "ore_pulp_pH"])
    ]
    assert not matched.empty
    sample_measured = pd.Timestamp(matched.iloc[0]["measured_at"])
    sample_available = pd.Timestamp(matched.iloc[0]["available_at"])
    assert sample_available <= query_ts, (
        f"leakage detected for {sample_measured.strftime('%H:%M')} sample "
        f"available at {sample_available.strftime('%H:%M')} in {query_ts.strftime('%H:%M')} query!"
    )
