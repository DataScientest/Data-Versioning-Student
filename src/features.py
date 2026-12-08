"""Stage 2 (features): compute rolling mean flotation features."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml


def main() -> None:
    params = yaml.safe_load(Path("params.yaml").read_text())
    window = int(params["features"]["rolling_window"])

    in_path = Path("data/prepared/silice_clean.parquet")
    out_path = Path("data/features/silice_features.parquet")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_parquet(in_path).sort_values(["line_id", "measured_at"]).reset_index(drop=True)
    df["silica_feed_roll_mean"] = (
        df.groupby("line_id")["silica_feed"]
        .transform(lambda s: s.rolling(window=window, min_periods=1).mean())
        .round(4)
    )
    df["ore_pulp_pH_roll_mean"] = (
        df.groupby("line_id")["ore_pulp_pH"]
        .transform(lambda s: s.rolling(window=window, min_periods=1).mean())
        .round(4)
    )
    df.to_parquet(out_path, index=False)
    print(f"Engineered features (window={window}) -> {out_path}")


if __name__ == "__main__":
    main()
