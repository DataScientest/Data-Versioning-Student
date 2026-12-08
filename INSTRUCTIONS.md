# Chapter 1 Instructions: Why Git Alone Is Not Enough

## Objectives

1. Build the 100% Dockerized `toolbox` environment without installing Python packages on the host.
2. Verify that modifying `data/raw/silice.csv` produces two different evaluation scores on the exact same Git `HEAD` commit.

## Tasks

### Exercise 1.0: Clone and Verify `toolbox`

1. Inspect `compose.yaml` and check `data/raw/silice.csv`.
2. Build `toolbox` (`docker compose build toolbox`).
3. Verify `python --version` and `dvc --version` inside `toolbox`.

### Exercise 1.1: Reproduce Non-Reproducibility on a Single Git Commit

1. Check `git log -n 1 --oneline` and confirm `src/train.py` is clean.
2. Run `docker compose run --rm toolbox python src/train.py` and record `RMSE` and `R2`.
3. Simulate silent dataset drift with `docker compose run --rm toolbox python src/simulate_data_drift.py` and verify `git diff src/train.py` is empty.
4. Re-run `docker compose run --rm toolbox python src/train.py` and compare both scores under the exact same commit hash.
5. Restore the dataset with `git checkout -- data/raw/silice.csv`.
