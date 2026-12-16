# Evaluation

This document explains how the final model is evaluated, why accuracy is not the
headline, and how to report the result honestly. The standalone explanation is
[../WHY_ACCURACY_IS_LOW.md](../WHY_ACCURACY_IS_LOW.md).

## The imbalance

The target is binary: severe (fatal or serious) vs slight. On the held-out test months:

| Class | Rows | Share |
|---|---:|---:|
| Slight (0) | 13,077 | 74.3% |
| Severe (1) | 4,516 | 25.7% |
| **Total** | **17,593** | **100%** |

A model that always predicts "slight" scores **74.3% accuracy** while catching **zero**
severe collisions. Any accuracy below 74.3% can therefore look like failure even when
the model is doing something useful.

## Metric definitions

| Metric | Question it answers | Why it matters here |
|---|---|---|
| **PR-AUC** (average precision) | How well does the model rank severe collisions above slight ones, accounting for the base rate? | **Primary metric.** Sensitive to the rare positive class. |
| **ROC-AUC** | How well does the model separate the two classes across all thresholds? | Secondary ranking metric; less sensitive to imbalance. |
| **Precision** | Of the collisions we flag as severe, how many really are? | Cost of false alarms. |
| **Recall** | Of the truly severe collisions, how many do we catch? | Cost of missed severe crashes. |
| **F1** | Harmonic mean of precision and recall. | Single balanced score at a chosen threshold. |
| **F2** | Recall-weighted harmonic mean of precision and recall. | Objective used to choose the threshold; weights recall twice as heavily as precision. |
| **Accuracy** | Overall correct predictions. | Secondary only; always next to the majority baseline. |

PR-AUC is the primary metric because the positive class is the one we care about and it
is only ~26% of the data. A PR-AUC must always be read against the base rate: 0.403
alone means little, but 0.403 vs a 0.257 base rate is a **1.57x lift**.

## Cross-validation results

The final XGBoost (Optuna Trial 24, 31 features) is validated with **blocked-month
cross-validation** over Jan-Oct 2025: five folds, each validating on a different
2-month block and training on the other eight months. The authoritative results are in
`src/09_xgboost_kaggle/xgboost_tuned_model.ipynb`:

| Metric | Mean across 5 folds |
|---|---:|
| PR-AUC | **0.4412** |
| ROC-AUC | **0.6883** |
| F1 | 0.4512 |

The deployment artifact's local CPU retrain (`artifacts/xgboost_cv_summary.json`)
reproduces mean PR-AUC **0.4398**, ROC-AUC **0.6879**, F1 **0.4523**, precision
0.2972, recall 0.9471, and accuracy 0.3967. The small gap is CPU versus Kaggle GPU.

## Held-out test results

The final pipeline is refit on Jan-Oct 2025 and evaluated **once** on the held-out
Nov-Dec test months. The threshold is chosen by F2 on the out-of-fold CV predictions,
then frozen.

| Metric | Value |
|---|---:|
| Model | XGBoost (Optuna Trial 24), 31 features |
| Threshold | 0.0992 |
| **PR-AUC** | **0.4032** |
| Base rate | 0.2567 |
| **Lift over base rate** | **1.57x** |
| **ROC-AUC** | **0.6666** |
| Precision | 0.2895 |
| Recall | **0.9380** |
| F1 | 0.4424 |
| Accuracy | 0.3931 |
| Majority-class accuracy | 0.7433 |

In words: at the F2-selected threshold the model catches **93.8% of severe collisions**
at **29.0% precision**. It flags about 83% of all collisions as severe, while only about
26% truly are. That is a deliberate recall-oriented operating point, and it is why
accuracy falls to 39%.

## The accuracy paradox

| Model | What it predicts | Accuracy | Recall (severe) |
|---|---|---:|---:|
| Always "slight" | nothing severe | **74.3%** | 0% |
| XGBoost @ t = 0.50 | rarely severe | 74.6% | 2.6% |
| XGBoost @ t = 0.099 | often severe | **39.3%** | **93.8%** |

The always-slight model "wins" on accuracy and is useless. The XGBoost model at t = 0.50
has almost the same accuracy as the baseline while catching only 2.6% of severe crashes.
The model at t = 0.099 has lower accuracy but catches nearly all severe crashes. Accuracy
is rewarding the wrong behaviour.

## Threshold trade-off (test set)

There is no single "best" threshold. The right one depends on the goal.

| Threshold | % flagged | Precision | Recall | F1 | Accuracy |
|---:|---:|---:|---:|---:|---:|
| 0.10 | 82.8% | 0.291 | 0.937 | 0.444 | 0.396 |
| 0.15 | 61.6% | 0.325 | 0.779 | 0.458 | 0.528 |
| 0.20 | 39.7% | 0.366 | 0.566 | 0.445 | 0.637 |
| 0.25 | 22.2% | 0.414 | 0.358 | 0.384 | 0.705 |
| 0.30 | 12.4% | 0.470 | 0.228 | 0.307 | 0.736 |
| 0.35 | 7.1% | 0.512 | 0.142 | 0.223 | 0.745 |
| 0.40 | 4.0% | 0.554 | 0.087 | 0.150 | 0.748 |
| 0.50 | 1.1% | 0.631 | 0.026 | 0.050 | 0.746 |

How to choose:

- **Catch as many severe crashes as possible** → 0.10-0.15, high recall, lower precision
  and accuracy.
- **Balanced** → around 0.25-0.30: about 23-36% recall, 41-47% precision, 70-74% accuracy.
- **High precision / fewer false alarms** → 0.40-0.50, but recall drops sharply.

## How to report the result

**Say this:**

> The model is a severe-collision risk ranker. Across five blocked-month CV folds on
> Jan-Oct 2025 it reaches a mean PR-AUC of **0.441** (ROC-AUC **0.688**). On the
> chronological holdout (Nov-Dec 2025) it achieves PR-AUC **0.403** vs a **0.257** base
> rate (**1.57x lift**) and ROC-AUC **0.667**. At the F2-selected threshold (~0.099) it
> catches **94% of severe collisions at 29% precision**.

**Do not say this:**

> We made a model with 39% accuracy.

If you must state accuracy, state the operating point and the baseline in the same
sentence:

> Accuracy is 39% at the high-recall threshold - below the 74% majority baseline **by
> design**, because that threshold trades accuracy for catching severe crashes. The
> ranking quality is PR-AUC 0.40 vs 0.26 baseline.

## Reading the validation table correctly

Model selection and hyperparameter tuning used blocked-month CV PR-AUC only; the
held-out Nov-Dec months were never used for tuning. Test PR-AUC (0.4032) is slightly
lower than the mean CV PR-AUC (0.4412). That is normal temporal drift, not a bug. It is
also why the test set must not be used for tuning.

## Caveats

- **Modest but real signal.** PR-AUC 0.40 / ROC-AUC 0.67 is a moderate result. It is
  normal for collision-severity prediction from static road and vehicle features, but it
  is not spectacular. The defensible claim is a ~1.6x lift over the base rate and a
  usable recall-oriented operating point.
- **No calibration.** The probabilities are used for ranking and a fixed threshold, not
  as calibrated risk estimates. A predicted 0.3 does not mean a 30% chance in a strict
  probabilistic sense.
- **Static features only.** The model does not know driver behaviour, vehicle speed at
  impact, or road-surface friction. Those would require different data.
- **Single year.** Only 2025 data is used, and the held-out test is one two-month window.
  Treat differences of a few thousandths as noise.
- **Temporal drift.** The test months are later than the training months. Performance on
  a future year may differ.
- **Not causal.** A feature's importance does not mean changing it would change severity.

## Common mistakes to avoid

1. Reporting accuracy as the headline.
2. Comparing accuracy to 50% instead of the 74.3% majority baseline.
3. Tuning the threshold on the test set. The threshold is chosen on out-of-fold CV
   predictions.
4. Reporting PR-AUC without the base rate. 0.40 alone is not interpretable.
5. Calling the model "bad" because accuracy is 39%. The model is a ranker at a
   recall-oriented threshold.
6. Claiming the model "predicts severity" without saying it scores an already-reported
   collision from report-time features.
