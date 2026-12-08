# Chapter 4 Instructions: Continuous Guarantees with GitLab CI

## Objectives

1. Pull DVC-tracked data from RustFS and validate `data/raw/silice.csv` against `contracts/silice_schema.yaml`.
2. Write `.gitlab-ci.yml` (`pull_data` -> `check_contract` -> `repro_and_eval`) using `toolbox` and read-only S3 CI variables (`silice-ci-ro`).
3. Simulate a schema-breaking Merge Request, confirm `src/validate_contract.py` fails non-zero with `reports/contract_report.json`, and restore a valid state.

## Tasks

### Exercise 4.0: Verify the Data Contract Locally

1. Pull data (`docker compose run --rm toolbox dvc pull`) and inspect `contracts/silice_schema.yaml`.
2. Run `docker compose run --rm toolbox python src/validate_contract.py` and inspect `reports/contract_report.json`.

### Exercise 4.1: Author `.gitlab-ci.yml` with Contract Checks and Read-Only S3 Access

Create `.gitlab-ci.yml` at the repository root with:
- Three stages: `pull_data`, `check_contract`, `repro_and_eval`.
- Container image `silice-mlops-toolbox:1.0.0` (or your GitLab registry mirror of `toolbox`).
- Read-only credentials `$AWS_ACCESS_KEY_ID_RO` / `$AWS_SECRET_ACCESS_KEY_RO` passed via `dvc remote modify --local` in `pull_data`.
- `artifacts: when: always` archiving `reports/contract_report.json` in `check_contract`.
- `dvc repro --force` in `repro_and_eval`, archiving `metrics/scores.json` and `metrics/provenance.json`.

### Exercise 4.2: Simulate a Broken Schema and Block Regression

1. Create a temporary branch `test-contract-break`.
2. Rename column `ore_pulp_pH` to `pH_pulpe` in `data/raw/silice.csv`, update DVC (`dvc add`), and push with write access (`dvc push`).
3. Run `docker compose run --rm toolbox python src/validate_contract.py` and inspect the failure in `reports/contract_report.json`.
4. Restore `data/raw/silice.csv.dvc` from the previous commit (`git checkout HEAD~1 -- data/raw/silice.csv.dvc` and `dvc checkout data/raw/silice.csv.dvc`), re-run validation, and delete the temporary branch.
