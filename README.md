# Accident Severity Prediction

## Setup the Python environment

1. Open a terminal in the project folder.

2. Create the virtual environment:

```bash
python3 -m venv .venv
```

3. Activate it:

**Linux or macOS:**

```bash
source .venv/bin/activate
```

**Windows (Command Prompt):**

```bash
.venv\Scripts\activate
```

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

4. Install the project requirements:

```bash
python -m pip install -r requirements.txt
```

5. Run a script while the environment is active:

```bash
python src/01_data_preparation/prepare_casualties.py
python src/01_data_preparation/prepare_collisions.py
python src/01_data_preparation/prepare_vehicles.py
python src/01_data_preparation/prepare_guide.py
```

The matching notebooks are in `notebooks/01_decoding/`.

Raw source files are saved in `data/raw/`, decoded tables in `data/decoded/`, and clean tables in `data/processed/`.

## Run the EDA dashboard

From the repository root, with the virtual environment active:

```bash
python src/08_eda_dashboard/app.py
```

Then open <http://localhost:8504>. The dashboard uses the live processed tables
when present and falls back to the embedded verified snapshot for any missing
source.

To preview it in fallback-only mode:

```bash
EDA_FORCE_FALLBACK=1 python src/08_eda_dashboard/app.py
```

See [`src/08_eda_dashboard/README.md`](src/08_eda_dashboard/README.md) for
details and tests.

## Documentation

The full documentation suite is in [`docs/`](docs/README.md). Start with the
[project overview](docs/project_overview.md), then use the map below.

| Document | What it covers |
|---|---|
| [Project overview](docs/project_overview.md) | Problem, dataset, target, scope, repository map, phase status |
| [Data pipeline](docs/data_pipeline.md) | Download → clean → decode → EDA → features → split, with row counts |
| [EDA summary](docs/eda_summary.md) | Data-quality and missingness findings, task ownership |
| [Features and leakage](docs/features_and_leakage.md) | Feature list, drop rules, leakage audit, sin/cos experiment |
| [Modeling](docs/modeling.md) | Split, preprocessors, model families, hyperparameters, artifacts |
| [Evaluation](docs/evaluation.md) | PR-AUC/ROC-AUC framing, test results, threshold trade-off |
| [Contributions](docs/contributions.md) | Who did what, with commits, PRs, reviews, and issues |
| [Reproducibility](docs/reproducibility.md) | Environment, exact run order, regeneration, troubleshooting |
| [Roadmap](docs/roadmap.md) | Completed phases, open issues, next steps |

Supporting records: [cleaning policy](docs/cleaning_policy.md),
[cleaning log](docs/cleaning_log.md), [EDA log](docs/EDA_log.md),
[leakage audit](docs/leakage_audit_and_feature_selection.md), and
[why accuracy is low](WHY_ACCURACY_IS_LOW.md).

## Contributors

| Contributor | GitHub handles | Main areas |
|---|---|---|
| Ammar | `3mortal`, `3mortal-dev` | Repository setup, CI, cleaning infrastructure, feature engineering, split/preprocessing, baseline modelling, documentation |
| Abdelrahman Walid Elmarsafawy | `abdelrahman390` | Data merging/decoding, casualty cleaning, EDA Task 1, column drops, review/merge |
| Jana Mahmoud | `Jana-Badr`, `Jana Mahmoud` | Vehicle decoding/cleaning, EDA Task 2 |
| Abdelrhman | `abdelrhman8707` | Casualty cleaning (second batch), EDA Task 3 |
| Sara Mahmoud | `sarahmahmoudmohamed485-lab` | EDA Task 4, review |

The evidence-based breakdown — meaningful commits, PRs authored/merged, reviews, issues,
and the per-task ownership matrix — is in
[docs/contributions.md](docs/contributions.md). It is derived from Git history, the
GitHub API, and the team's cleaning/EDA logs, with identity aliases and caveats stated
explicitly.

## Project structure

```text
src/                        Python scripts
  01_data_preparation/      Download raw files + standardise column names
  02_decoding/              Add <column>_label columns from the code guide
  03_cleaning/              Replace fake nulls, parse dates, build the target
  04_eda/                   EDA column-drop helper
  05_feature_selection_engineering/  Build the modelling table + vehicle aggregates
  06_split_preprocess/      Chronological split + linear/tree preprocessors
notebooks/                  Jupyter notebooks
  01_decoding/
  02_exploration/
  03_cleaning/
  04_eda/                   EDA Tasks 1–4 (data quality, time, road/environment, vehicles/people)
  06_split_preprocess/      Split + preprocessor sanity checks
  07_modeling/              Baseline experiments + final test evaluation
docs/                       Documentation suite + detailed logs
models/                     Saved experiment results and the winner pipeline
data/
  raw/                      Original downloaded files
  decoded/                  Decoded tables (CSV)
  processed/                Clean tables (parquet, used by modelling)
```

> **Execution order:** the current scripts clean the tables and then decode the cleaned
> parquet files. The folder numbers describe concerns, not run order. See
> [docs/data_pipeline.md](docs/data_pipeline.md#execution-order-important).

## Model results (2025 STATS19)

Severe collisions (fatal or serious) are **26.2%** of the cleaned collisions, so
**accuracy is not a meaningful headline metric**: always predicting "slight"
already scores **~74%**. The model is therefore framed as a severe-collision
**risk ranker** and judged with PR-AUC / ROC-AUC plus an operating-point
trade-off.

Chronological split (no shuffling):

| Split | Months | Rows | Severe |
|---|---|---|---|
| Train | Jan–Aug 2025 | 66,738 | 26.4% |
| Validation | Sep–Oct 2025 | 17,194 | 26.1% |
| Test | Nov–Dec 2025 | 17,593 | 25.7% |

Held-out test results (XGBoost, threshold chosen on validation):

| Metric | Value |
|---|---|
| PR-AUC | **0.402** (base rate 0.257 → **1.57× lift**) |
| ROC-AUC | **0.669** |
| Recall at t ≈ 0.22 | **0.774** |
| Precision at t ≈ 0.22 | 0.327 |
| F1 at t ≈ 0.22 | 0.459 |
| Accuracy at t ≈ 0.22 | 0.533 |
| Majority-class accuracy | 0.743 |

**How to read this:** at the recall-oriented threshold the model catches ~77% of
severe collisions with ~33% precision. Its accuracy (53%) is below the 74%
majority baseline **by design** — that threshold trades accuracy for recall. At
t ≈ 0.30 the model reaches ~51% recall at ~38% precision (accuracy ~66%); at
t = 0.50 accuracy is ~75% but recall is only ~9%. Full numbers are in
`models/test_results.csv` and `models/experiment_results.csv`.

> **Do not report "52% accuracy."** Report PR-AUC 0.40 vs 0.26 baseline and the
> precision/recall operating point instead. Accuracy is a secondary diagnostic,
> always shown next to the majority baseline.
