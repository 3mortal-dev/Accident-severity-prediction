# Modeling

This document describes the modelling experiments, the chronological split, the
preprocessing pipelines, and the saved artifacts. The results and how to report them are
in [evaluation.md](evaluation.md).

## Split

`src/06_split_preprocess/split.py` splits by date, never by random shuffle:

| Split | Period | Rows | Severe share |
|---|---|---:|---:|
| Train | 1 Jan – 31 Aug 2025 | 66,738 | 26.4% |
| Validation | 1 Sep – 31 Oct 2025 | 17,194 | 26.1% |
| Test | 1 Nov – 31 Dec 2025 | 17,593 | 25.7% |

The function asserts that the last training date is before the first validation date,
and the last validation date is before the first test date. `datetime` is then dropped
from the feature matrix.

The split is chronological for two reasons:

1. It matches the real use case: score a future collision with a model trained on the
   past.
2. A random split would let the model see near-duplicate road segments and time periods
   in both train and test, inflating the scores.

The test set is touched **once**, in the final section of the notebook. Thresholds and
model choices are made on validation only.

## Preprocessing

Two scikit-learn `ColumnTransformer`s live in `src/06_split_preprocess/preprocess.py`.

### Linear preprocessor

For Logistic Regression:

- numeric: median imputation with missing indicators, then `StandardScaler`;
- boolean: most-frequent imputation;
- categorical: string conversion, constant `"missing"` imputation, one-hot encoding
  with `handle_unknown="ignore"` and `min_frequency=0.01`.

### Tree preprocessor

For XGBoost, LightGBM, and Random Forest:

- numeric and boolean: cast to `float64`;
- categorical: canonical string conversion, then ordinal encoding with unknown and
  missing values mapped to `-1`.

Trees can handle `NaN` natively, so the tree preprocessor does not impute. The SMOTE
variants add a median imputer before SMOTE because SMOTE requires zero missing values.

Both preprocessors call `_resolve_columns(X)` and raise if any column is unregistered.
See [features_and_leakage.md](features_and_leakage.md#the-strict-column-guard).

### Encoding stability

STATS19 codes arrive with different dtypes: the training table stores many codes as
`float64` (`3.0`) because of missing values, while forms and uploaded CSVs usually
supply `3` or `"3"`. `_to_str_array` canonicalises integral numbers to plain int
strings (`"3"`) before encoding, so all three representations map to the same category.
Without this, the fitted `OrdinalEncoder` would treat `"3"` as an unseen value and
silently replace it with `-1`, wiping out most categorical signal at serving time.
Re-export artifacts after changing category handling, and keep the canonical form
(`"3"`, never `"3.0"`) in `OrdinalEncoder.categories_`.

## Models tested

All experiments use the same split and the same preprocessing contract. The notebook is
`notebooks/07_modeling/01_base_line_modeling.ipynb`.

| Family | Variants | Imbalance handling |
|---|---|---|
| Dummy | `strategy="prior"` | None — the no-skill baseline |
| Logistic Regression | default, balanced, balanced with `C=0.1` | `class_weight="balanced"` |
| Random Forest | default, balanced, SMOTE | `class_weight="balanced_subsample"` |
| XGBoost | default, `scale_pos_weight`, SMOTE | `scale_pos_weight`, SMOTE |
| LightGBM | default, balanced | `class_weight="balanced"` |

### Hyperparameters

**XGBoost (the winner):**

```python
xgb_params = dict(
    n_estimators=400,
    learning_rate=0.05,
    max_depth=4,
    min_child_weight=50,
    subsample=0.8,
    colsample_bytree=0.8,
    eval_metric="logloss",
    n_jobs=-1,
    random_state=42,
)
```

The weighted variant adds `scale_pos_weight = negatives / positives` (≈2.78 on the
training set).

**LightGBM:**

```python
lgbm_params = dict(
    n_estimators=400,
    learning_rate=0.05,
    num_leaves=31,
    min_child_samples=50,
    subsample=0.8,
    colsample_bytree=0.8,
    n_jobs=-1,
    random_state=42,
    verbose=-1,
)
```

**Random Forest:** 300 trees, `max_depth=16`, `min_samples_leaf=20`.

**Logistic Regression:** `max_iter=1000`, `C=1.0` (or `0.1` for the regularised
variant), `random_state=42`.

## Validation results

The primary selection metric is **validation PR-AUC**. Values below are from
`models/experiment_results.csv`:

| Model | Family | Train PR-AUC | Val PR-AUC | Val ROC-AUC | Best threshold |
|---|---|---:|---:|---:|---:|
| **XGBoost (default)** | XGBoost | 0.4801 | **0.4292** | **0.6821** | 0.2225 |
| XGBoost + SMOTE | XGBoost | 0.4726 | 0.4290 | 0.6808 | 0.2534 |
| XGBoost (weighted) | XGBoost | 0.4813 | 0.4288 | 0.6820 | 0.4420 |
| LightGBM (default) | LightGBM | 0.5574 | 0.4263 | 0.6801 | 0.2242 |
| LightGBM (balanced) | LightGBM | 0.5458 | 0.4251 | 0.6800 | 0.4445 |
| RandomForest (balanced) | RandomForest | 0.5475 | 0.4236 | 0.6788 | 0.4551 |
| RandomForest (default) | RandomForest | 0.5440 | 0.4232 | 0.6788 | 0.2377 |
| RandomForest + SMOTE | RandomForest | 0.5379 | 0.4197 | 0.6756 | 0.2833 |
| LogReg (default) | LogisticRegression | 0.4227 | 0.4048 | 0.6581 | 0.2244 |
| LogReg (balanced, C=0.1) | LogisticRegression | 0.4216 | 0.4041 | 0.6581 | 0.4422 |
| LogReg (balanced) | LogisticRegression | 0.4215 | 0.4039 | 0.6579 | 0.4400 |
| Dummy (base rate) | Baseline | 0.2643 | 0.2612 | 0.5000 | 0.2643 |

Observations:

- **XGBoost (default) wins on validation PR-AUC**, narrowly ahead of XGBoost + SMOTE and
  XGBoost weighted.
- The three XGBoost variants are within 0.0004 PR-AUC of each other. The choice between
  them is not statistically meaningful on this split.
- LightGBM has a higher train PR-AUC but a lower validation PR-AUC, which suggests more
  overfitting.
- Logistic Regression is clearly behind the tree models but well above the dummy.
- The dummy's PR-AUC equals the base rate by construction (0.2612 on validation).

## Threshold selection

For each model, the notebook computes the precision-recall curve on validation and picks
the threshold that maximises **F1**:

```python
prec, rec, thresh = precision_recall_curve(y_val, va_probs)
f1s = 2 * prec[:-1] * rec[:-1] / np.clip(prec[:-1] + rec[:-1], 1e-9, None)
best_t = float(thresh[int(np.argmax(f1s))])
```

The winning model's threshold is **0.2225**. It is then frozen and applied to the test
set. This is why the reported test accuracy is 53%, not 74%: the threshold is tuned to
catch severe collisions, not to maximise accuracy.

The threshold is a **decision**, not a property of the model. Different goals need
different thresholds. See the trade-off table in [evaluation.md](evaluation.md).

## Winner and test evaluation

The winning pipeline is XGBoost (default) at threshold 0.2225. On the held-out test
months:

| Metric | Value |
|---|---:|
| PR-AUC | 0.4020 |
| ROC-AUC | 0.6687 |
| Precision | 0.3267 |
| Recall | 0.7737 |
| F1 | 0.4594 |
| Accuracy | 0.5325 |
| Majority accuracy | 0.7433 |

Full discussion: [evaluation.md](evaluation.md).

## Saved artifacts

| Artifact | Tracked in Git? | Contents |
|---|---|---|
| `models/experiment_results.csv` | No (ignored by `*.csv`) | One row per experiment with validation metrics |
| `models/test_results.csv` | No (ignored by `*.csv`) | The single final test row |
| `models/best_baseline_pipeline.joblib` | Yes | A dict with `model_name`, `pipeline`, `threshold`, `feature_columns`, `val_metrics`, `test_metrics` |

The joblib is a dictionary, not a bare estimator:

```python
import joblib
artifact = joblib.load("models/best_baseline_pipeline.joblib")
artifact["model_name"]   # "XGBoost (default)"
artifact["threshold"]    # 0.22250354290008545
artifact["feature_columns"]  # 33 names, in pipeline order
artifact["pipeline"]     # fitted sklearn Pipeline
```

To score new rows, pass a DataFrame with exactly those feature columns to
`artifact["pipeline"].predict_proba(X)[:, 1]` and compare against
`artifact["threshold"]`.

The saved `OrdinalEncoder.categories_` use canonical int strings (`"3"`, not `"3.0"`),
matching the behaviour of `_to_str_array`. If the model is retrained or re-exported,
verify that numeric categories are still canonical and that int-, float-, and
string-coded rows receive identical predictions.

## Reproducing the experiments

1. Follow [reproducibility.md](reproducibility.md) to build the clean parquet files.
2. Open `notebooks/07_modeling/01_base_line_modeling.ipynb`.
3. Run all cells. The notebook writes both CSV files and the joblib artifact.

The notebook is deterministic (`random_state=42`) except for library-level
non-determinism in the tree models. Small differences in the last decimal place are
expected across machines.

## What is not here yet

- Advanced models and hyperparameter search (phase 07).
- Probability calibration. The current probabilities are used for ranking and for a
  fixed threshold, not as calibrated risk estimates.
- Cross-validation. The project uses a single chronological holdout, which is realistic
  but gives one estimate rather than a distribution.
- A serving API or dashboard (phase 09).
