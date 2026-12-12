# Accident Severity Risk — Streamlit deployment

Streamlit deployment for the STATS19 accident-severity model. The app lives in
`src/07_deployment/` and reuses the project's shared modelling code instead of
keeping duplicate copies.

## What is included

| File | Purpose |
|---|---|
| `app.py` | Streamlit application (risk checker, batch scoring, performance, insights) |
| `artifacts/best_model.joblib` | Fitted scikit-learn + XGBoost pipeline |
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
folder. The live test curves and data-insight charts need:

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

The original `models/best_baseline_pipeline.joblib` stores an XGBoost booster
that cannot be deserialized by the installed XGBoost runtime
(`input stream corrupted`). The deployment therefore uses a retrained copy with
the same chronological split, the same feature engineering, and the same
XGBoost parameters. Its test metrics reproduce the reported results:

| Metric | Value |
|---|---|
| PR-AUC | 0.402 (base rate 0.257) |
| ROC-AUC | 0.670 |
| Recall at saved threshold | 0.787 |
| Precision at saved threshold | 0.324 |
| F1 | 0.459 |
| Accuracy | 0.524 (majority baseline 0.743) |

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
