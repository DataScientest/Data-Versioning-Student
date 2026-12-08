# Chapter 2 Instructions: S3 Object Storage with RustFS

## Objectives

1. Start the containerized `rustfs` S3-compatible object store and verify health on ports `9000` (API) and `9001` (web console).
2. Store two distinct versions of `silice.csv` in `s3://silice-data` and compare their `ETag` and `sha256sum`.
3. Provision a least-privilege read-only user (`silice-ci-ro`) using `policies/silice-ci-ro.json` and `scripts/setup_rustfs_ro.py`, then verify `AccessDenied` on write attempts.

## Tasks

### Exercise 2.0: Start RustFS and Verify S3 API

1. Start `rustfs` (`docker compose up -d rustfs`) and verify `Up (healthy)`.
2. Test `docker compose run --rm toolbox aws --endpoint-url http://rustfs:9000 s3 ls`.

### Exercise 2.1: Upload Two Dataset Versions and Compare Digests

1. Create bucket `s3://silice-data`.
2. Upload `data/raw/silice.csv` to `s3://silice-data/raw/v1/silice.csv`.
3. Generate `/tmp/silice_v2.csv` inside `toolbox` using `python src/simulate_data_drift.py --out /tmp/silice_v2.csv`, upload it to `s3://silice-data/raw/v2/silice.csv`, and compute local `sha256sum`.
4. Query `aws --endpoint-url http://rustfs:9000 s3api head-object` for both keys to compare `ETag` and `ContentLength`.

### Exercise 2.2: Apply Read-Only Access and Verify Write Refusal

1. Run `docker compose run --rm toolbox python scripts/setup_rustfs_ro.py`.
2. Verify read access using `.env.ci`: `docker compose --env-file .env.ci run --rm toolbox aws --endpoint-url http://rustfs:9000 s3 ls s3://silice-data/raw/v1/silice.csv`.
3. Verify write refusal: attempt `s3 cp` to `s3://silice-data/raw/v1/silice.csv` using `docker compose --env-file .env.ci run --rm toolbox ...` and observe `AccessDenied`.
