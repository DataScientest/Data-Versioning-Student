"""Stage 4 (train): train the RandomForestRegressor using params.yaml."""

from __future__ import annotations

import pickle
from pathlib import Path

import pandas as pd
import yaml
from sklearn.ensemble import RandomForestRegressor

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
    "silica_feed_roll_mean",
    "ore_pulp_pH_roll_mean",
]
TARGET_COLUMN = "silica_concentrate"


def main() -> None:
    params = yaml.safe_load(Path("params.yaml").read_text())["train"]
    train_df = pd.read_parquet("data/splits/train.parquet")

    model = RandomForestRegressor(
        n_estimators=int(params["n_estimators"]),
        max_depth=int(params["max_depth"]),
        random_state=int(params["random_state"]),
        n_jobs=-1,
    )
    model.fit(train_df[FEATURE_COLUMNS], train_df[TARGET_COLUMN])

    model_path = Path("models/model.pkl")
    model_path.parent.mkdir(parents=True, exist_ok=True)
    with model_path.open("wb") as fh:
        pickle.dump(model, fh)

    print(
        f"Trained RandomForestRegressor(n_estimators={params['n_estimators']}, "
        f"max_depth={params['max_depth']}) -> {model_path}"
    )


if __name__ == "__main__":
    main()
