"""Standalone training script demonstrating why Git commits alone do not guarantee reproducibility."""

from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, root_mean_squared_error

FEATURE_COLUMNS = [
    "iron_feed",
    "silica_feed",
    "starch_flow",
    "amina_flow",
    "ore_pulp_flow",
    "ore_pulp_pH",
    "ore_pulp_density",
    "air_flow",
    "froth_level",
]
TARGET_COLUMN = "silica_concentrate"
DATA_PATH = Path("data/raw/silice.csv")


def get_git_commit() -> str:
    """Return the current short Git commit hash or 'unknown'."""
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], text=True
        ).strip()
    except Exception:
        return "unknown"


def main() -> None:
    df = pd.read_csv(DATA_PATH).sort_values("measured_at").reset_index(drop=True)
    split_idx = int(len(df) * 0.8)
    train_df = df.iloc[:split_idx]
    test_df = df.iloc[split_idx:]

    model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    model.fit(train_df[FEATURE_COLUMNS], train_df[TARGET_COLUMN])
    preds = model.predict(test_df[FEATURE_COLUMNS])

    rmse = float(root_mean_squared_error(test_df[TARGET_COLUMN], preds))
    r2 = float(r2_score(test_df[TARGET_COLUMN], preds))
    commit = get_git_commit()
    print(f"RMSE={rmse:.4f} R2={r2:.4f} (commit={commit})")


if __name__ == "__main__":
    main()
