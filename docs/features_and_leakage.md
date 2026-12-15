# Features and Leakage

This document explains what goes into the model, what is deliberately kept out, and why.
The column-by-column audit is
[leakage_audit_and_feature_selection.md](leakage_audit_and_feature_selection.md). The
code that implements it is
`src/05_feature_selection_engineering/feature_engineering_module.py` and
`src/06_split_preprocess/preprocess.py`.

## The modelling table

```python
from feature_engineering_module import build_modeling_table

X, y = build_modeling_table(collisions, vehicles, keep_datetime_for_split=True)
```

- One row per collision.
- `y` is the binary `severe` target.
- `X` has **33 feature columns** after dropping `veh_count` (which duplicates
  `number_of_vehicles`) and after removing every identifier, target relative, leakage
  column, and `_label` column.
- `datetime` is retained only long enough to split the data, then dropped.

**Final model feature set (31):** the deployed Optuna-tuned XGBoost in
`src/models_for_kaggle/04_xgboost.py` uses the 31 features selected during tuning
(`artifacts/all_features.json`). It starts from the same report-time fields: it retains
`veh_count` from the vehicle aggregation, excludes `junction_control`,
`special_conditions_at_site`, and the raw categorical `carriageway_hazards` (it keeps the
boolean `has_carriageway_hazard` instead), and therefore has 6 numeric, 13 boolean, and
12 categorical inputs. The full list is documented in [modeling.md](modeling.md#features).

## Feature groups

### Numeric (6 used by the final model)

| Feature | Meaning | Why it is kept |
|---|---|---|
| `latitude`, `longitude` | Collision location | Spatial risk varies systematically |
| `speed_limit` | Posted speed limit | Strong proxy for impact energy |
| `hour` | Hour of day (0-23) | Time-of-day risk |
| `number_of_vehicles` | Vehicles involved | Crash scale |
| `veh_count` | Vehicle rows aggregated per collision | Vehicle-attendance count; included in the final 31-feature model |

`build_modeling_table` drops `veh_count` because it duplicates `number_of_vehicles` in
the modelling table. The final XGBoost script builds its own feature matrix from the
decoded CSVs and keeps both columns, as used during Optuna tuning.

### Boolean indicators (13)

| Feature | Definition |
|---|---|
| `is_weekend` | `day_of_week` in {1, 7} (Sunday, Saturday) |
| `is_rush_hour` | Hour in {7, 8, 9, 16, 17, 18} and not weekend |
| `is_night` | Hour in {22, 23, 0, 1, 2, 3, 4, 5} |
| `is_dark` | `light_conditions` in {4, 5, 6, 7} |
| `is_dark_no_lights` | `light_conditions` in {5, 6} |
| `is_high_speed` | `speed_limit >= 60` |
| `has_carriageway_hazard` | `carriageway_hazards` is not null |
| `veh_has_cycle` | Any pedal cycle (`vehicle_type` 1) |
| `veh_has_motorcycle` | Any motorcycle (`vehicle_type` 2, 3, 4, 5, 23, 97) |
| `veh_has_hgv` | Any HGV (`vehicle_type` 20, 21, 98) |
| `veh_has_bus` | Any bus/coach (`vehicle_type` 10, 11) |
| `veh_has_escooter` | Any e-scooter (`escooter_flag == 1`) |
| `veh_has_towing` | Any towing/articulation (`towing_and_articulation` 1–5) |

### Categorical (12 used by the final model)

The modelling table contains 15 categorical columns. The final 31-feature model keeps
these 12 as codes and drops `junction_control`, `special_conditions_at_site`, and raw
`carriageway_hazards` (replaced by the boolean `has_carriageway_hazard`):

```text
day_of_week, first_road_class, second_road_class, road_type,
junction_detail, pedestrian_crossing,
light_conditions, weather_conditions, road_surface_conditions,
urban_or_rural_area, trunk_road_flag, local_authority_highway_current
```

The linear preprocessor one-hot encodes them (`min_frequency=0.01`,
`handle_unknown="ignore"`). The tree preprocessor ordinal-encodes them with unknown and
missing values mapped to `-1`; `preprocess.py` normalises category codes to integer-like
strings (`3.0` → `"3"`) so deployment inputs match training categories.

## What is deliberately excluded

### 1. Identifiers

`collision_index`, `collision_ref_no`, `collision_year`.

They identify rows or are constant. They cannot generalise to new collisions.

### 2. The target and every target relative

```text
severe
collision_severity
enhanced_severity_collision
collision_injury_based
collision_adjusted_severity_serious
collision_adjusted_severity_slight
```

Every one of these is derived from the severity outcome. Keeping any of them would make
the model look excellent and be useless. This was a real bug at one point: stale names in
`ALWAYS_DROP` left severity-derived columns in `X`. The list is now corrected, and
`unmatched_drop_names(df)` reports names that no longer match the schema.

> The audit document uses conceptual names such as `enhanced_collision_severity` and
> `did_police_officer_attend_scene_of_collision`. The code above uses the actual 2025
> column names and is authoritative.

### 3. Post-crash leakage

| Column | Why it leaks |
|---|---|
| `number_of_casualties` | Counts the outcome; strong proxy for severity |
| `did_police_officer_attend_scene_of_accident` | Attendance is correlated with seriousness |
| The entire casualties table | Every row describes an outcome of the crash |

The casualties table is excluded from modelling entirely. Vehicle-level post-crash
fields such as `skidding_and_overturning`, `hit_object_*`,
`vehicle_leaving_carriageway`, and `first_point_of_impact` are not used either: the
vehicle aggregation only keeps presence/type flags, so those columns never enter `X`.

### 4. Raw datetime strings

`date` and `time` are dropped after `datetime` is built. `datetime` is used for the
chronological split and then dropped.

### 5. Historic duplicates

```text
junction_detail_historic
pedestrian_crossing_human_control_historic
pedestrian_crossing_physical_facilities_historic
carriageway_hazards_historic
```

These are superseded by the 2024/2025 unified columns and are mostly null. Some were
merged into the current field during EDA before being dropped.

### 6. Redundant geography and road identifiers

```text
location_easting_osgr, location_northing_osgr
first_road_number, second_road_number
local_authority_district, local_authority_ons_district
local_authority_highway
lsoa_of_accident_location
```

They duplicate latitude/longitude or add high-cardinality noise. `police_force` is also
dropped: it has high cardinality and can act as a regional reporting shortcut.

### 7. Label columns

Every `<column>_label` column is dropped automatically. Labels are a 1:1 duplicate of the
coded column and would add redundant cardinality.

## The strict column guard

`preprocess._resolve_columns(X)` does three things:

1. Intersects the column whitelists with the columns actually present.
2. Computes the set of known columns.
3. Raises `ValueError` if any column in `X` is not known.

This replaces the old behaviour of silently dropping unknown columns. The silent drop was
dangerous: it hid target-leakage columns instead of failing. If you add a feature, you
must register it:

```python
NUMERIC_COLS.append("your_feature")
# or BOOL_COLS / CATEGORICAL_COLS, depending on its type
```

## Cyclical hour features (sin / cos)

Cyclical encoding represents hour as a point on a circle:

```python
hour_sin = sin(2π · hour / 24)
hour_cos = cos(2π · hour / 24)
```

They were tested on the earlier baseline chronological split (before the final
Optuna-tuned blocked-month CV model), with and without them. The effect was negligible:

| Model | Split | PR-AUC without | PR-AUC with | ROC-AUC without | ROC-AUC with |
|---|---|---|---:|---:|---:|---:|
| XGBoost (baseline) | Validation | 0.4292 | 0.4290 | 0.6821 | 0.6818 |
| XGBoost (baseline) | Test | 0.4020 | 0.4011 | 0.6687 | 0.6687 |
| Logistic Regression | Validation | 0.4048 | 0.4054 | 0.6581 | 0.6581 |
| Logistic Regression | Test | 0.3683 | 0.3685 | 0.6380 | 0.6381 |

Why the gain is negligible:

- Trees can already split `hour` at any value; the only thing sin/cos adds is the
  23 → 0 wrap-around, which costs one extra split.
- `is_night`, `is_rush_hour`, and `is_dark` already encode the meaningful time-of-day
  structure.
- Hour is not a dominant feature in this dataset.

The two lines in `add_collision_features` are currently **commented out**. If you enable
them, you must also add `hour_sin` and `hour_cos` to `NUMERIC_COLS`; otherwise the strict
guard raises `ValueError: Unhandled feature columns ... ['hour_sin', 'hour_cos']`.

## Feature importance

The baseline notebook computes permutation importance on the validation set
(`scoring="average_precision"`, up to 8,000 rows, 5 repeats). The result is displayed but
not persisted to a file. The final 31-feature XGBoost model is documented in
[modeling.md](modeling.md) and `artifacts/all_features.json`; if importance is needed
for the report, compute it on the final deployment pipeline and save the table.

## Rules for changing features

1. Add the feature in `feature_engineering_module.py` and/or `FEATURE_COLUMNS` in
   `src/models_for_kaggle/04_xgboost.py`, depending on which modeling path uses it.
2. Decide its type and register it in `preprocess.py`.
3. If it is derived from the target or from post-crash information, **do not add it**.
4. Re-run the final model script (`python src/models_for_kaggle/04_xgboost.py`) and update
   [modeling.md](modeling.md) and [evaluation.md](evaluation.md).
5. Regenerate the deployment artifacts and any generated analysis outputs that depend on
   metrics (`artifacts/xgboost_*`, `models/xgboost_severity_pipeline.joblib`,
   `src/07_deployment/artifacts/xgboost_model.joblib`).
