# EDA Summary

This is a map of the exploratory analysis, not a replacement for it. The authoritative
per-decision record is [EDA_log.md](EDA_log.md); the cleaning decisions are in
[cleaning_log.md](cleaning_log.md).

## What the EDA was for

The EDA had two jobs:

1. **Data quality** — decide which columns are too incomplete or too redundant to keep,
   and send any decision that changes the data back into the cleaning scripts.
2. **Signal** — understand the target, time patterns, road/environment patterns, and
   vehicle/people patterns before modelling.

The work was split into four tasks, each tracked by a GitHub issue and delivered by a
pull request:

| Task | Issue | Question | Delivered by |
|---|---|---|---|
| 1 | [#19](https://github.com/3mortal-dev/Accident-severity-prediction/issues/19) | Data quality and missingness | Abdelrahman Walid Elmarsafawy — PRs #27, #32, #35 |
| 2 | [#20](https://github.com/3mortal-dev/Accident-severity-prediction/issues/20) | Target and time patterns | Jana Mahmoud — PR #34 |
| 3 | [#21](https://github.com/3mortal-dev/Accident-severity-prediction/issues/21) | Road and environment | Abdelrhman — PR #30; output saved by Abdelrahman Walid Elmarsafawy — PR #36 |
| 4 | [#22](https://github.com/3mortal-dev/Accident-severity-prediction/issues/22) | Vehicles and people | Sara Mahmoud — PR #33 |
| — | [#23](https://github.com/3mortal-dev/Accident-severity-prediction/issues/23) | Hotspot analysis | **Done** — notebook committed, maps and exposure analysis complete |

## Task 1 — Data quality and missingness

The main finding is that **most missingness is structural, not random**:

- Some fields are 100% null in the 2025 extract, usually because the field does not
  apply to this release or its label column is empty. Examples: `speed_limit_label`,
  `local_authority_district(_label)`, `local_authority_highway_current_label`,
  `age_of_casualty_label`, `age_of_driver_label`, `engine_capacity_cc_label`,
  `generic_make_model_label`, and `age_of_vehicle`.
- The `*_historic` fields are largely superseded by the 2024/2025 unified columns and are
  often 85–99% null. Examples: `junction_detail_historic`,
  `pedestrian_crossing_physical_facilities_historic`,
  `special_conditions_at_site`, `carriageway_hazards_historic`,
  `vehicle_manoeuvre_historic`, and `vehicle_location_restricted_lane_historic`.
- Several useful fields are missing for a meaningful but explainable slice: driver IMD
  decile and distance banding (~22.6%, field introduced later), driver age (~15.4%),
  engine capacity (~24.4%, pedal cycles and EVs have no engine), and LSOA of driver
  (~25.6%, England and Wales only).
- Redundant label columns were dropped where the coded column already carried the
  information.

The notebook is `notebooks/04_eda/eda_data_quality.ipynb` (PRs #27 and #35). The detailed
counts and the exact drop/keep/flag decision for every column are in
[EDA_log.md](EDA_log.md). Any decision that changed the data was moved into
[cleaning_log.md](cleaning_log.md) and the cleaning scripts, so the clean tables remain
reproducible.

### What was dropped, at a glance

| Pattern | Examples | Decision |
|---|---|---|
| 100% null label or column | `speed_limit_label`, `local_authority_district`, `age_of_driver_label`, `generic_make_model_label` | Drop |
| 85–99% null historic field | `junction_detail_historic`, `carriageway_hazards_historic`, `special_conditions_at_site`, `vehicle_manoeuvre_historic` | Drop, or merge into the current field where it adds rows |
| Redundant label | `*_label` next to a coded column | Drop the label, keep the code |
| Structural missingness | `driver_imd_decile`, `driver_distance_banding`, `engine_capacity_cc`, `lsoa_of_driver` | Flag; keep as a category or impute after the split |
| Constant | `collision_year` (2025 only) | Drop after the join |
| High-cardinality / regional | `police_force`, `lsoa_of_accident_location`, `local_authority_*` | Drop in the leakage audit |

## Task 2 — Target and time patterns

The target analysis establishes the number that drives the whole evaluation:

- 1,453 fatal collisions (1.4%);
- 25,191 serious collisions (24.8%);
- 74,881 slight collisions (73.8%);
- **26.2% severe** after combining fatal and serious.

The time analysis looks at monthly volume, day-of-week, and hour-of-day patterns, and
checks that a chronological split is sensible. The scheme keeps time order: the final
model uses blocked-month cross-validation over the first ten months (five 2-month
validation blocks, each trained on the other eight months) and evaluates once on the
held-out last two months (Nov-Dec 2025), so the model is always evaluated on a later
period than it was trained on. See [modeling.md](modeling.md).

The notebook is `notebooks/04_eda/eda_time.ipynb` (PR #34). The derived time features are
documented in [features_and_leakage.md](features_and_leakage.md).

## Task 3 — Road and environment

This task ranks road and environment categories by their severe-collision rate: road
class, road type, speed limit, junction detail/control, pedestrian crossing, light
conditions, weather, road surface, special conditions, carriageway hazards, urban/rural
area, and trunk-road flag. The notebook is
`notebooks/04_eda/eda_road_environment.ipynb`. The output was saved in PR #36 after the
analysis in PR #30.

The modelling table keeps the categories that are known at report time and drops the
ones that are redundant or leaky. The exact keep/drop list is in
[leakage_audit_and_feature_selection.md](leakage_audit_and_feature_selection.md).

## Task 4 — Vehicles and people

This task examines vehicle types, manoeuvres, driver characteristics, and casualty
groups. Its main modelling consequence is the vehicle aggregation: vehicles are reduced
to one row per collision with presence flags for cycles, motorcycles, HGVs, buses,
e-scooters, and towing. The casualty table is analysed here but **not used for
modelling**, because casualty records are post-outcome and leak severity.

The notebook is `notebooks/04_eda/eda_vehicles_people.ipynb` (PR #33). The aggregation
code is in `src/05_feature_selection_engineering/feature_engineering_module.py`; the
features are listed in [features_and_leakage.md](features_and_leakage.md).

## Hotspot analysis (complete)

The hotspot work is tracked by issue #23 and delivered in
`notebooks/04_eda/eda_hotspots.ipynb`. The key outputs are:

- `data/processed/hotspot_cells.parquet` — 36,662 grid cells (0.01° squares) with
  columns `lat_bin`, `lon_bin`, `total_crashes`, `severe_crashes`, `h1_severe`,
  `h2_severe`, `urban_rural`, `local_authority`, `peak_hour`, `peak_weekday`,
  `severe_rate`, plus persistence columns `n_H1`, `n_H2`, `severe_H1`,
  `severe_H2`, `rate_H1`, `rate_H2`, and `top_quintile_both_halves`.
- 437 cells have at least 20 crashes; these are the reporting set for rates.
- Persistence: 320 cells have ≥10 crashes in each half-year. Spearman correlation
  of severe count across halves is +0.353; total crashes +0.629. 25 cells are
  top-20% on severe count in both halves (chance ≈ 12.8); 18 are top-20% on rate.
- DBSCAN (haversine, 300 m, 10 samples) yields 21 clusters covering 1.3% of
  severe crashes; the five largest hold 138 severe crashes. Adjusted Rand index
  vs the grid is 0.67.
- Nine named hotspots survive the persistence check:

| Area | Severe | Total | Rate | Notes |
|---|---:|---:|---:|---|
| Central Westminster | 115 | 464 | 24.8% | Largest; volume hotspot (rate slightly below national 26.2%) |
| Hackney | 47 | 198 | 23.7% | Night-time economy corridor, high weekend share |
| Southwark | 44 | 158 | 27.8% | Arterial-plus-junction pattern, steady across halves |
| City of London | 43 | 128 | 33.6% | Highest rate; morning peak at Aldgate, evening at Bank |
| Kensington & Chelsea | 29 | 102 | 28.4% | A3220 corridor, above-national severity |
| Wandsworth | 28 | 117 | 23.9% | Most perfectly persistent pair (14/14 split) |
| Haringey | 26 | 115 | 22.6% | Persistent in count, unremarkable severity |
| Hammersmith & Fulham | 16 | 56 | 28.6% | Small numbers; single cell on the gyratory |
| Liverpool city centre | 16 | 58 | 27.6% | Only non-London survivor; weekend/night economy signature |

- Exposure-adjusted rates (DfT 2025 local-authority traffic): GB 77 severe per
  billion vehicle-km; City of London 926, Westminster 559, Hackney 494. Log-log
  elasticity 0.74. Force-standardised reranking leaves the top 12 unchanged
  (ρ = 0.91).

The hotspot artefact is not used by the severity model. It is a separate deliverable for
the dashboard/API phase. The map files (Folium HTML) are generated by the notebook but
not committed to Git.

## How EDA decisions flow into the model

```text
EDA finding
   │
   ├─ changes a value or creates a target ──► cleaning script + cleaning_log.md
   ├─ drops or flags a column ──────────────► EDA_log.md + leakage audit
   └─ suggests a feature ───────────────────► feature_engineering_module.py
```

The modelling table only contains columns that survived this filter. The preprocessor
then refuses to run if a column is neither registered nor deliberately dropped. See
[features_and_leakage.md](features_and_leakage.md).
