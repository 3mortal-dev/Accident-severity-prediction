# Accident Severity Risk — Streamlit deployment

Streamlit deployment for the STATS19 accident-severity model. The app lives in
`src/07_deployment/` and reuses the project's shared modelling code instead of
keeping duplicate copies.

## What is included

| File | Purpose |
|---|---|
| `app.py` | Streamlit application (risk checker, batch scoring, performance, insights) |
| `artifacts/xgboost_model.joblib` | Fitted XGBoost pipeline from `src/models_for_kaggle/04_xgboost.py` |
| `requirements.txt` | Deployment dependencies with pinned versions |
| `.streamlit/config.toml` | Theme and server defaults |
| `run.bat` | One-click launcher (avoids PowerShell execution-policy blocks) |
| `run.ps1` | Launcher that reuses a local or repository virtual environment |

The app imports the modelling code directly from the project:

- `src/05_feature_selection_engineering/feature_engineering_module.py`
- `src/06_split_preprocess/split.py`
- `src/06_split_preprocess/preprocess.py`

Deploy the full repository (or at least keep those two source folders next to
`src/07_deployment`), because the fitted pipeline needs the project's
`preprocess.py` when it is unpickled.

It walks up from `app.py` to find the repository root, so it does not depend on
the terminal's working directory. You can override the detected root:

```powershell
$env:ACCIDENT_PROJECT_ROOT = "E:\Programming\Rowad Masr Data Science\Final project\repo"
```

The model, single-record scoring, and batch scoring work without the data
folder. The model performance page reads the held-out predictions stored in
the artifact; the data-insight charts need:

- `data/processed/collisions_clean.parquet`
- `data/processed/vehicles_clean.parquet`

## Run it

Open PowerShell in the deployment folder:

```powershell
cd "E:\Programming\Rowad Masr Data Science\Final project\repo\src\07_deployment"
```

Install the deployment dependencies once:

```powershell
..\..\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Start the app with the one-click launcher (recommended on Windows):

```powershell
.\run.bat
```

Or use the PowerShell launcher:

```powershell
.\run.ps1
```

If PowerShell blocks the script, either use `run.bat` or:

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

Or start Streamlit directly:

```powershell
..\..\.venv\Scripts\python.exe -m streamlit run app.py
```

From the repository root you can also run:

```powershell
.\.venv\Scripts\python.exe -m streamlit run src\07_deployment\app.py
```

Streamlit prints a local URL, usually <http://localhost:8501>. If the port is
busy:

```powershell
.\run.bat --server.port 8502
```

### Separate environment (optional)

```powershell
cd "E:\Programming\Rowad Masr Data Science\Final project\repo\src\07_deployment"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

`run.ps1` automatically prefers `src/07_deployment/.venv` when it exists, then
falls back to the repository `.venv`.

## Pages

- **Risk checker** — enter one collision and get a severe-collision probability,
  the saved operating threshold, and a review recommendation.
- **Batch scoring** — upload a CSV, preview scores, map flagged records, and
  download the results.
- **Model performance** — held-out test metrics plus live PR / ROC curves and a
  threshold trade-off table.
- **Data insights** — severe rate by hour, road type, and local authority from
  the 2025 processed data.

## Model note

The deployment uses the XGBoost model defined in
`src/models_for_kaggle/04_xgboost.py` (Optuna Trial 24 hyperparameters and the
31 selected features). Run that script to refresh
`models/xgboost_severity_pipeline.joblib` and
`src/07_deployment/artifacts/xgboost_model.joblib`:

```powershell
python src\models_for_kaggle\04_xgboost.py
```

`models/best_baseline_pipeline.joblib` remains only as a legacy fallback if the
XGBoost artifact is missing.

The pipeline is fitted on Jan-Oct 2025 and evaluated once on the held-out
Nov-Dec 2025 test months. Blocked-month CV over Jan-Oct used five folds, each
validating on a different 2-month block; the operating threshold (0.0992) was
selected by F2 on the out-of-fold CV predictions. The authoritative CV run is
`src/09_xgboost_kaggle/xgboost_tuned_model.ipynb`:

| Metric | Value |
|---|---|
| Mean CV PR-AUC | 0.441 |
| Mean CV ROC-AUC | 0.688 |
| Mean CV F1 | 0.451 |
| Test PR-AUC | 0.403 (base rate 0.257) |
| Test ROC-AUC | 0.667 |
| Recall at saved threshold (0.099) | 0.938 |
| Precision at saved threshold | 0.289 |
| F1 | 0.442 |
| Accuracy | 0.393 (majority baseline 0.743) |

The model is a **risk ranker**, not a causal model and not a claim that a
particular input caused a collision. At the saved threshold it is deliberately
recall-oriented: it catches most severe collisions while accepting many false
positives.

## Git status

No Git command was used to add, commit, or push anything. The deployment folder
appears as untracked in `git status`:

```text
?? src/07_deployment/
```
