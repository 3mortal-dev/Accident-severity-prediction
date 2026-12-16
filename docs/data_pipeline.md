# Data Pipeline

This document describes how a raw STATS19 file becomes the modelling table that the
model consumes. It complements the per-decision records in
[cleaning_policy.md](cleaning_policy.md), [cleaning_log.md](cleaning_log.md), and
[EDA_log.md](EDA_log.md).

## Execution order (important)

The source folders are numbered by concern, not by execution order. The current scripts
run **cleaning before decoding**:

```text
data/raw/*.csv
    │
    │  src/01_data_preparation/prepare_*.py
    │  (download + standardise column names)
    ▼
data/raw/*.csv  (normalised names)
    │
    │  src/03_cleaning/clean_*.py
    │  (fake nulls → NaN, dates, target, keys, labels)
    ▼
data/processed/*_clean.parquet
    │
    │  src/02_decoding/decode_*.py
    │  (read the clean parquet, add/refresh <column>_label, save CSV)
    ▼
data/decoded/*_decoded.csv
    │
    │  notebooks/04_eda + src/04_eda/drop_columns.py (optional)
    ▼
EDA-selected tables
    │
    │  src/05_feature_selection_engineering/feature_engineering_module.py
    ▼
modelling table X, y
    │
    │  src/06_split_preprocess/split.py + preprocess.py
    ▼
train / validation / test pipelines
```

Each `decode_*.py` checks whether the corresponding clean parquet exists. If it does
not, the script runs the matching cleaning script first. This is why you can start from
either end, but it also means a **stale clean parquet is not rebuilt automatically** —
delete it or re-run the cleaning script if you change a cleaning rule.

## Stage 1 — Download and standardise (`src/01_data_preparation/`)

| Script | Output | Source |
|---|---|---|
| `prepare_collisions.py` | `data/raw/collisions_raw_2025.csv` | `dft-road-casualty-statistics-collision-2025.csv` |
| `prepare_vehicles.py` | `data/raw/vehicles_raw_2025.csv` | `dft-road-casualty-statistics-vehicle-2025.csv` |
| `prepare_casualties.py` | `data/raw/casualties_raw_2025.csv` | `dft-road-casualty-statistics-casualty-2025.csv` |
| `prepare_guide.py` | `data/raw/code_guide_2025.xlsx` | `dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025.xlsx` |

All four files live in the dataset repository
`3mortal-dev/Accident-severity-prediction-dataset`. The scripts download a file only
when it is missing, then normalise column names:

```text
strip whitespace → lowercase → spaces to underscores → hyphens to underscores
```

> **Nuance:** the "raw files are never edited" rule in
> [cleaning_policy.md](cleaning_policy.md) means no *values* are edited. The preparation
> scripts do rewrite the CSV once to standardise column names; after that, the files are
> treated as immutable inputs.

## Stage 2 — Cleaning (`src/03_cleaning/`)

The cleaning rules are defined in [cleaning_policy.md](cleaning_policy.md). Every
replacement is logged in [cleaning_log.md](cleaning_log.md) with its count, owner, and
PR.

### Collisions — `clean_collisions.py`

Input: `data/raw/collisions_raw_2025.csv` and the code guide.

Steps:

1. Drop exact duplicate rows (none in 2025).
2. Replace fake nulls with `NaN` using a single `MISSING_CODES` dictionary. `-1` means
   "data missing or out of range"; extra codes such as `9` or `99` are added per column
   only when the guide says they mean unknown.
3. Rebuild every `<column>_label` from the guide, so a missing code has a missing label.
4. Parse `date` (`%d/%m/%Y`) and `time`, and combine them into `datetime`.
5. Build the binary `severe` target (`1` = fatal/serious, `0` = slight, `NaN` when
   severity is missing).
6. Check that `collision_index` is unique and non-null, and count date failures, dates
   outside 2025, and missing targets.
7. Save to parquet and reload to verify shape and datetime dtype.

Output: `data/processed/collisions_clean.parquet`, **101,525 rows × 75 columns**.

Important columns in the output: the raw coded columns, the `_label` columns, `datetime`,
and `severe`.

### Vehicles — `clean_vehicles.py`

Input: `data/raw/vehicles_raw_2025.csv` and the code guide.

This script is stricter than the collisions script. Before changing anything it checks:

- every code present in the data exists in the guide;
- every "unknown-like" code present in the data has an explicit decision in
  `EXTRA_MISSING_CODES` or `KEPT_ON_PURPOSE`;
- there are no exact duplicate rows;
- `(collision_index, vehicle_reference)` is unique and non-null.

It then replaces fake nulls, adds `<column>_label`, and verifies that every remaining
code has a label. Codes that sound unknown but carry information (for example
`vehicle_type` 97 and 98) are kept on purpose.

Output: `data/processed/vehicles_clean.parquet`, **183,948 rows × 55 columns**. No rows
are added or dropped.

### Casualties — `clean_casualties.py`

Input: `data/raw/casualties_raw_2025.csv`.

This is a script-style file: the cleaning runs when the file is executed. It applies the
casualty replacements recorded in `cleaning_log.md` (for example `casualty_imd_decile`,
`sex_of_casualty`, `age_of_casualty`, `casualty_type`, and the passenger fields).

Output: `data/processed/casualties_clean.parquet`, **127,883 rows × 23 columns**.

The casualties table is **not used for modelling**. Casualty records describe the
outcome of the crash and would leak severity. It is retained for EDA and for the
vehicles/people analysis.

## Stage 3 — Decoding (`src/02_decoding/`)

Each `decode_*.py`:

1. Ensures the matching clean parquet exists (runs the cleaning script if not).
2. Reads the clean parquet and the code guide.
3. Maps every coded field to a readable `<field>_label`.
4. Saves `data/decoded/<table>_decoded.csv`.

| Script | Output | Rows × columns |
|---|---|---:|
| `decode_collisions.py` | `data/decoded/collisions_decoded.csv` | 101,525 × 73 |
| `decode_vehicles.py` | `data/decoded/vehicles_decoded.csv` | 183,948 × 58 |
| `decode_casualties.py` | `data/decoded/casualties_decoded.csv` | 127,883 × 40 |

The decoded CSVs are for exploration and EDA. The modelling path reads the **clean
parquet** files directly, not the decoded CSVs.

## Stage 4 — EDA and column drops (`src/04_eda/`, `notebooks/04_eda/`)

The EDA decisions are recorded in [EDA_log.md](EDA_log.md). The main outputs are:

- a list of columns that are 100% null or overwhelmingly null (dropped);
- missingness patterns by table and severity;
- target and time patterns (Task 2);
- road and environment patterns (Task 3);
- vehicles and people patterns (Task 4);
- data-quality checks (Task 1).

`src/04_eda/drop_columns.py` applies the EDA drop list to the **decoded CSVs in place**.
It is an EDA helper, not part of the modelling path. Its backup code is commented out, so
running it overwrites `data/decoded/*.csv` without a backup. Prefer re-running the
decoding script if you need a fresh copy.

## Stage 5 — Feature engineering (`src/05_feature_selection_engineering/`)

`feature_engineering_module.py` builds the modelling table:

```python
X, y = build_modeling_table(collisions, vehicles, keep_datetime_for_split=True)
```

The function:

1. Adds time features from `datetime`: `hour`, `is_weekend`, `is_rush_hour`, `is_night`.
2. Adds environment features: `is_dark`, `is_dark_no_lights`, `is_high_speed`,
   `has_carriageway_hazard`.
3. Aggregates vehicles to one row per collision: `veh_count`, `veh_has_cycle`,
   `veh_has_motorcycle`, `veh_has_hgv`, `veh_has_bus`, `veh_has_escooter`,
   `veh_has_towing`.
4. Left-joins the vehicle aggregates onto collisions by `collision_index`.
5. Drops rows with a missing target.
6. Drops identifiers, target relatives, post-crash leakage, raw datetime strings,
   historic duplicates, redundant geography, and all `_label` columns.
7. Drops `veh_count` when it duplicates `number_of_vehicles`.

The final deployed model uses 31 report-time features selected during Optuna tuning
(`artifacts/all_features.json`): it drops `junction_control`, `special_conditions_at_site`,
and raw `carriageway_hazards`, and includes `veh_count`. The full feature list and the
leakage rationale are in [features_and_leakage.md](features_and_leakage.md) and
[modeling.md](modeling.md#features).

## Stage 6 - Split, CV, and preprocessing (`src/06_split_preprocess/`)

`split.py` provides a chronological split with no shuffling:

| Split | Cut-off | Rows | Severe share |
|---|---|---:|---:|
| Train | `datetime <= 2025-08-31 23:59:59` | 66,738 | 26.4% |
| Validation | `2025-09-01` to `2025-10-31 23:59:59` | 17,194 | 26.1% |
| Test | `datetime > 2025-10-31 23:59:59` | 17,593 | 25.7% |

The function asserts that the three date ranges do not overlap, then drops `datetime`
from the feature matrix.

The final model uses `blocked_month_cv` instead of a single validation block: it filters
the data to Jan-Oct 2025 (`datetime <= 2025-10-31 23:59:59`, `DEFAULT_VAL_END`) and
creates **5 folds**, each validating on a different 2-month block while training on the
other 8 months. The preprocessor is refit on each training fold only. After CV, the
pipeline is refit on all Jan-Oct rows and evaluated once on the held-out Nov-Dec test
months. `time_series_cv_split` remains in `split.py` for reference but is no longer used
by the modelling scripts.

`preprocess.py` provides two scikit-learn preprocessors:

- `linear_preprocessor(X)` — median imputation with missing indicators, standard
  scaling, and one-hot encoding (`min_frequency=0.01`, unknown categories ignored).
- `tree_preprocessor(X)` — ordinal encoding for trees, with unknown and missing
  categories mapped to `-1`.

Both preprocessors call `_resolve_columns(X)`, which raises a `ValueError` if any column
in `X` is not registered in `NUMERIC_COLS`, `BOOL_COLS`, or `CATEGORICAL_COLS`. This
guard exists because the previous silent-drop behaviour hid target-leakage columns.

## Invariants

Every stage should preserve these:

- `collision_index` is unique in collisions.
- `(collision_index, vehicle_reference)` is unique in vehicles.
- `(collision_index, casualty_reference)` is unique in casualties.
- All collision dates are in 2025.
- Raw values are never overwritten; fake nulls become `NaN` only in the clean tables.
- Cleaning performs no imputation, scaling, encoding, or resampling. Those happen after
  the split.
- The clean tables are parquet; the decoded tables are CSV; neither is committed to Git.

## Row-count ledger

| Table | Raw | After cleaning | After decoding | Notes |
|---|---:|---:|---:|---|
| Collisions | 101,525 | 101,525 | 101,525 | No duplicates dropped |
| Vehicles | 183,948 | 183,948 | 183,948 | No rows added or dropped |
| Casualties | 127,883 | 127,883 | 127,883 | Not used for modelling |
| Merged modelling table | — | 101,525 | — | Vehicles left-joined; target-missing rows dropped |
| Hotspot grid (0.01°) | — | 36,662 | — | Cells with ≥1 crash; 437 cells have ≥20 crashes |

## Stage 7 — Hotspot analysis (`notebooks/04_eda/eda_hotspots.ipynb`)

The hotspot notebook produces:

- `data/processed/hotspot_cells.parquet` — 36,662 grid cells with total/severe counts,
  severe rate, half-year persistence columns (`n_H1`, `n_H2`, `severe_H1`, `severe_H2`,
  `rate_H1`, `rate_H2`, `top_quintile_both_halves`), local authority, peak hour/weekday,
  and DBSCAN cluster label. **Not committed to Git** (gitignored under `data/processed/`).
- `data/processed/dbscan_hotspots.parquet` — 21 DBSCAN clusters with coordinates,
  authority names, and bounding-box sizes.
- `data/processed/maps/*.html` — Folium heatmap, choropleths (count and rate by local
  authority), and top-cell marker maps. These are large and not committed to Git.

The notebook downloads the DfT local-authority traffic file and the ONS Local Authority
District boundary GeoJSON to `data/raw/external/` (gitignored) on first run, then caches
them. These are not committed either.

The hotspot analysis is a separate deliverable from the severity model; its outputs are
intended for the dashboard/API phase.

## Commands

From the repository root, with the virtual environment active:

```bash
# 1. Download and normalise the raw files
python src/01_data_preparation/prepare_collisions.py
python src/01_data_preparation/prepare_vehicles.py
python src/01_data_preparation/prepare_casualties.py
python src/01_data_preparation/prepare_guide.py

# 2. Clean the tables
python src/03_cleaning/clean_collisions.py
python src/03_cleaning/clean_vehicles.py
python src/03_cleaning/clean_casualties.py

# 3. Decode (adds <column>_label; runs cleaning first if the parquet is missing)
python src/02_decoding/decode_collisions.py
python src/02_decoding/decode_vehicles.py
python src/02_decoding/decode_casualties.py

# 4. Train the final deployment model (blocked-month CV + held-out test)
python src/models_for_kaggle/04_xgboost.py
```

Then open the notebooks in this order:

1. `notebooks/02_exploration/` - first look at the tables
2. `notebooks/03_cleaning/` - cleaning walkthroughs
3. `notebooks/04_eda/eda_data_quality.ipynb` - data-quality EDA
4. `notebooks/04_eda/eda_hotspots.ipynb` - spatial hotspot analysis
5. `notebooks/06_split_preprocess/04_preprocess_check.ipynb` - split/preprocessor checks
6. `notebooks/07_modeling/01_base_line_modeling.ipynb` - baseline experiments
7. `src/09_xgboost_kaggle/xgboost_tuned_model.ipynb` - authoritative Optuna/XGBoost training run

## Known issues and pitfalls

- **Stale parquet.** The decode scripts skip cleaning when the parquet exists. If you
  change a cleaning rule, re-run the cleaning script or delete the parquet.
- **`drop_columns.py` mutates files in place** and has no active backup. Use it only if
  you can regenerate the decoded CSVs.
- **Column whitelist is strict.** A new feature must be added to `NUMERIC_COLS`,
  `BOOL_COLS`, or `CATEGORICAL_COLS`, or the preprocessor will raise.
- **Stale drop names.** `ALWAYS_DROP` can contain names that no longer exist.
  `unmatched_drop_names(df)` reports them; use it after schema changes.
- **`veh_count` is redundant.** It equals `number_of_vehicles`; `build_modeling_table`
  keeps one of them, while the final XGBoost script includes both (as used during Optuna
  tuning, 31 features total).
- **sin/cos hour features.** They were tested on the earlier baseline split and found not
  worth keeping; the two lines in `add_collision_features` are currently commented out. If
  you enable them, register `hour_sin` and `hour_cos` in `NUMERIC_COLS`. See
  [features_and_leakage.md](features_and_leakage.md#cyclical-hour-features-sin--cos).
- **Model artifacts are regenerated.** Run `python src/models_for_kaggle/04_xgboost.py`
  to refresh `models/xgboost_severity_pipeline.joblib` and
  `src/07_deployment/artifacts/xgboost_model.joblib`. `models/best_baseline_pipeline.joblib`
  is the legacy baseline fallback; generated experiment CSVs are git-ignored.
