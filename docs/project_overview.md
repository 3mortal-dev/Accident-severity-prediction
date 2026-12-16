# Project Overview

## The problem

Road collisions are not evenly distributed in space, time, or circumstance. Some
crashes are slight; others are fatal or serious. If we can rank collisions by the risk
that they are severe **using information available at report time**, road-safety teams
can prioritise investigations, enforcement, and infrastructure work.

This project uses the UK Department for Transport **STATS19 road-safety open data for
2025** to build:

1. **A severe-collision risk ranker** - a model that assigns each collision a
   probability of being fatal or serious.
2. **A hotspot analysis** - a spatial view of where collisions, and especially severe
   collisions, concentrate.
3. **A Streamlit deployment app** - single-record risk checking, batch scoring, model
   performance, and data insights (`src/07_deployment/`).

The project is a graduation project. It is deliberately scoped to a single year of
STATS19 data and to features that are known when a collision is reported, so the model
does not peek at outcomes that only become known afterwards.

## What "severe" means

The raw target is `collision_severity`, coded by STATS19:

| Code | Meaning | Count (2025) | Share |
|---|---|---:|---:|
| 1 | Fatal | 1,453 | 1.4% |
| 2 | Serious | 25,191 | 24.8% |
| 3 | Slight | 74,881 | 73.8% |
| | **Total** | **101,525** | **100%** |

The modelling target is binary:

```text
severe = 1  if collision_severity is 1 (fatal) or 2 (serious)
severe = 0  if collision_severity is 3 (slight)
severe = missing if collision_severity is missing
```

That gives **26,644 severe collisions, 26.2% of the table**. The 74:26 imbalance is the
reason accuracy is a misleading headline. See [evaluation.md](evaluation.md) and
[../WHY_ACCURACY_IS_LOW.md](../WHY_ACCURACY_IS_LOW.md).

## The data

STATS19 is published as three linked tables plus a code guide. All tables are for 2025.

| Table | Rows | Columns (raw → clean) | Grain | Role |
|---|---:|---|---|---|
| Collisions | 101,525 | 73 → 75 | One row per collision | Main table; contains the target |
| Vehicles | 183,948 | 58 → 55 | One row per vehicle in a collision | Aggregated to one row per collision |
| Casualties | 127,883 | 40 → 23 | One row per casualty in a collision | **Excluded from modelling** (post-outcome leakage) |
| Code guide | - | - | One row per table/field/code | Decodes numeric codes into labels |

Key columns:

- `collision_index` - the collision key, unique in the collisions table and the join key
  for vehicles and casualties.
- `vehicle_reference` and `casualty_reference` - keys within a collision.
- `date` and `time` - combined into a single `datetime` column for the chronological
  split and blocked-month CV.
- `collision_severity` - the raw target, and the source of the binary `severe` target.
- `latitude`, `longitude` - used for spatial features and the hotspot analysis.

The raw files are downloaded from the project's dataset repository
(`3mortal-dev/Accident-severity-prediction-dataset`) by the scripts in
`src/01_data_preparation/`. See [data_pipeline.md](data_pipeline.md).

## Scope and non-goals

**In scope**

- 2025 STATS19 data only.
- Binary severity classification (fatal/serious vs slight).
- Features known at report time: road geometry, speed limit, time, light/weather/
  surface conditions, and aggregated vehicle-presence flags.
- Blocked-month cross-validation over Jan-Oct 2025 and a final chronological held-out
  test on Nov-Dec 2025.
- A spatial hotspot analysis.
- A Streamlit risk-checking and batch-scoring application.

**Out of scope**

- Causal claims. The model finds associations, not causes.
- Real-time or pre-crash prediction. The model scores a collision that has already been
  reported.
- Casualty-level modelling. The casualties table describes outcomes and would leak the
  target.
- Multi-year trends. Only 2025 is used.

## Repository map

```text
src/
  01_data_preparation/        Download raw files and standardise column names
  02_decoding/                Add readable <column>_label columns from the code guide
  03_cleaning/                Replace fake nulls, parse dates, build the target, save parquet
  04_eda/                     Column-drop helper used during EDA
  05_feature_selection_engineering/
                              Build the modelling table and aggregate vehicles
  06_split_preprocess/        Chronological split, blocked-month CV, linear/tree preprocessors
  07_deployment/              Streamlit app, pinned deployment requirements, model artifact
  09_xgboost_kaggle/          Authoritative Kaggle notebook with Optuna/XGBoost training
  models_for_kaggle/          Reproducible model scripts (Dummy, LogReg, RF, XGBoost, LightGBM)
notebooks/
  01_decoding/                Decoding walkthroughs
  02_exploration/             First-pass exploration of the three tables
  03_cleaning/                Cleaning notebooks (collisions, vehicles, casualties)
  04_eda/                     EDA Tasks 1-4 (data quality, time, road/environment, vehicles/people)
  06_split_preprocess/        Split and preprocessor sanity checks
  07_modeling/                Baseline experiments and blocked-month CV section (superseded)
docs/                         This documentation suite + the detailed logs
models/                       Legacy baseline pipeline + final deployment XGBoost pipeline
artifacts/                    Optuna/XGBoost CV results, feature list, selected parameters
data/
  raw/                        Downloaded source files (never edited in place)
  decoded/                    Cleaned tables with label columns (CSV)
  processed/                  Clean parquet tables used by modelling
```

> **Note on folder numbering:** `src/02_decoding/` is numbered before
> `src/03_cleaning/`, but the current scripts run cleaning first and then decode the
> cleaned parquet files. The folders are organised by concern, not by execution order.
> See [data_pipeline.md](data_pipeline.md#execution-order-important).

## Project phases

The original phase plan lives in the team's Obsidian notes. The status below reflects
both the notes and what is actually in the repository.

| Phase | Description | Status | Evidence |
|---|---|---|---|
| 01 | Data understanding and joining | Done | Exploration notebooks, issue #5, PR #1 |
| 02 | Cleaning | Done | `src/03_cleaning/`, [cleaning_log.md](cleaning_log.md), PRs #10, #17, #18, #24, #31 |
| 03 | EDA and visualisation | Done for Tasks 1-4; hotspot done | [EDA_log.md](EDA_log.md), issue #19-#22, PRs #27, #30, #32-#36 |
| 04 | Feature design and column selection | Done | [leakage_audit_and_feature_selection.md](leakage_audit_and_feature_selection.md) |
| 05 | Split and preprocessing | Implemented | `src/06_split_preprocess/`, commit `9674ad4`, `47f3c10`, notebook `04_preprocess_check.ipynb` |
| 06 | Baseline models | Implemented | `notebooks/07_modeling/01_base_line_modeling.ipynb`, commit `41eee54` |
| 07 | Advanced modelling | Done | Optuna-tuned XGBoost (Trial 24), 31 features, blocked-month CV, F2 threshold; `src/09_xgboost_kaggle/xgboost_tuned_model.ipynb`, `src/models_for_kaggle/04_xgboost.py` |
| 08 | Hotspot analysis | Done | Notebook committed; nine persistent hotspots; exposure rates; DBSCAN comparison |
| 09 | Dashboard and API | Implemented | Streamlit app in `src/07_deployment/` (risk checker, batch scoring, performance, insights) |
| 10 | MLOps and deployment | Partial | Reproducible training scripts and saved deployment artifact; no automated model tests or versioning yet |
| 11 | Report and documentation | In progress | This documentation suite and presentation deck |

Open issues: [#11](https://github.com/3mortal-dev/Accident-severity-prediction/issues/11)
(old/new shapes), [#16](https://github.com/3mortal-dev/Accident-severity-prediction/issues/16)
(aggregate and merge). See [roadmap.md](roadmap.md).

## How to read the results

The model is a **risk ranker**, not an accuracy classifier. Across five blocked-month
CV folds over Jan-Oct 2025, XGBoost (Optuna Trial 24) reaches mean PR-AUC **0.4412** and
ROC-AUC **0.6883**. On the held-out test months (Nov-Dec 2025):

| Metric | Value |
|---|---:|
| PR-AUC | **0.4032** (base rate 0.2567, **1.57x lift**) |
| ROC-AUC | **0.6666** |
| Recall at the F2-selected threshold (~0.099) | **0.9380** |
| Precision at the same threshold | 0.2895 |
| F1 | 0.4424 |
| Accuracy at the same threshold | 0.3931 |
| Majority-class accuracy | 0.7433 |

At the recall-oriented threshold the model catches about **94% of severe collisions**
with about **29% precision** while flagging about 83% of collisions. Its accuracy is
below the majority baseline **by design**, because the threshold trades accuracy for
recall. The full argument and the threshold table are in [evaluation.md](evaluation.md).
