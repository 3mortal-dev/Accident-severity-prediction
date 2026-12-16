# Reproducibility

This document explains how to recreate the environment, the data, and the model results
from a fresh clone.

## Prerequisites

- Python 3.10 or newer. The project was last run with **Python 3.14.8**.
- Git.
- About 1 GB of free disk space for the raw, decoded, and processed tables.
- A shell (Linux/macOS) or PowerShell (Windows).

## 1. Clone and create the environment

```bash
git clone https://github.com/3mortal-dev/Accident-severity-prediction.git
cd Accident-severity-prediction

python3 -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -r requirements-ml.txt
```

`requirements-ml.txt` lists the modelling packages that are not in the notebook base
`requirements.txt`: `xgboost`, `lightgbm`, `imbalanced-learn`, `optuna`, and their
data-science dependencies. At the snapshot the key versions were:

| Package | Version used at the snapshot |
|---|---|
| `xgboost` | 3.4.1 |
| `lightgbm` | 4.7.0 |
| `imbalanced-learn` | 0.14.2 |
| `scikit-learn` | 1.9.1 (worktree environment) / 1.10.0 (local notebook run) |
| `pandas` | 3.1.1 |
| `numpy` | 2.5.4 |

`pyarrow` is required to read/write parquet and is already listed.

The Streamlit deployment app has its own pinned requirements in
`src/07_deployment/requirements.txt` (`xgboost==3.4.1`, streamlit, etc.).

## 2. Download and prepare the raw data

```bash
python src/01_data_preparation/prepare_collisions.py
python src/01_data_preparation/prepare_vehicles.py
python src/01_data_preparation/prepare_casualties.py
python src/01_data_preparation/prepare_guide.py
```

This downloads the 2025 STATS19 files from the dataset repository into `data/raw/` and
standardises the column names. The files are cached: re-running the scripts does not
download them again.

Expected files:

```text
data/raw/collisions_raw_2025.csv      101,525 rows
data/raw/vehicles_raw_2025.csv        183,948 rows
data/raw/casualties_raw_2025.csv      127,883 rows
data/raw/code_guide_2025.xlsx
```

## 3. Clean the tables

```bash
python src/03_cleaning/clean_collisions.py
python src/03_cleaning/clean_vehicles.py
python src/03_cleaning/clean_casualties.py
```

Expected outputs:

```text
data/processed/collisions_clean.parquet   101,525 x 75
data/processed/vehicles_clean.parquet     183,948 x 55
data/processed/casualties_clean.parquet   127,883 x 23
```

Each script prints its replacement report and a final shape. The collisions and vehicles
scripts also verify their outputs by reloading the parquet.

## 4. Decode the tables (needed by the model scripts)

```bash
python src/02_decoding/decode_collisions.py
python src/02_decoding/decode_vehicles.py
python src/02_decoding/decode_casualties.py
```

These produce `data/decoded/*_decoded.csv` with readable `<column>_label` columns. They
read the clean parquet, so run step 3 first (the scripts will run cleaning automatically
if the parquet is missing).

The baseline notebook (step 5) reads the processed parquet tables directly. The final
model scripts in `src/models_for_kaggle/` read the decoded CSVs in `data/decoded/`.

## 5. Run the notebooks

Open Jupyter from the repository root:

```bash
jupyter lab
```

Run the notebooks in this order:

| Order | Notebook | What it checks |
|---|---|---|
| 1 | `notebooks/02_exploration/explore_collisions.ipynb` | First look at collisions |
| 2 | `notebooks/02_exploration/explore_vehicles.ipynb` | First look at vehicles |
| 3 | `notebooks/02_exploration/explore_casualties.ipynb` | First look at casualties |
| 4 | `notebooks/03_cleaning/clean_collisions.ipynb` | Cleaning walkthrough |
| 5 | `notebooks/03_cleaning/clean_vehicles.ipynb` | Cleaning walkthrough |
| 6 | `notebooks/03_cleaning/clean_casualties.ipynb` | Cleaning walkthrough |
| 7 | `notebooks/04_eda/eda_data_quality.ipynb` | Data-quality EDA (Task 1) |
| 8 | `notebooks/04_eda/eda_time.ipynb` | Target and time patterns (Task 2) |
| 9 | `notebooks/04_eda/eda_road_environment.ipynb` | Road and environment (Task 3) |
| 10 | `notebooks/04_eda/eda_vehicles_people.ipynb` | Vehicles and people (Task 4) |
| 11 | `notebooks/06_split_preprocess/04_preprocess_check.ipynb` | Split and preprocessor sanity checks |
| 12 | `notebooks/07_modeling/01_base_line_modeling.ipynb` | Baseline experiments + blocked-month CV section (superseded for final results) |

The Task 2-4 notebooks were merged to `main` through PRs #34, #30/#36, and #33. If you
are on an older feature branch, switch to `main` or fetch those PRs first.

The authoritative final training run is the Kaggle notebook
`src/09_xgboost_kaggle/xgboost_tuned_model.ipynb` (GPU XGBoost + Optuna, 31 features,
blocked-month CV). Its reproducible CPU counterpart is
`src/models_for_kaggle/04_xgboost.py` (step 6).

## 6. Regenerate the final model artifacts

Run the deployment model script from the repository root:

```bash
python src/models_for_kaggle/04_xgboost.py
```

It runs 5-fold blocked-month CV over Jan-Oct, selects the threshold by F2 on the
out-of-fold predictions, refits on Jan-Oct, evaluates Nov-Dec once, and writes:

| Artifact | Tracked? | Contents |
|---|---|---|
| `models/xgboost_severity_pipeline.joblib` | No (generated) | Deployment artifact: `model_name`, `pipeline`, `feature_columns`, `threshold`, `cv_metrics`, `test_metrics`, `test_targets`, `test_probabilities` |
| `src/07_deployment/artifacts/xgboost_model.joblib` | No (generated) | Identical copy used by the Streamlit app |
| `artifacts/xgboost_cv_results.csv` | No | Per-fold CV metrics |
| `artifacts/xgboost_cv_summary.json` | No | Mean CV metrics |
| `artifacts/best_xgboost_params.json` | No | Optuna Trial 24 parameters and objective |
| `artifacts/all_features.json` | No | The 31 selected feature names |

The baseline notebook writes `models/best_baseline_pipeline.joblib`,
`models/experiment_results.csv`, and `models/test_results.csv`. Those belong to the
earlier chronological-split baseline study; `best_baseline_pipeline.joblib` is kept only
as a legacy fallback in the app.

### Loading the saved pipeline

```python
import sys
import joblib

sys.path.append("src/06_split_preprocess")   # the joblib references the preprocess module

artifact = joblib.load("models/xgboost_severity_pipeline.joblib")
pipeline = artifact["pipeline"]
threshold = artifact["threshold"]
features = artifact["feature_columns"]

probs = pipeline.predict_proba(X[features])[:, 1]
pred = (probs >= threshold).astype(int)
```

You must pass a DataFrame with exactly the 31 columns in
`artifact["feature_columns"]`, in any order (scikit-learn selects by name). Category
codes should be integer-like values or strings (`3` / `"3"`); `preprocess.py`
normalises float-like strings such as `"3.0"` to `"3"`.

## 7. Verify the result

After a clean run, check:

| Check | Expected |
|---|---|
| Collisions rows | 101,525 |
| Vehicles rows | 183,948 |
| Casualties rows | 127,883 |
| Severe share (all collisions) | 26.2% |
| Test rows (Nov-Dec) | 17,593 |
| Test severe share | 25.7% |
| Mean CV PR-AUC (notebook, 5 folds) | 0.4412 |
| Mean CV ROC-AUC (notebook, 5 folds) | 0.6883 |
| Mean CV F1 (notebook, 5 folds) | 0.4512 |
| CPU artifact CV PR-AUC | ≈ 0.4398 |
| Deployment threshold | 0.0992 |
| Test PR-AUC | ≈ 0.4032 |
| Test ROC-AUC | ≈ 0.6666 |
| Test recall / precision at threshold | ≈ 0.9380 / 0.2895 |
| Test F1 / accuracy | ≈ 0.4424 / 0.3931 |

Small differences in the last decimal place can occur across library versions and
CPU/GPU hardware.

## Troubleshooting

### `ModuleNotFoundError: No module named 'preprocess'`

The saved joblib references the `preprocess` module. Add the preprocessing directory to
`sys.path` before loading:

```python
import sys
sys.path.append("src/06_split_preprocess")
```

### `ValueError: Unhandled feature columns ...`

A column in `X` is not registered in `preprocess.py`. Add it to `NUMERIC_COLS`,
`BOOL_COLS`, or `CATEGORICAL_COLS`, or drop it in `feature_engineering_module.ALWAYS_DROP`.

Example: if you enable `hour_sin` and `hour_cos`, register both in `NUMERIC_COLS`.

### `Unable to find a usable engine` when reading parquet

Install `pyarrow`:

```bash
python -m pip install pyarrow
```

### The clean tables are stale

The decode scripts skip cleaning when the parquet already exists. If you changed a
cleaning rule, re-run the cleaning script or delete the parquet:

```bash
rm data/processed/collisions_clean.parquet
python src/03_cleaning/clean_collisions.py
```

### `drop_columns.py` changed my decoded CSVs

`src/04_eda/drop_columns.py` edits the decoded CSVs in place and its backup code is
commented out. Re-run the matching `decode_*.py` script to regenerate them.

### The baseline notebook is slow

The baseline notebook fits 12 experiments, including SMOTE variants. On a laptop it can
take several minutes. The tree models use `n_jobs=-1`. The final model script
`src/models_for_kaggle/04_xgboost.py` is faster but still fits five CV folds plus the
final pipeline with 1,500 trees per fold.

### `models/*.csv` is missing

The experiment CSVs are ignored by Git. Run the baseline notebook to regenerate
`models/experiment_results.csv` and `models/test_results.csv`, or run
`src/models_for_kaggle/04_xgboost.py` to regenerate the CV artifacts under `artifacts/`
and the deployment artifact.

### Streamlit app cannot find the artifact

Run `python src/models_for_kaggle/04_xgboost.py` to generate
`models/xgboost_severity_pipeline.joblib` and
`src/07_deployment/artifacts/xgboost_model.joblib`. If the XGBoost artifact is missing,
the app falls back to the legacy baseline pipeline.

## What is intentionally not committed

- `data/raw/`, `data/decoded/`, `data/processed/` - large data files.
- Generated model artifacts and experiment CSVs - they can be regenerated.
- `.venv/`, `__pycache__/`, `.ipynb_checkpoints/`, `.ipynb.nvim/` - local environment
  and editor files.
- `mlruns/`, `*.db`, `*.parquet` - experiment tracking and data artifacts.

The repository is reproducible from the download scripts plus the tracked code and
notebooks.
