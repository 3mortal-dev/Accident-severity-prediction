# Roadmap

This document separates what is **done**, what is **implemented but not checked off in
the original plan**, and what is **still open**. It reflects the repository on
12 December 2026.

## Phase status

| Phase | Description | Status | Notes |
|---|---|---|---|
| 01 | Data understanding and joining | **Done** | Three tables and the guide explored; issue #5; PR #1 |
| 02 | Cleaning | **Done** | Collisions #13/#17, vehicles #14/#18/#31, casualties #15/#10/#24 |
| 03 | EDA and visualisation | **Done for Tasks 1–4** | Issues #19–#22; PRs #27, #30, #32–#36 |
| 04 | Feature design and column selection | **Done** | Leakage audit, feature module, strict column guard |
| 05 | Split and preprocessing | **Implemented** | `split.py`, `preprocess.py`, sanity notebook. Not checked off in the Obsidian outline yet. |
| 06 | Baseline models | **Implemented** | Dummy, LogReg, RF, XGBoost, LightGBM; validation comparison and final test evaluation |
| 07 | Advanced modelling | **Not started** | Only baseline families so far |
| 08 | Hotspot analysis | **Done** | Notebook committed; nine persistent hotspots named; exposure-adjusted rates; DBSCAN comparison |
| 09 | Dashboard and API | **Not started** | — |
| 10 | MLOps and deployment | **Not started** | — |
| 11 | Report and documentation | **In progress** | This documentation suite |

The Obsidian phase outline still shows phases 05 and 06 unchecked. The code and
notebooks exist, so the outline is behind the repository. Update it when the team next
reviews the plan.

## What is complete

- Raw data download and column-name standardisation.
- Cleaning scripts and per-decision logs for all three tables.
- EDA Tasks 1–4, each delivered through a PR.
- Leakage audit and feature engineering.
- Chronological split with non-overlap assertions.
- Linear and tree preprocessors with a strict column guard.
- Baseline experiments across five model families.
- Final test evaluation with PR-AUC, ROC-AUC, threshold trade-off, confusion matrix, and
  saved artifacts.
- Documentation of the accuracy paradox and the correct reporting frame.
- This documentation suite.

## Open issues

| Issue | Title | Why it is still open | Suggested next step |
|---|---|---|---|
| [#11](https://github.com/3mortal-dev/Accident-severity-prediction/issues/11) | Show old and new shapes in the scripts | PR #12 (which added this) was closed without merging; later scripts print shapes themselves | Close the issue, or add a small shared helper that prints before/after shapes |
| [#16](https://github.com/3mortal-dev/Accident-severity-prediction/issues/16) | Aggregate and merge | The modelling table left-joins vehicle aggregates, but there is no single reusable "aggregate all three tables" step | Decide whether casualties should be aggregated for EDA only; document the decision |
| [#23](https://github.com/3mortal-dev/Accident-severity-prediction/issues/23) | Hotspot analysis | **Completed** — notebook committed with persistence, DBSCAN, exposure, and named hotspots | Close the issue; the notebook, grid artefact, and findings are in the repo |

## Immediate next steps

### 1. Close the loop on the current model

- Re-run `notebooks/07_modeling/01_base_line_modeling.ipynb` on a clean environment and
  confirm the validation/test numbers in [modeling.md](modeling.md).
- Decide whether to keep `models/best_baseline_pipeline.joblib` in Git or move it to a
  release artifact. It is currently tracked.
- Add `xgboost`, `lightgbm`, and `imbalanced-learn` to `requirements.txt` (see the
  dependency gap in [reproducibility.md](reproducibility.md#known-dependency-gap)).

### 2. Advanced modelling (phase 07)

- Hyperparameter search for XGBoost and LightGBM on the validation months only.
- Try additional families or feature interactions.
- Consider probability calibration (isotonic or Platt) if the probabilities will be used
  as risk estimates, not just rankings.
- Keep the chronological test set untouched until the final comparison.

### 3. Hotspot analysis (phase 08)

**Completed** — the notebook is committed, the grid artefact has persistence columns, DBSCAN
comparison, exposure-adjusted rates, and nine named hotspots with plain-language descriptions.
The remaining open item is publishing the Folium map HTML files if the dashboard phase needs
them.

### 4. Dashboard and API (phase 09)

- Decide on the serving contract: input features, output probability, threshold, and
  explanation.
- Build a small API around `models/best_baseline_pipeline.joblib`.
- Build the hotspot map view.

### 5. MLOps and deployment (phase 10)

- Add a reproducible training command (not only a notebook).
- Add a test workflow to CI. The current workflows only label PRs and summarize issues.
- Add data validation and model versioning.

### 6. Report and documentation (phase 11)

- Keep this suite current as the model changes.
- Add the final report and presentation.
- Make sure every reported number is traceable to a notebook, CSV, or commit.

## Technical debt and risks

| Item | Risk | Recommendation |
|---|---|---|
| `requirements.txt` omits xgboost, lightgbm, imbalanced-learn | A fresh environment cannot run the modelling notebook | Add pinned versions |
| `src/04_eda/drop_columns.py` edits decoded CSVs in place | Re-running it is destructive; backups are commented out | Make it write to a new path or re-enable backups |
| `clean_casualties.py` is script-style | It runs on import and is harder to test | Refactor into functions like the collisions/vehicles scripts |
| Decode scripts auto-run cleaning only when parquet is missing | A changed cleaning rule can leave stale data | Document the rebuild step; consider a `--force` flag |
| `ALWAYS_DROP` can contain stale names | Leakage columns can silently survive if the schema changes | Call `unmatched_drop_names(df)` in the notebook and fail on non-empty output |
| Single chronological holdout | One estimate, no uncertainty band | Add rolling-origin validation later |
| No probability calibration | Probabilities are ranks, not calibrated risks | Calibrate before using thresholds as risk statements |
| No automated tests | Regressions are caught only by running notebooks | Add unit tests for cleaning and feature building |
| Agent-session commits in history | Commit counts are noisy | Keep excluding them from contribution counts, as [contributions.md](contributions.md) does |

## Definition of done for the next milestone

A reviewer should be able to:

1. Clone the repository and install the environment from `requirements.txt`.
2. Run the data scripts and reproduce the row counts in
   [data_pipeline.md](data_pipeline.md).
3. Run the modelling notebook and reproduce the validation/test metrics in
   [evaluation.md](evaluation.md).
4. Load `models/best_baseline_pipeline.joblib` and score a small batch of rows.
5. Read [contributions.md](contributions.md) and trace each area to a PR or commit.
