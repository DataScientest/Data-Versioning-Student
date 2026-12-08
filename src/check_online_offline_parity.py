"""Verify exact parity between Feast offline historical features and SQLite online features."""

from __future__ import annotations

import argparse

import pandas as pd
from feast import FeatureStore

FEATURE_NAMES = [
    "iron_feed",
    "silica_feed",
    "starch_flow",
    "amina_flow",
    "ore_pulp_flow",
    "ore_pulp_pH",
    "ore_pulp_density",
    "air_flow",
    "froth_level",
    "silica_feed_roll_mean",
    "ore_pulp_pH_roll_mean",
]
FEATURE_REFS = [f"silice_sensors:{name}" for name in FEATURE_NAMES]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check offline vs online Feast feature parity.")
    parser.add_argument("--at", default="2026-06-15T10:00:00+00:00")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    at_ts = pd.Timestamp(args.at)
    if at_ts.tzinfo is None:
        at_ts = at_ts.tz_localize("UTC")

    store = FeatureStore(repo_path="feature_repo")
    entity_df = pd.DataFrame({"line_id": [1], "event_timestamp": [at_ts]})
    offline = store.get_historical_features(entity_df=entity_df, features=FEATURE_REFS).to_df().iloc[0]
    online = store.get_online_features(features=FEATURE_REFS, entity_rows=[{"line_id": 1}]).to_dict()

    diffs = [abs(float(offline[name]) - float(online[name][0])) for name in FEATURE_NAMES]
    max_diff = max(diffs)
    if max_diff > 1e-9:
        raise AssertionError(f"Offline/online parity mismatch at {at_ts.isoformat()}: max diff = {max_diff}")

    print(f"Parity check PASSED: offline == online at {at_ts.isoformat()} (max diff = {max_diff})")


if __name__ == "__main__":
    main()
