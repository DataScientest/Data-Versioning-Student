# Final Practical Evaluation Instructions (`exam`)

## Context

This branch ends at the broken state (`HEAD`) where a late-arriving laboratory measurement leaks into a point-in-time Feast query. In the recent history (`d95aae1`) is the clean reference pipeline (`Reference v1.2: target to reproduce (rmse=0.1848)`).

## Tasks

### Part 1: Verify Environment and Target Commit

1. Ensure `rustfs` is running (`docker compose up -d rustfs`) and verify `toolbox` (`docker compose run --rm toolbox python --version`).
2. Inspect `git log --oneline -n 6` to locate reference commit `d95aae1` (`rmse=0.1848`, `r2=0.8509`).

### Part 2: Cache-Free Replay of the Target Commit (`d95aae1`)

1. Clone this local repository into `/tmp/silice-eval` (or `../silice-eval` on macOS/Windows Docker Desktop).
2. In `/tmp/silice-eval`, check out `d95aae1`.
3. Inspect `.dvc/config` to confirm zero secrets are committed, then read the read-only CI credentials from `.env.ci` (`cat .env.ci`) and configure `.dvc/config.local` with them pointing to `http://rustfs:9000`.
4. Run `docker compose run --rm toolbox dvc pull data/raw/silice.csv.dvc`, validate the data contract (`docker compose run --rm toolbox python src/validate_contract.py`), and run `docker compose run --rm toolbox dvc repro --force`.
5. Confirm `metrics/scores.json` and `metrics/provenance.json` reproduce `rmse=0.1848` (`r2=0.8509`).

### Part 3: Diagnose and Fix Temporal Leakage in Feast

1. Return to the main repository on branch `exam` (`HEAD`).
2. Apply the Feast registry (`docker compose run --rm toolbox feast -c feature_repo apply`), run `docker compose run --rm toolbox pytest tests/test_no_leakage.py -v`, and inspect the failure message.
3. Inspect `feature_repo/features.py` and fix the temporal field on `FileSource` so late-arriving samples cannot leak prior to their availability time.
4. Re-apply the Feast registry (`docker compose run --rm toolbox feast -c feature_repo apply`), re-run `pytest tests/test_no_leakage.py -v` until it passes cleanly, and remove `/tmp/silice-eval`.

## Passing Criteria

Total score: `/20` (minimum pass threshold: `14/20`), covering quiz mastery (`8 pts`), cache-free RO replay + contract validation (`7 pts`), and temporal leakage diagnosis (`5 pts`).
