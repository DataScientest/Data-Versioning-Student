# silice-mlops: Data Versioning in MLOps

Starter repository for **silice-mlops**, the hands-on project accompanying the *Data Versioning* module.

The goal is to predict silica concentration (`silica_concentrate`) in an industrial flotation circuit from 1,817 hourly sensor and laboratory measurements while guaranteeing end-to-end data lineage, S3 least-privilege access, automated data contracts in CI, and leakage-free feature serving.

## Prerequisites

- Docker and Docker Compose (`docker compose`)
- Git
- **Zero local Python installation required:** every tool (`python`, `dvc`, `feast`, `pandera`, `scikit-learn`, `pytest`, `aws`) runs inside the `toolbox` container.

## Branch Progression

Check out the branch matching the chapter you are working on:

| Branch | Starting Scope |
|---|---|
| `main` | Base `toolbox` Docker setup and raw dataset `data/raw/silice.csv` |
| `chapter-01` | Git limits and non-reproducible training script (`src/train.py`, `src/simulate_data_drift.py`) |
| `chapter-02` | Local S3 object storage (`rustfs`), least-privilege read-only policy (`silice-ci-ro`) |
| `chapter-03` | Modular 5-stage pipeline (`prepare`, `features`, `split`, `train`, `evaluate`), `params.yaml`, skeleton `dvc.yaml` |
| `chapter-04` | DVC-tracked data + Pandera data contract (`contracts/silice_schema.yaml`, `src/validate_contract.py`) |
| `chapter-05` | Local Feast feature store (`feature_repo/`) and consistency/leakage test suite |
| `exam` | Practical evaluation (clean DVC replay reference commit + temporal leakage debugging task) |

## Quick Start

```bash
git clone https://github.com/DataScientest/Data-Versionning-Student.git
cd Data-Versionning-Student
git checkout chapter-01
docker compose build toolbox
```

Each chapter branch includes an `INSTRUCTIONS.md` file (and `EXAM_INSTRUCTIONS.md` on `exam`) detailing the tasks to perform. Solutions are omitted from this repository.
