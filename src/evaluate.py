"""Stage 5 (evaluate): compute RMSE/R2 metrics and write an auditable provenance.json."""

from __future__ import annotations

import hashlib
import json
import pickle
import platform
import subprocess
from pathlib import Path

import pandas as pd
import yaml
from sklearn.metrics import r2_score, root_mean_squared_error

from train import FEATURE_COLUMNS, TARGET_COLUMN


def get_git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def get_data_md5() -> str:
    dvc_file = Path("data/raw/silice.csv.dvc")
    if dvc_file.exists():
        meta = yaml.safe_load(dvc_file.read_text())
        outs = meta.get("outs") or []
        if outs and "md5" in outs[0]:
            return str(outs[0]["md5"])
    raw_file = Path("data/raw/silice.csv")
    if raw_file.exists():
        return hashlib.md5(raw_file.read_bytes()).hexdigest()
    return "unknown"


def main() -> None:
    params = yaml.safe_load(Path("params.yaml").read_text())
    test_df = pd.read_parquet("data/splits/test.parquet")
    with Path("models/model.pkl").open("rb") as fh:
        model = pickle.load(fh)

    preds = model.predict(test_df[FEATURE_COLUMNS])
    rmse = round(float(root_mean_squared_error(test_df[TARGET_COLUMN], preds)), 4)
    r2 = round(float(r2_score(test_df[TARGET_COLUMN], preds)), 4)

    metrics = {"rmse": rmse, "r2": r2}
    provenance = {
        "git_commit": get_git_commit(),
        "data_md5": get_data_md5(),
        "params": params,
        "python_version": platform.python_version(),
        "metrics": metrics,
    }

    Path("metrics").mkdir(parents=True, exist_ok=True)
    Path("metrics/scores.json").write_text(json.dumps(metrics, indent=2) + "\n")
    Path("metrics/provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print(f"Evaluated model: rmse={rmse:.4f}, r2={r2:.4f}")


if __name__ == "__main__":
    main()
