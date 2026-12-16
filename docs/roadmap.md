# Roadmap

This document separates what is **done**, what is **implemented but not checked off in
the original plan**, and what is **still open**. It reflects the repository on
16 December 2026.

## Phase status

| Phase | Description | Status | Notes |
|---|---|---|---|
| 01 | Data understanding and joining | **Done** | Three tables and the guide explored; issue #5; PR #1 |
| 02 | Cleaning | **Done** | Collisions #13/#17, vehicles #14/#18/#31, casualties #15/#10/#24 |
| 03 | EDA and visualisation | **Done for Tasks 1-4** | Issues #19-#22; PRs #27, #30, #32-#36 |
| 04 | Feature design and column selection | **Done** | Leakage audit, feature module, strict column guard |
| 05 | Split and preprocessing | **Implemented** | `split.py` (chronological split + blocked-month CV), `preprocess.py`, sanity notebook |
| 06 | Baseline models | **Implemented** | Dummy, LogReg, RF, XGBoost, LightGBM baseline comparison |
| 07 | Advanced modelling | **Done** | Optuna hyperparameter tuning (Trial 24), 31 features, 5-fold blocked-month CV, F2-selected threshold, final XGBoost pipeline |
| 08 | Hotspot analysis | **Done** | Notebook committed; nine persistent hotspots named; exposure-adjusted rates; DBSCAN comparison |
| 09 | Dashboard and API | **Implemented** | Streamlit app in `src/07_deployment/` (risk checker, batch scoring, model performance, data insights) |
| 10 | MLOps and deployment | **Partial** | Reproducible training script `src/models_for_kaggle/04_xgboost.py`, saved deployment artifact; no automated model tests or model versioning |
| 11 | Report and documentation | **In progress** | This documentation suite and presentation deck |

The Obsidian phase outline still shows phases 05, 06, and 07 unchecked. The code and
notebooks exist, so the outline is behind the repository. Update it when the team next
reviews the plan.

## What is complete

- Raw data download and column-name standardisation.
- Cleaning scripts and per-decision logs for all three tables.
- EDA Tasks 1-4, each delivered through a PR.
- Leakage audit and feature engineering.
- Chronological split with non-overlap assertions and 5-fold blocked-month CV.
- Linear and tree preprocessors with a strict column guard and category-code
  normalisation.
- Baseline experiments across five model families.
- Optuna hyperparameter tuning and the final 31-feature XGBoost model.
- Final held-out evaluation with PR-AUC, ROC-AUC, F2-selected threshold trade-off,
  confusion matrix, and saved deployment artifacts.
- Streamlit deployment app for single-record scoring, batch scoring, and performance
  review.
- Documentation of the accuracy paradox and the correct reporting frame.
- This documentation suite.

## Open issues

| Issue | Title | Why it is still open | Suggested next step |
|---|---|---|---|
| [#11](https://github.com/3mortal-dev/Accident-severity-prediction/issues/11) | Show old and new shapes in the scripts | PR #12 (which added this) was closed without merging; later scripts print shapes themselves | Close the issue, or add a small shared helper that prints before/after shapes |
| [#16](https://github.com/3mortal-dev/Accident-severity-prediction/issues/16) | Aggregate and merge | The modelling table left-joins vehicle aggregates, but there is no single reusable "aggregate all three tables" step | Decide whether casualties should be aggregated for EDA only; document the decision |
| [#23](https://github.com/3mortal-dev/Accident-severity-prediction/issues/23) | Hotspot analysis | **Completed** - notebook committed with persistence, DBSCAN, exposure, and named hotspots | Close the issue; the notebook, grid artefact, and findings are in the repo |

## Immediate next steps

### 1. Keep the final model reproducible

- Re-run `src/models_for_kaggle/04_xgboost.py` on a clean environment and confirm the
  CV/test numbers in [evaluation.md](evaluation.md).
- Keep `models/xgboost_severity_pipeline.joblib` and
  `src/07_deployment/artifacts/xgboost_model.joblib` in sync with the script; both are
  generated artifacts.
- Decide whether to keep the legacy `models/best_baseline_pipeline.joblib` or move it
  out of the main branch once the fallback is no longer needed.

### 2. MLOps and testing (phase 10)

- Add a CI test workflow. The current workflows only label PRs and summarize issues.
- Add smoke tests for feature building, preprocessing, artifact loading, and app
  scoring.
- Add a reproducible training command wrapper and artifact versioning.

### 3. Modelling improvements

- Consider probability calibration (isotonic or Platt) if probabilities will be used as
  risk estimates, not just rankings.
- Try additional feature interactions or model families using the same blocked-month CV
  contract.
- Keep the held-out Nov-Dec test untouched until a final comparison.

### 4. Dashboard and API (phase 09 follow-up)

- The Streamlit app exists; decide whether a separate serving API is needed.
- Add the hotspot map view to the app if required.
- Polish deployment documentation for the target hosting environment.

### 5. Report and documentation (phase 11)

- Keep this suite current as the model changes.
- Finish the final report and presentation.
- Make sure every reported number is traceable to a notebook, CSV, JSON, or artifact.

## Technical debt and risks

| Item | Risk | Recommendation |
|---|---|---|
| Model scripts load decoded CSVs; `preprocess.py` has its own feature contract | Feature drift between `04_xgboost.py` and `feature_engineering_module.py` | Keep the shared `feature_columns` contract and add a regression test |
| `src/04_eda/drop_columns.py` edits decoded CSVs in place | Re-running it is destructive; backups are commented out | Make it write to a new path or re-enable backups |
| `clean_casualties.py` is script-style | It runs on import and is harder to test | Refactor into functions like the collisions/vehicles scripts |
| Decode scripts auto-run cleaning only when parquet is missing | A changed cleaning rule can leave stale data | Document the rebuild step; consider a `--force` flag |
| `ALWAYS_DROP` can contain stale names | Leakage columns can silently survive if the schema changes | Call `unmatched_drop_names(df)` and fail on non-empty output |
| No probability calibration | Probabilities are ranks, not calibrated risks | Calibrate before using thresholds as risk statements |
| No automated tests | Regressions are caught only by running scripts/notebooks | Add unit tests for cleaning, features, and model smoke checks |
| Agent-session commits in history | Commit counts are noisy | Keep excluding them from contribution counts, as [contributions.md](contributions.md) does |

## Definition of done for the next milestone

A reviewer should be able to:

1. Clone the repository and install the environment from `requirements.txt` and
   `requirements-ml.txt`.
2. Run the data scripts and reproduce the row counts in
   [data_pipeline.md](data_pipeline.md).
3. Run `src/models_for_kaggle/04_xgboost.py` and reproduce the CV/test metrics in
   [evaluation.md](evaluation.md).
4. Load `models/xgboost_severity_pipeline.joblib` and score a small batch of rows or
   launch the Streamlit app.
5. Read [contributions.md](contributions.md) and trace each area to a PR or commit.
