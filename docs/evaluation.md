# Evaluation

This document explains how the model is evaluated, why accuracy is not the headline, and
how to report the result honestly. The standalone explanation is
[../WHY_ACCURACY_IS_LOW.md](../WHY_ACCURACY_IS_LOW.md).

## The imbalance

The target is binary: severe (fatal or serious) vs slight. On the test months:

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
| **Accuracy** | Overall correct predictions. | Secondary only; always next to the majority baseline. |

PR-AUC is the primary metric because the positive class is the one we care about and it
is only ~26% of the data. A PR-AUC must always be read against the base rate: 0.40 means
little on its own, but 0.40 vs a 0.257 base rate is a **1.57× lift**.

## Held-out test results

The model and threshold were selected on validation only. The test set was evaluated
once.

| Metric | Value |
|---|---:|
| Model | XGBoost (default) |
| Threshold | 0.2225 |
| **PR-AUC** | **0.4020** |
| Base rate | 0.2567 |
| **Lift over base rate** | **1.57×** |
| **ROC-AUC** | **0.6687** |
| Precision | 0.3267 |
| Recall | **0.7737** |
| F1 | 0.4594 |
| Accuracy | 0.5325 |
| Majority-class accuracy | 0.7433 |

In words: the model catches **77.4% of severe collisions** at **32.7% precision**. It
flags about 61% of all collisions as severe, while only about 26% truly are. That is a
deliberate recall-oriented operating point, and it is why accuracy falls to 53%.

## The accuracy paradox

| Model | What it predicts | Accuracy | Recall (severe) |
|---|---|---:|---:|
| Always "slight" | nothing severe | **74.3%** | 0% |
| XGBoost @ t = 0.50 | rarely severe | 74.6% | 8.8% |
| XGBoost @ t = 0.22 | often severe | **53.3%** | **77.4%** |

The always-slight model "wins" on accuracy and is useless. The XGBoost model at t = 0.50
has almost the same accuracy as the baseline while catching only 8.8% of severe crashes.
The model at t = 0.22 has lower accuracy but catches most severe crashes. Accuracy is
rewarding the wrong behaviour.

## Threshold trade-off (test set)

There is no single "best" threshold. The right one depends on the goal.

| Threshold | % flagged | Precision | Recall | F1 | Accuracy |
|---:|---:|---:|---:|---:|---:|
| 0.20 | 67.3% | 0.316 | 0.828 | 0.457 | 0.495 |
| 0.25 | 51.6% | 0.342 | 0.688 | 0.457 | 0.580 |
| 0.30 | 34.0% | 0.384 | 0.508 | 0.437 | 0.664 |
| 0.35 | 20.7% | 0.427 | 0.344 | 0.381 | 0.713 |
| 0.40 | 12.1% | 0.461 | 0.218 | 0.296 | 0.734 |
| 0.50 | 4.2% | 0.536 | 0.088 | 0.151 | 0.746 |

How to choose:

- **Catch as many severe crashes as possible** → 0.20–0.25, high recall, lower precision
  and accuracy.
- **Balanced** → around 0.30: about 51% recall, 38% precision, 66% accuracy.
- **High precision / fewer false alarms** → 0.40–0.50, but recall drops sharply.

## How to report the result

**Say this:**

> The model is a severe-collision risk ranker. On a chronological holdout (Nov–Dec 2025)
> it achieves PR-AUC **0.402** vs a **0.257** base rate (**1.57× lift**) and ROC-AUC
> **0.669**. At the validation-selected threshold (≈0.22) it catches **77% of severe
> collisions at 33% precision**.

**Do not say this:**

> We made a model with 52% accuracy.

If you must state accuracy, state the operating point and the baseline in the same
sentence:

> Accuracy is 53% at the high-recall threshold — below the 74% majority baseline **by
> design**, because that threshold trades accuracy for catching severe crashes. The
> ranking quality is PR-AUC 0.40 vs 0.26 baseline.

## Reading the validation table correctly

Validation PR-AUC is used to choose the model. The winner was XGBoost (default) at
0.4292, narrowly ahead of XGBoost + SMOTE (0.4290) and XGBoost weighted (0.4288). The
differences are tiny; do not claim that one variant is clearly better. The more important
comparison is model vs dummy: 0.4292 vs 0.2612.

Test PR-AUC (0.4020) is lower than validation PR-AUC (0.4292). That is normal temporal
drift, not a bug. It is also why the test set must not be used for tuning.

## Caveats

- **Modest but real signal.** PR-AUC 0.40 / ROC-AUC 0.67 is a moderate result. It is
  normal for collision-severity prediction from static road and vehicle features, but it
  is not spectacular. The defensible claim is a ~1.6× lift over the base rate and a
  usable recall-oriented operating point.
- **No calibration.** The probabilities are used for ranking and a fixed threshold, not
  as calibrated risk estimates. A predicted 0.3 does not mean a 30% chance in a strict
  probabilistic sense.
- **Static features only.** The model does not know driver behaviour, vehicle speed at
  impact, or road-surface friction. Those would require different data.
- **One holdout.** The result is a single chronological estimate, not a cross-validated
  distribution. Treat differences of a few thousandths as noise.
- **Temporal drift.** The test months are later than the training months. Performance on
  a future year may differ.
- **Not causal.** A feature's importance does not mean changing it would change severity.

## Common mistakes to avoid

1. Reporting accuracy as the headline.
2. Comparing accuracy to 50% instead of the 74.3% majority baseline.
3. Tuning the threshold on the test set. The threshold is chosen on validation.
4. Reporting PR-AUC without the base rate. 0.40 alone is not interpretable.
5. Calling the model "bad" because accuracy is 53%. The model is a ranker at a
   recall-oriented threshold.
6. Claiming the model "predicts severity" without saying it scores an already-reported
   collision from report-time features.
