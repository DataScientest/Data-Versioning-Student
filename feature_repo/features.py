"""Feast entity and FeatureView definitions for silice-mlops."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path

from feast import Entity, FeatureView, Field, FileSource, ValueType
from feast.types import Float64

ROOT_DIR = Path(__file__).resolve().parent.parent

silice_line = Entity(
    name="line_id",
    value_type=ValueType.INT64,
    description="Flotation line identifier",
)

silice_source = FileSource(
    name="silice_features_source",
    path=str(ROOT_DIR / "data" / "features" / "silice_features.parquet"),
    timestamp_field="measured_at",
)

silice_sensors_fv = FeatureView(
    name="silice_sensors",
    entities=[silice_line],
    ttl=timedelta(days=90),
    schema=[
        Field(name="iron_feed", dtype=Float64),
        Field(name="silica_feed", dtype=Float64),
        Field(name="starch_flow", dtype=Float64),
        Field(name="amina_flow", dtype=Float64),
        Field(name="ore_pulp_flow", dtype=Float64),
        Field(name="ore_pulp_pH", dtype=Float64),
        Field(name="ore_pulp_density", dtype=Float64),
        Field(name="air_flow", dtype=Float64),
        Field(name="froth_level", dtype=Float64),
        Field(name="silica_feed_roll_mean", dtype=Float64),
        Field(name="ore_pulp_pH_roll_mean", dtype=Float64),
    ],
    online=True,
    source=silice_source,
)
