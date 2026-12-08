"""Stage 3 (split): perform a deterministic chronological train/test split."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml


def main() -> None:
    params = yaml.safe_load(Path("params.yaml").read_text())
    train_ratio = float(params["split"]["train_ratio"])

    df = pd.read_parquet("data/features/silice_features.parquet").sort_values("measured_at").reset_index(drop=True)
    split_idx = int(len(df) * train_ratio)

    out_dir = Path("data/splits")
    out_dir.mkdir(parents=True, exist_ok=True)
    df.iloc[:split_idx].to_parquet(out_dir / "train.parquet", index=False)
    df.iloc[split_idx:].to_parquet(out_dir / "test.parquet", index=False)
    print(f"Split dataset: train={split_idx}, test={len(df) - split_idx}")


if __name__ == "__main__":
    main()
