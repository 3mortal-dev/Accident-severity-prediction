# Cleaning Policy

**Scope:** collisions, vehicles, and casualties tables, **2025 data only** (final release).  
**Last updated:** 22 Nov - 2026

## What cleaning is (and is not)

Cleaning fixes things that are **always wrong**: fake nulls, unparsed dates, duplicated rows.
Things that **might** be wrong (outliers, odd coordinates, inconsistent values) are investigated in the EDA data-quality section, not here.

## Rules

| #   | Rule                                                                                                                                                                                                                                                                                                                                                                               |
| --- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | **Fake nulls become `np.nan`.** Any code that means "we don't know the value" is a fake null: `-1` ("data missing or out of range") everywhere, plus codes like `99` in `speed_limit` ("unknown"). Decide per column from the data guide and record it in one `MISSING_CODES` dictionary (column to list of codes).                                                                |
| 2   | **Real answers stay.** "Other" and "Not applicable" are real values, not missing data. In numeric columns (`speed_limit`, ages) an "unknown" code is always a fake null, because it would otherwise be read as a number. In categorical columns, "unknown" that just means "not recorded" can also become `NaN`. Never run a blanket `replace(99, np.nan)` across the whole table. |
| 3   | **Keep the original code columns** (with `NaN` where missing) next to the `_label` columns. Raw files in `data/raw/` are never edited.                                                                                                                                                                                                                                             |
| 4   | **Dates:** build one datetime column from `date` and `time`. Count values that fail to parse and leave them as `NaT`. Do not drop them.                                                                                                                                                                                                                                            |
| 5   | **Keys:** `collision_index` is unique in collisions. Vehicles are unique on (`collision_index`, `vehicle_reference`), casualties on (`collision_index`, `casualty_reference`). Exact duplicate rows are dropped and logged. A duplicate key with different values is NOT dropped automatically: report it to the team.                                                             |
| 6   | **Orphans:** vehicle or casualty rows whose `collision_index` is not in collisions are counted and logged.                                                                                                                                                                                                                                                                         |
| 7   | **Aggregate, then merge.** Reduce vehicles and casualties to one row per crash (`veh_` and `cas_` prefixes), then left join onto collisions. Row count must equal the number of unique crashes.                                                                                                                                                                                    |
| 8   | **No statistics in cleaning.** No mean/median imputation, scaling, encoding, or resampling. Those happen after the date split in the modeling phase.                                                                                                                                                                                                                               |
| 9   | **Everything is a script** in `src/03_cleaning/`. Every replacement is logged with the number of values changed.                                                                                                                                                                                                                                                                     |
>[!note]
> An Orphan row is a (vehicle/casualty) row with no corresponding collision 
> 
> صف (مركبة/مصاب) يتيم، ملهوش حادثة مقابلة ف جدول الحوادث

## 2025 only: what it means for cleaning

- Check that every `date` falls in 2025 and log any that do not.
- Keep a proper datetime column. The train/validation/test split will be done **by date within 2025** in Phase 5.

## Conventions

- `snake_case` column names. Code: `<column>`. Label: `<column>_label`. Aggregates: `veh_`, `cas_`.
- Decoded tables are saved as **CSV** in `data/decoded/<table>_decoded.csv`; clean tables are saved as **parquet** in `data/processed/<table>_clean.parquet` (not committed to Git).

>[!note] CSV Files vs Parquet Files
>[csv, pickle, parquet](https://youtu.be/u4rsA5ZiTls)
> [if you want to see how parquet format is working](https://www.youtube.com/watch?v=wM3EcyekZm4&t=136s&pp=ygUOcGFycXVldCB2cyBjc3Y%3D)

- Changing a rule after cleaning starts needs a GitHub issue, team agreement, a log entry, and a re-run of the build script.

## Moved to the EDA data-quality section

Impossible values (ages, speed limits), coordinate validation, missingness by month and severity, cross-table consistency checks, rare-category grouping, `_missing` flags, and outlier decisions. Decisions that change the data go back into the cleaning script so the table stays reproducible.