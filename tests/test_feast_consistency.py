"""Pytest suite validating point-in-time correctness and late-arriving data isolation in Feast."""

from __future__ import annotations

import pandas as pd
from feast import FeatureStore

FEATURE_REFS = [
    "silice_sensors:silica_feed",
    "silice_sensors:ore_pulp_pH",
]


def test_no_future_leakage() -> None:
    """Queries at cutoff 2026-06-15T10:00:00Z must never return measurements taken after 10:00Z."""
    store = FeatureStore(repo_path="feature_repo")
    src = pd.read_parquet("data/features/silice_features.parquet")
    cutoff = pd.Timestamp("2026-06-15T10:00:00+00:00")

    entity_df = pd.DataFrame({"line_id": [1], "event_timestamp": [cutoff]})
    result = store.get_historical_features(entity_df=entity_df, features=FEATURE_REFS).to_df()
    assert len(result) == 1

    later_rows = src[src["measured_at"] > cutoff]
    matched = later_rows[
        (later_rows["silica_feed"] == result.loc[0, "silica_feed"])
        & (later_rows["ore_pulp_pH"] == result.loc[0, "ore_pulp_pH"])
    ]
    assert matched.empty, "Future measurement after cutoff leaked into training features!"


def test_late_arriving_leakage() -> None:
    """Samples unavailable at 10:00 (e.g. available_at > 10:00) must NOT appear in a 10:00 inference query."""
    store = FeatureStore(repo_path="feature_repo")
    src = pd.read_parquet("data/features/silice_features.parquet")
    query_ts = pd.Timestamp("2026-06-15T10:00:00+00:00")

    entity_df = pd.DataFrame({"line_id": [1], "event_timestamp": [query_ts]})
    result = store.get_historical_features(entity_df=entity_df, features=FEATURE_REFS).to_df()
    assert len(result) == 1

    matched = src[
        (src["silica_feed"] == result.loc[0, "silica_feed"])
        & (src["ore_pulp_pH"] == result.loc[0, "ore_pulp_pH"])
    ]
    assert not matched.empty
    sample_measured = pd.Timestamp(matched.iloc[0]["measured_at"])
    actual_available_at = pd.Timestamp(matched.iloc[0]["available_at"])
    assert actual_available_at <= query_ts, (
        f"{sample_measured.strftime('%H:%M')} sample "
        f"(available_at={actual_available_at.strftime('%H:%M')}) leaked into {query_ts.strftime('%H:%M')} query!"
    )
