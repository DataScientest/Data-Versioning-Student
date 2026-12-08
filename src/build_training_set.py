"""Build a point-in-time historical training set via Feast up to a cutoff timestamp."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
from feast import FeatureStore

FEATURES = [
    "silice_sensors:iron_feed",
    "silice_sensors:silica_feed",
    "silice_sensors:starch_flow",
    "silice_sensors:amina_flow",
    "silice_sensors:ore_pulp_flow",
    "silice_sensors:ore_pulp_pH",
    "silice_sensors:ore_pulp_density",
    "silice_sensors:air_flow",
    "silice_sensors:froth_level",
    "silice_sensors:silica_feed_roll_mean",
    "silice_sensors:ore_pulp_pH_roll_mean",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract historical features up to --cutoff.")
    parser.add_argument("--cutoff", default="2026-06-15T10:00:00+00:00")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("data/features/silice_features_generated.parquet"),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cutoff = pd.Timestamp(args.cutoff)
    if cutoff.tzinfo is None:
        cutoff = cutoff.tz_localize("UTC")

    src = pd.read_parquet("data/features/silice_features.parquet")
    entity_df = (
        src.loc[src["measured_at"] <= cutoff, ["line_id", "measured_at", "silica_concentrate"]]
        .rename(columns={"measured_at": "event_timestamp"})
        .reset_index(drop=True)
    )

    store = FeatureStore(repo_path="feature_repo")
    training_df = store.get_historical_features(
        entity_df=entity_df,
        features=FEATURES,
    ).to_df()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    training_df.to_parquet(args.out, index=False)
    print(f"Training set built: {len(training_df)} rows up to {cutoff.isoformat()}")


if __name__ == "__main__":
    main()
