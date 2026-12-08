"""Simulate a silent arrival or calibration shift in data/raw/silice.csv."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Apply deterministic calibration drift to silice.csv.")
    parser.add_argument("--input", type=Path, default=Path("data/raw/silice.csv"))
    parser.add_argument("--out", type=Path, default=None, help="Output CSV path (defaults to overwriting --input).")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_path = args.out or args.input
    out_path.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(args.input)
    rng = np.random.default_rng(123)
    tail_mask = df.index >= int(len(df) * 0.8)
    df.loc[tail_mask, "silica_feed"] = np.round(df.loc[tail_mask, "silica_feed"] + 1.8, 4)
    df.loc[tail_mask, "ore_pulp_pH"] = np.clip(np.round(df.loc[tail_mask, "ore_pulp_pH"] + 0.65, 4), 7.5, 11.5)
    df.loc[tail_mask, "silica_concentrate"] = np.round(
        df.loc[tail_mask, "silica_concentrate"] + 0.45 + rng.normal(0, 0.25, tail_mask.sum()),
        4,
    )
    df.to_csv(out_path, index=False)
    print(f"Updated dataset written to {out_path} ({len(df)} rows)")


if __name__ == "__main__":
    main()
