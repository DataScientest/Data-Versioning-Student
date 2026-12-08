# Chapter 5 Instructions: Consistent Features with Feast

## Objectives

1. Apply the local Feast feature registry (`feature_repo/`) inside `toolbox`.
2. Build a historical training set up to `2026-06-15T10:00:00+00:00` and verify zero future-measurement leakage.
3. Materialize features to the SQLite online store and prove bit-exact `offline == online` parity (`max diff = 0.0`).
4. Reproduce and fix the late-arriving measurement leakage (`measured_at` vs `available_at`) in `feature_repo/features.py`.

## Tasks

### Exercise 5.0: Apply the Feast Registry

1. Inspect `feature_repo/feature_store.yaml` and `feature_repo/features.py`.
2. Run `docker compose run --rm toolbox feast -c feature_repo apply` and `feast -c feature_repo feature-views list`.

### Exercise 5.1: Build Historical Features and Pass Future-Leakage Check

1. Run `docker compose run --rm toolbox python src/build_training_set.py --cutoff "2026-06-15T10:00:00+00:00"`.
2. Run `docker compose run --rm toolbox pytest tests/test_feast_consistency.py -k no_future_leakage -v`.

### Exercise 5.2: Materialize to SQLite and Verify Offline/Online Parity

1. Run `docker compose run --rm toolbox feast -c feature_repo materialize 2026-01-01T00:00:00+00:00 2026-06-15T10:00:00+00:00`.
2. Run `docker compose run --rm toolbox python src/check_online_offline_parity.py --at "2026-06-15T10:00:00+00:00"`.

### Exercise 5.3: Reproduce and Fix Late-Arriving Measurement Leakage

1. Run `docker compose run --rm toolbox pytest tests/test_feast_consistency.py -k late_arriving_leakage -v` and inspect the failure.
2. Update the `FileSource` in `feature_repo/features.py` so `timestamp_field="available_at"` is used instead of `"measured_at"`.
3. Re-run `feast -c feature_repo apply` and `pytest tests/test_feast_consistency.py -v`.
