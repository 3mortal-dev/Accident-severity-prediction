# Documentation

This directory is the written record of the Accident Severity Prediction project. It
explains what the project does, how the data moves from the raw STATS19 files to the
final model, how the model is evaluated, and who contributed what.

The code is the source of truth for behaviour. These documents are the source of truth
for **why** the code looks the way it does, and they link to the notebooks, commits,
pull requests, and issues that prove each decision.

## Start here

| If you want to… | Read |
|---|---|
| Understand the project in five minutes | [Project overview](project_overview.md) |
| Run the project from scratch | [Reproducibility](reproducibility.md) |
| Understand how the data is processed | [Data pipeline](data_pipeline.md) |
| See what the EDA found | [EDA summary](eda_summary.md) |
| Understand the features and leakage rules | [Features and leakage](features_and_leakage.md) |
| Understand the models and the split | [Modeling](modeling.md) |
| Understand the results and why accuracy is low | [Evaluation](evaluation.md), [Why accuracy is low](../WHY_ACCURACY_IS_LOW.md) |
| See who did what | [Contributions](contributions.md) |
| See what is done and what is next | [Roadmap](roadmap.md) |
| Hotspot findings (plain language) | [Hotspot findings](hotspots_findings.md) |

## Document map

| Document | Contents |
|---|---|
| [project_overview.md](project_overview.md) | Problem statement, dataset, target, scope, repository map, phase status |
| [data_pipeline.md](data_pipeline.md) | Download → clean → decode → EDA → feature engineering → split/preprocess, with row counts and invariants |
| [eda_summary.md](eda_summary.md) | Data-quality and missingness findings, target/time/road/vehicle findings, links to the full EDA log |
| [features_and_leakage.md](features_and_leakage.md) | Engineered features, drop rules, leakage audit, the strict column guard, the sin/cos experiment |
| [modeling.md](modeling.md) | Chronological split, blocked-month CV, preprocessors, Optuna-tuned XGBoost, F2 threshold selection, artifacts |
| [evaluation.md](evaluation.md) | Metric definitions, blocked-month CV and test results, threshold trade-off, reporting guidance, caveats |
| [contributions.md](contributions.md) | Evidence-based contribution record from commits, PRs, reviews, issues, and the cleaning/EDA logs |
| [reproducibility.md](reproducibility.md) | Environment, exact run order, regeneration of artifacts, known pitfalls |
| [roadmap.md](roadmap.md) | Completed phases, implemented-but-unchecked phases, open issues, remaining work |
| [hotspots_findings.md](hotspots_findings.md) | Plain-language summary of the nine persistent hotspots, exposure-adjusted rates, and DBSCAN comparison |

## Detailed records (kept in place)

These files already existed and remain the authoritative per-row records. The newer
documents link to them instead of copying them.

| File | Purpose |
|---|---|
| [cleaning_policy.md](cleaning_policy.md) | The rules every cleaning script must follow |
| [cleaning_log.md](cleaning_log.md) | One row per cleaning decision, with counts, owner, and PR reference |
| [EDA_log.md](EDA_log.md) | One row per EDA decision, with counts, owner, and PR reference |
| [leakage_audit_and_feature_selection.md](leakage_audit_and_feature_selection.md) | Column-by-column leakage audit and keep/drop decisions |
| [../WHY_ACCURACY_IS_LOW.md](../WHY_ACCURACY_IS_LOW.md) | Standalone explanation of the accuracy paradox and how to report the model |

## Key terms

| Term | Meaning in this project |
|---|---|
| **Severe** | A collision with severity code 1 (fatal) or 2 (serious) |
| **Slight** | A collision with severity code 3 |
| **Base rate** | The share of severe collisions in a dataset (about 26%) |
| **PR-AUC** | Area under the precision-recall curve; the primary ranking metric for the rare severe class |
| **ROC-AUC** | Area under the receiver-operating-characteristic curve; a secondary ranking metric |
| **Threshold** | The probability cut-off that turns a score into a severe/slight prediction |
| **Precision** | Of the collisions flagged severe, the share that really are severe |
| **Recall** | Of the truly severe collisions, the share that were flagged |
| **Leakage** | A feature that contains information about the target that would not be available at prediction time |
| **Chronological split** | Train on earlier months, validate on the next months, test on the latest months |
| **Blocked-month CV** | Five folds over Jan-Oct 2025; each fold holds out a different 2-month block and trains on the other 8 months |
| **F2 score** | Recall-weighted harmonic mean of precision and recall; used to choose the operating threshold |
| **Hotspot** | A spatial cell or area with a high concentration of collisions |

## Conventions used in these documents

- **Severe** means a collision with severity code 1 (fatal) or 2 (serious). Code 3
  (slight) is the negative class.
- **Accuracy** is never reported as the headline. PR-AUC and ROC-AUC are the ranking
  metrics; precision, recall, and F1 are reported at an explicit threshold; accuracy is
  shown only next to the majority-class baseline.
- **PR references** use the form `#17`. **Commit references** use the short hash, e.g.
  `41eee54`.
- **Dates** refer to the repository history, which begins in October 2026 and continues
  through December 2026.
- Paths are relative to the repository root unless stated otherwise.

## Keeping this documentation current

When you change a decision:

1. Update the relevant detailed record (`cleaning_log.md`, `EDA_log.md`, or the leakage
   audit) first.
2. Update the summary document that links to it.
3. If the change affects the model, regenerate the final model artifacts with
   `python src/models_for_kaggle/04_xgboost.py` and update [modeling.md](modeling.md)
   and [evaluation.md](evaluation.md).
4. If the change adds a contributor or a PR, add a row to
   [contributions.md](contributions.md).
