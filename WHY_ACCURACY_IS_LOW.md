# Why the model's accuracy is low

You may see a headline like **"39% accuracy"** and conclude the model is broken.
It is not. That number is an *artifact of the metric and the threshold*, not a
measure of model quality. This note explains what is really going on and how to
report the model correctly.

## Short answer

The target is imbalanced: only **26.2%** of collisions are severe (fatal or
serious), while **73.8%** are slight. On data like this, **accuracy is the wrong
headline metric**:

- Predicting "slight" every single time already scores **~74% accuracy**.
- A model tuned to catch severe collisions must flag many collisions as severe,
  which pushes accuracy *below* that free baseline.
- So a low accuracy can coexist with a model that has real predictive signal.

The model is a **severe-collision risk ranker**, not an accuracy classifier.
Judge it with **PR-AUC / ROC-AUC** and an explicit precision/recall operating
point.

## The accuracy trap

| Model | What it predicts | Accuracy | Recall (severe) |
|---|---|---|---|
| Always "slight" | nothing severe | **74.3%** | 0% |
| Our model @ t = 0.50 | rarely severe | 74.6% | 2.6% |
| Our model @ t = 0.099 | often severe | **39.3%** | **93.8%** |

The first row is the baseline. It looks "better" than our model on accuracy while
being completely useless. That is the **accuracy paradox**: the metric rewards
the majority class, not the thing we care about (finding severe crashes).

## What the "39%" actually is

The final model is the Optuna-tuned XGBoost from
`src/models_for_kaggle/04_xgboost.py` (results reproduced in
`src/09_xgboost_kaggle/xgboost_tuned_model.ipynb`). It is validated with **blocked-month
cross-validation** over Jan–Oct 2025 (five folds, each validating on a 2-month
block and training on the other eight months). The threshold is chosen to
maximise **F2** on the out-of-fold predictions, which gives **0.0992**. The final
pipeline is refit on Jan–Oct and evaluated once on the held-out test months
(Nov–Dec 2025):

| Metric | Value |
|---|---|
| Mean CV PR-AUC (5 folds) | **0.4412** |
| Mean CV ROC-AUC (5 folds) | **0.6883** |
| Held-out PR-AUC | **0.4032** (base rate 0.2567 → **1.57× lift**) |
| ROC-AUC | **0.6666** |
| Precision at t ≈ 0.099 | 0.2895 |
| Recall at t ≈ 0.099 | **0.9380** |
| F1 at t ≈ 0.099 | 0.4424 |
| Accuracy at t ≈ 0.099 | **0.3931** |
| Majority-class accuracy | 0.7433 |

So 39% accuracy is what the recall-oriented threshold produces. The model is
catching **94% of severe collisions**; the price is many false alarms (it flags
about 83% of all collisions), and accuracy punishes those false alarms heavily.

## The threshold trade-off (test set)

| Threshold | % flagged | Precision | Recall | F1 | Accuracy |
|---|---|---|---|---|---|
| 0.10 | 82.8% | 0.291 | 0.937 | 0.444 | 0.396 |
| 0.15 | 61.6% | 0.325 | 0.779 | 0.458 | 0.528 |
| 0.20 | 39.7% | 0.366 | 0.566 | 0.445 | 0.637 |
| 0.25 | 22.2% | 0.414 | 0.358 | 0.384 | 0.705 |
| 0.30 | 12.4% | 0.470 | 0.228 | 0.307 | 0.736 |
| 0.40 | 4.0% | 0.554 | 0.087 | 0.150 | 0.748 |
| 0.50 | 1.1% | 0.631 | 0.026 | 0.050 | 0.746 |

There is no single "best" threshold. Pick one from the goal:

- **Catch as many severe crashes as possible** → lower threshold (0.10–0.15),
  higher recall, lower precision/accuracy.
- **Balanced** → around 0.25–0.30, moderate recall and precision, higher accuracy.
- **High precision / low false alarms** → 0.40–0.50, but recall drops sharply.

## How to report it

Use the metric that matches the question:

| Question | Metric |
|---|---|
| How good is the ranking? | **PR-AUC** (primary), **ROC-AUC** |
| How many severe collisions do we catch? | **Recall** |
| How many flags are real? | **Precision** |
| Single balanced score | **F1** |
| Accuracy | secondary only — always next to the majority baseline |

**Say this:**

> The model is a severe-collision risk ranker. Across five blocked-month CV folds
> on Jan–Oct 2025 it reaches a mean PR-AUC of **0.441** (ROC-AUC **0.688**). On the
> chronological holdout (Nov–Dec 2025) it achieves PR-AUC **0.403** vs a **0.257**
> base rate (**1.57× lift**) and ROC-AUC **0.667**. At the F2-selected threshold
> (~0.099) it catches **94% of severe collisions at 29% precision**.

**Do not say this:**

> We made a model with 39% accuracy.

If you must state accuracy, state the operating point and the baseline in the
same sentence:

> "Accuracy is 39% at the high-recall threshold — below the 74% majority
> baseline **by design**, because that threshold trades accuracy for catching
> severe crashes. The ranking quality is PR-AUC 0.40 vs 0.26 baseline."

## Honest caveat

PR-AUC 0.40 / ROC-AUC 0.67 is a **modest but real** result. It is normal for
collision-severity prediction from static road and vehicle features, but it is
not spectacular. The defensible claim is that the model beats the base rate by
about **1.6×** on PR-AUC and catches most severe collisions at a usable
precision. Do not oversell it with an accuracy number that hides the trade-off.

## Where the numbers come from

- Final model script: `src/models_for_kaggle/04_xgboost.py`
- Authoritative Kaggle training notebook: `src/09_xgboost_kaggle/xgboost_tuned_model.ipynb`
- CV artifacts: `artifacts/xgboost_cv_results.csv`, `artifacts/xgboost_cv_summary.json`
- Deployment artifact: `models/xgboost_severity_pipeline.joblib` (stored `test_metrics`)
- Baseline notebook: `notebooks/07_modeling/01_base_line_modeling.ipynb` (superseded by
  the final XGBoost pipeline for reported results)
