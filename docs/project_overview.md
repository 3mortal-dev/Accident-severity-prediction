# Project Overview

## The problem

Road collisions are not evenly distributed in space, time, or circumstance. Some
crashes are slight; others are fatal or serious. If we can rank collisions by the risk
that they are severe **using information available at report time**, road-safety teams
can prioritise investigations, enforcement, and infrastructure work.

This project uses the UK Department for Transport **STATS19 road-safety open data for
2025** to build:

1. **A severe-collision risk ranker** — a model that assigns each collision a
   probability of being fatal or serious.
2. **A hotspot analysis** — a spatial view of where collisions, and especially severe
   collisions, concentrate (in progress).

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
| Code guide | — | — | One row per table/field/code | Decodes numeric codes into labels |

Key columns:

- `collision_index` — the collision key, unique in the collisions table and the join key
  for vehicles and casualties.
- `vehicle_reference` and `casualty_reference` — keys within a collision.
- `date` and `time` — combined into a single `datetime` column for the chronological
  split.
- `collision_severity` — the raw target, and the source of the binary `severe` target.
- `latitude`, `longitude` — used for spatial features and the hotspot analysis.

The raw files are downloaded from the project's dataset repository
(`3mortal-dev/Accident-severity-prediction-dataset`) by the scripts in
`src/01_data_preparation/`. See [data_pipeline.md](data_pipeline.md).

## Scope and non-goals

**In scope**

- 2025 STATS19 data only.
- Binary severity classification (fatal/serious vs slight).
- Features known at report time: road geometry, speed limit, time, light/weather/
  surface conditions, and aggregated vehicle-presence flags.
- A chronological train/validation/test split so the evaluation respects time.
- A spatial hotspot analysis.

**Out of scope**

- Causal claims. The model finds associations, not causes.
- Real-time or pre-crash prediction. The model scores a collision that has already been
  reported.
- Casualty-level modelling. The casualties table describes outcomes and would leak the
  target.
- Multi-year trends. Only 2025 is used.
- Deployment, dashboards, and MLOps. These are later phases (see
  [roadmap.md](roadmap.md)).

## Repository map

```text
src/
  01_data_preparation/        Download raw files and standardise column names
  02_decoding/                Add readable <column>_label columns from the code guide
  03_cleaning/                Replace fake nulls, parse dates, build the target, save parquet
  04_eda/                     Column-drop helper used during EDA
  05_feature_selection_engineering/
                              Build the modelling table and aggregate vehicles
  06_split_preprocess/        Chronological split + linear/tree preprocessors
notebooks/
  01_decoding/                Decoding walkthroughs
  02_exploration/             First-pass exploration of the three tables
  03_cleaning/                Cleaning notebooks (collisions, vehicles, casualties)
  04_eda/                     EDA Tasks 1–4 (data quality, time, road/environment, vehicles/people)
  06_split_preprocess/        Split and preprocessor sanity checks
  07_modeling/                Baseline experiments and the final test evaluation
docs/                         This documentation suite + the detailed logs
models/                       Saved experiment results and the winning pipeline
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
| 03 | EDA and visualisation | Done for Tasks 1–4; hotspot partial | [EDA_log.md](EDA_log.md), issue #19–#22, PRs #27, #30, #32–#36 |
| 04 | Feature design and column selection | Done | [leakage_audit_and_feature_selection.md](leakage_audit_and_feature_selection.md) |
| 05 | Split and preprocessing | Implemented | `src/06_split_preprocess/`, commit `9674ad4`, `47f3c10`, notebook `04_preprocess_check.ipynb` |
| 06 | Baseline models | Implemented | `notebooks/07_modeling/01_base_line_modeling.ipynb`, commit `41eee54` |
| 07 | Advanced modelling | Not started | Only baseline families compared so far |
| 08 | Hotspot analysis | Partial | `data/processed/hotspot_cells.parquet`, Obsidian hotspot note, issue #23 open |
| 09 | Dashboard and API | Not started | — |
| 10 | MLOps and deployment | Not started | — |
| 11 | Report and documentation | In progress | This documentation suite |

Open issues: [#11](https://github.com/3mortal-dev/Accident-severity-prediction/issues/11)
(old/new shapes), [#16](https://github.com/3mortal-dev/Accident-severity-prediction/issues/16)
(aggregate and merge), [#23](https://github.com/3mortal-dev/Accident-severity-prediction/issues/23)
(hotspot analysis). See [roadmap.md](roadmap.md).

## How to read the results

The model is a **risk ranker**, not an accuracy classifier. On the held-out test months
(Nov–Dec 2025), XGBoost reaches:

| Metric | Value |
|---|---:|
| PR-AUC | **0.402** (base rate 0.257, **1.57× lift**) |
| ROC-AUC | **0.669** |
| Recall at the validation-selected threshold (≈0.22) | **0.774** |
| Precision at the same threshold | 0.327 |
| Accuracy at the same threshold | 0.533 |
| Majority-class accuracy | 0.743 |

At the recall-oriented threshold the model catches about **77% of severe collisions**
with about **33% precision**. Its accuracy is below the majority baseline **by design**,
because the threshold trades accuracy for recall. The full argument and the threshold
table are in [evaluation.md](evaluation.md).
