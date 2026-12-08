# Chapter 3 Instructions: Versioning and Replaying with DVC

## Objectives

1. Initialize DVC and configure the default `rustfs` S3 remote (`s3://silice-dvc`) with credentials stored strictly in `.dvc/config.local`.
2. Track `data/raw/silice.csv` with `dvc add` and push raw data to RustFS (`dvc push`).
3. Run the 5-stage `dvc.yaml` pipeline (`prepare`, `features`, `split`, `train`, `evaluate`), compare metrics across parameter edits, and prove cache-free replay in a clean clone with `metrics/provenance.json`.

## Tasks

### Exercise 3.0: Initialize DVC and Connect RustFS Remote

1. Ensure `rustfs` is up (`docker compose up -d rustfs`) and create bucket `s3://silice-dvc`.
2. Run `dvc init`, `dvc remote add -d rustfs s3://silice-dvc`, and `dvc remote modify rustfs endpointurl http://rustfs:9000`.
3. Store `access_key_id` and `secret_access_key` strictly via `--local` (`.dvc/config.local`, never committed).

### Exercise 3.1: Track `silice.csv` with DVC and Push to S3

1. Track `data/raw/silice.csv` (`git rm --cached data/raw/silice.csv` if still tracked, then `dvc add data/raw/silice.csv`).
2. Push to RustFS (`dvc push`) and commit `.dvc/`, `data/raw/.gitignore`, and `data/raw/silice.csv.dvc`.

### Exercise 3.2: Run the 5-Stage Pipeline and Compare Metrics

1. Run `docker compose run --rm toolbox dvc repro` and inspect `dvc metrics show`.
2. Commit `dvc.yaml`, `dvc.lock`, `params.yaml`, `metrics/scores.json`, and `metrics/provenance.json`.
3. Change `n_estimators: 100` to `n_estimators: 200` in `params.yaml`, run `dvc repro`, observe skipped stages, and inspect `dvc metrics diff`.

### Exercise 3.3: Cache-Free Replay in a Fresh Clone

1. Commit the `n_estimators: 200` run and run `dvc push`.
2. Clone the local repository into `/tmp/silice-clone-vierge` and check out `HEAD~1`.
3. Configure `--local` RustFS credentials in the clone, pull `data/raw/silice.csv.dvc`, run `dvc repro --force`, verify `metrics/scores.json` and `metrics/provenance.json` match the first run, then delete `/tmp/silice-clone-vierge`.
