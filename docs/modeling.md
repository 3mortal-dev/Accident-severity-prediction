# Modeling

This document describes the final model, the blocked-month cross-validation scheme,
the chronological split, the preprocessing pipelines, and the saved artifacts. The
results and how to report them are in [evaluation.md](evaluation.md).

## Data splits and validation

`src/06_split_preprocess/split.py` never shuffles rows.

### Chronological holdout

`split_by_date` keeps time order:

| Split | Period | Rows | Severe share |
|---|---|---:|---:|
| Train | 1 Jan - 31 Aug 2025 | 66,738 | 26.4% |
| Validation | 1 Sep - 31 Oct 2025 | 17,194 | 26.1% |
| Test | 1 Nov - 31 Dec 2025 | 17,593 | 25.7% |

The function asserts that the last training date is before the first validation date,
and the last validation date is before the first test date. `datetime` is then dropped
from the feature matrix.

The chronological order matters for two reasons:

1. It matches the real use case: score a future collision with a model trained on the
   past.
2. A random split would let the model see near-duplicate road segments and time periods
   in both train and test, inflating the scores.

### Blocked-month cross-validation (final model)

The final XGBoost model is validated with `blocked_month_cv` over the first **10
months (Jan-Oct 2025)**. It produces **5 folds**; each fold validates on a different
2-month block and trains on the other 8 months:

| Fold | Train months | Validate months |
|---|---|---|
| 1 | Mar-Oct | Jan-Feb |
| 2 | Jan-Feb, May-Oct | Mar-Apr |
| 3 | Jan-Apr, Jul-Oct | May-Jun |
| 4 | Jan-Jun, Sep-Oct | Jul-Aug |
| 5 | Jan-Aug | Sep-Oct |

The held-out test months (Nov-Dec) are filtered out with `DEFAULT_VAL_END`
(`2025-10-31 23:59:59`) before calling `blocked_month_cv`, so they are never used for
cross-validation. The preprocessor is **refit on each training fold only**, which
prevents scaler or encoder statistics from leaking into validation folds.

`time_series_cv_split` remains in `split.py` for reference but is no longer imported or
used by the modelling scripts.

After CV, the final pipeline is refit on all Jan-Oct rows and evaluated **once** on
the held-out Nov-Dec test months.

## Preprocessing

Two scikit-learn `ColumnTransformer`s live in `src/06_split_preprocess/preprocess.py`.

### Linear preprocessor

For Logistic Regression baseline experiments:

- numeric: median imputation with missing indicators, then `StandardScaler`;
- boolean: most-frequent imputation;
- categorical: string conversion, constant `"missing"` imputation, one-hot encoding
  with `handle_unknown="ignore"` and `min_frequency=0.01`.

### Tree preprocessor

For XGBoost, LightGBM, and Random Forest:

- numeric and boolean: cast to `float64`;
- categorical: ordinal encoding with unknown and missing values mapped to `-1`; category
  codes are normalised to integer-like strings (`3.0` → `"3"`) so app inputs match the
  categories seen during training.

Trees can handle `NaN` natively, so the tree preprocessor does not impute. The SMOTE
variants in the baseline notebook add a median imputer before SMOTE because SMOTE
requires zero missing values.

Both preprocessors call `_resolve_columns(X)` and raise if any column is unregistered.
See [features_and_leakage.md](features_and_leakage.md#the-strict-column-guard).

## Features

The final deployment model uses **31 report-time features** — the same 31 used during
Optuna tuning (`artifacts/all_features.json`, `FEATURE_COLUMNS` in
`src/models_for_kaggle/04_xgboost.py`):

- **6 numeric:** `longitude`, `latitude`, `number_of_vehicles`, `speed_limit`, `hour`,
  `veh_count`
- **13 boolean:** `is_weekend`, `is_rush_hour`, `is_night`, `is_dark`,
  `is_dark_no_lights`, `is_high_speed`, `has_carriageway_hazard`, `veh_has_cycle`,
  `veh_has_motorcycle`, `veh_has_hgv`, `veh_has_bus`, `veh_has_escooter`,
  `veh_has_towing`
- **12 categorical:** `day_of_week`, `local_authority_highway_current`,
  `first_road_class`, `road_type`, `junction_detail`, `second_road_class`,
  `pedestrian_crossing`, `light_conditions`, `weather_conditions`,
  `road_surface_conditions`, `urban_or_rural_area`, `trunk_road_flag`

Relative to the 33-column modelling table, the final model excludes
`junction_control`, `special_conditions_at_site`, and the raw categorical
`carriageway_hazards` (it uses the boolean `has_carriageway_hazard` instead), and it
includes `veh_count`. The deployment form omits the unused inputs accordingly.

## Models tested

The baseline comparison in `notebooks/07_modeling/01_base_line_modeling.ipynb` covers
five model families on the chronological split:

| Family | Variants | Imbalance handling |
|---|---|---|
| Dummy | `strategy="prior"` | None - the no-skill baseline |
| Logistic Regression | default, balanced, balanced with `C=0.1`, SMOTE | `class_weight="balanced"`, SMOTE |
| Random Forest | default, balanced, SMOTE | `class_weight="balanced_subsample"` |
| XGBoost | default, `scale_pos_weight`, SMOTE | `scale_pos_weight`, SMOTE |
| LightGBM | default, balanced | `class_weight="balanced"` |

That notebook is the earlier baseline study and is **superseded for final results** by
the tuned XGBoost pipeline below.

### Final model: Optuna-tuned XGBoost (Trial 24)

Hyperparameters were tuned with **Optuna** using blocked-month cross-validation (mean
PR-AUC objective). The authoritative run is
`src/08_xgboost_kaggle/04-xgboost.ipynb`; the reproducible CPU script is
`src/models_for_kaggle/04_xgboost.py`, which holds the fixed Trial 24 parameters from
`artifacts/best_xgboost_params.json`:

```python
BEST_PARAMS = dict(
    n_estimators=1500,
    learning_rate=0.0681777414325349,
    max_depth=4,
    min_child_weight=1.3692036296497538,
    gamma=1.8832623484897808,
    subsample=0.8989999730882073,
    colsample_bytree=0.9138147914319442,
    reg_alpha=1.337150765176497e-07,
    reg_lambda=4.5920905755585855,
    scale_pos_weight=0.6704643674999685,
)
```

Optuna Trial 24 reached a mean CV PR-AUC of **0.4412**.

The final pipeline is a `Pipeline` with `tree_preprocessor(X)` followed by
`XGBClassifier(objective="binary:logistic", eval_metric="aucpr", tree_method="hist",
random_state=42)`.

## Cross-validation results

The authoritative results are from `src/08_xgboost_kaggle/04-xgboost.ipynb` (5-fold
blocked-month CV over Jan-Oct 2025):

| Metric | Mean across folds |
|---|---:|
| PR-AUC | **0.4412** |
| ROC-AUC | **0.6883** |
| F1 | 0.4512 |

Per-fold thresholds in the notebook: `0.0985`, `0.1038`, `0.0881`, `0.0877`, `0.1096`.

The local CPU retrain of the exported artifact (`artifacts/xgboost_cv_results.csv`,
`artifacts/xgboost_cv_summary.json`) reproduces the scheme with mean PR-AUC
**0.4398**, ROC-AUC **0.6879**, F1 **0.4523**, precision 0.2972, recall 0.9471, and
accuracy 0.3967. Small CPU/GPU differences explain the last-decimal gap.

## Threshold selection

For each CV fold, the script computes the precision-recall curve on the validation
block and selects the threshold that maximises **F2** (recall weighted more heavily
than precision):

```python
prec, rec, thresholds = precision_recall_curve(y_val, val_probs)
p, r = prec[:-1], rec[:-1]
f2_scores = 5 * p * r / np.clip(4 * p + r, 1e-9, None)
best_threshold = float(thresholds[np.argmax(f2_scores)])
```

The deployment threshold is then chosen by maximising F2 over the **out-of-fold**
predictions (the concatenation of all five validation-block predictions). The saved
threshold is **0.09923721849918365** (≈0.0992). It is frozen and applied to the
held-out test months. This is why the reported test accuracy is 39%, not 74%: the
threshold is tuned for recall of severe collisions, not accuracy.

The threshold is a **decision**, not a property of the model. Different goals need
different thresholds. See the trade-off table in [evaluation.md](evaluation.md).

## Winner and test evaluation

The final pipeline is XGBoost (Optuna Trial 24) with 31 features at threshold 0.0992,
fit on Jan-Oct and evaluated once on the held-out Nov-Dec test months:

| Metric | Value |
|---|---:|
| PR-AUC | 0.4032 |
| ROC-AUC | 0.6666 |
| Precision | 0.2895 |
| Recall | 0.9380 |
| F1 | 0.4424 |
| Accuracy | 0.3931 |
| Majority accuracy | 0.7433 |
| Base rate | 0.2567 |

Full discussion: [evaluation.md](evaluation.md).

## Saved artifacts

| Artifact | Tracked in Git? | Contents |
|---|---|---|
| `models/xgboost_severity_pipeline.joblib` | No (generated locally) | Deployment artifact: `model_name`, `pipeline`, `feature_columns`, `threshold`, `cv_metrics`, `test_metrics`, `test_targets`, `test_probabilities` |
| `src/07_deployment/artifacts/xgboost_model.joblib` | No (generated locally) | Copy of the deployment artifact used by the Streamlit app |
| `artifacts/xgboost_cv_results.csv` | No | Per-fold CV metrics |
| `artifacts/xgboost_cv_summary.json` | No | Mean CV metrics |
| `artifacts/best_xgboost_params.json` | No | Optuna Trial 24 parameters and objective |
| `artifacts/all_features.json` | No | The 31 selected feature names |
| `models/best_baseline_pipeline.joblib` | Yes | Legacy baseline artifact (chronological-split experiments); fallback only |

The deployment artifact is a dictionary, not a bare estimator:

```python
import joblib
artifact = joblib.load("models/xgboost_severity_pipeline.joblib")
artifact["model_name"]        # "XGBoost (Optuna Trial 24)"
artifact["threshold"]         # 0.09923721849918365
artifact["feature_columns"]   # 31 names, in pipeline order
artifact["cv_metrics"]        # mean blocked-month CV metrics
artifact["test_metrics"]      # held-out Nov-Dec metrics
artifact["pipeline"]          # fitted sklearn Pipeline
```

To score new rows, pass a DataFrame with exactly those feature columns to
`artifact["pipeline"].predict_proba(X)[:, 1]` and compare against
`artifact["threshold"]`.

## Reproducing the final model

1. Follow [reproducibility.md](reproducibility.md) to build the decoded/clean tables.
2. Run the deployment model script:

```bash
python src/models_for_kaggle/04_xgboost.py
```

It runs the blocked-month CV, selects the F2 threshold on OOF predictions, refits on
Jan-Oct, evaluates Nov-Dec, and writes the deployment artifact to both
`models/xgboost_severity_pipeline.joblib` and
`src/07_deployment/artifacts/xgboost_model.joblib`.

3. For the authoritative Kaggle run and notebook outputs, see
`src/08_xgboost_kaggle/04-xgboost.ipynb` (GPU XGBoost + Optuna).

The script and notebook are deterministic (`random_state=42`) except for library-level
non-determinism in the tree models and CPU/GPU differences in the last decimal place.

## What is not here yet

- Probability calibration. The current probabilities are used for ranking and a
  fixed threshold, not as calibrated risk estimates.
- Automated tests in CI for model and feature regressions.
