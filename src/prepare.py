"""Stage 1 (prepare): validate timestamps and write cleaned parquet dataset."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def main() -> None:
    raw_path = Path("data/raw/silice.csv")
    out_path = Path("data/prepared/silice_clean.parquet")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(raw_path)
    for col in ("timestamp", "measured_at", "available_at"):
        df[col] = pd.to_datetime(df[col], utc=True)

    df = df.dropna().sort_values("measured_at").reset_index(drop=True)
    df.to_parquet(out_path, index=False)
    print(f"Prepared {len(df)} rows -> {out_path}")


if __name__ == "__main__":
    main()
