"""Validate data/raw/silice.csv against the versioned Pandera data contract."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import pandera.pandas as pa
import yaml


def build_schema(spec: dict) -> pa.DataFrameSchema:
    """Build a strict Pandera DataFrameSchema from contracts/silice_schema.yaml."""
    columns = {}
    for col_name, rules in spec["required_columns"].items():
        checks = []
        if "min" in rules:
            checks.append(pa.Check.ge(rules["min"]))
        if "max" in rules:
            checks.append(pa.Check.le(rules["max"]))

        dtype_name = rules["dtype"]
        if dtype_name == "int":
            dtype = int
        elif dtype_name == "float":
            dtype = float
        elif dtype_name == "datetime":
            dtype = "datetime64[ns, UTC]"
        else:
            raise ValueError(f"Unsupported dtype in contract: {dtype_name}")

        columns[col_name] = pa.Column(dtype, checks=checks, nullable=False)

    return pa.DataFrameSchema(columns=columns, strict=True, coerce=False)


def main() -> int:
    spec = yaml.safe_load(Path("contracts/silice_schema.yaml").read_text())
    schema_version = str(spec["schema_version"])
    df = pd.read_csv("data/raw/silice.csv")

    errors: list[str] = []
    required = list(spec["required_columns"].keys())
    for col in required:
        if col not in df.columns:
            errors.append(f"column '{col}' not in dataframe")

    if not errors:
        for col, rules in spec["required_columns"].items():
            if rules["dtype"] == "datetime":
                try:
                    df[col] = pd.to_datetime(df[col], utc=True)
                except Exception as exc:
                    errors.append(f"column '{col}' failed datetime parsing: {exc}")

    if not errors:
        schema = build_schema(spec)
        try:
            schema.validate(df, lazy=True)
        except pa.errors.SchemaErrors as exc:
            for _, row in exc.failure_cases.iterrows():
                errors.append(f"{row.get('column', 'dataframe')}: {row.get('check', '')} ({row.get('failure_case', '')})")
        except pa.errors.SchemaError as exc:
            errors.append(str(exc))

        ts_col = spec.get("timestamp_column", "timestamp")
        if not df[ts_col].is_monotonic_increasing:
            errors.append(f"column '{ts_col}' is not monotonically increasing")

    report_path = Path("reports/contract_report.json")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    if errors:
        report = {"status": "failed", "schema_version": schema_version, "errors": errors}
        report_path.write_text(json.dumps(report, indent=2) + "\n")
        print(f"Contract validation FAILED: {errors[0]}")
        return 1

    report = {"status": "passed", "schema_version": schema_version, "rows": len(df), "errors": []}
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(f"Contract validation PASSED ({len(df)} rows checked)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
