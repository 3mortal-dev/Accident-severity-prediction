# Why the model's accuracy is low

You may see a headline like **"52% accuracy"** and conclude the model is broken.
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
| Our model @ t = 0.50 | rarely severe | 74.6% | 8.8% |
| Our model @ t = 0.22 | often severe | **53.3%** | **77.4%** |

The first row is the baseline. It looks "better" than our model on accuracy while
being completely useless. That is the **accuracy paradox**: the metric rewards
the majority class, not the thing we care about (finding severe crashes).

## What the "52%" actually is

The notebook picks the threshold that maximizes **F1** on the validation months.
That threshold is about **0.22**, and it flags ~57% of all collisions as severe
while only ~26% truly are. The result on the held-out test months (Nov–Dec 2025):

| Metric | Value |
|---|---|
| PR-AUC | **0.402** (base rate 0.257 → **1.57× lift**) |
| ROC-AUC | **0.669** |
| Precision at t ≈ 0.22 | 0.327 |
| Recall at t ≈ 0.22 | **0.774** |
| F1 at t ≈ 0.22 | 0.459 |
| Accuracy at t ≈ 0.22 | **0.533** |
| Majority-class accuracy | 0.743 |

So 53% accuracy is what the recall-oriented threshold produces. The model is
catching **77% of severe collisions**; the price is many false alarms, and
accuracy punishes those false alarms heavily.

## The threshold trade-off (test set)

| Threshold | % flagged | Precision | Recall | F1 | Accuracy |
|---|---|---|---|---|---|
| 0.20 | 67.3% | 0.316 | 0.828 | 0.457 | 0.495 |
| 0.25 | 51.6% | 0.342 | 0.688 | 0.457 | 0.580 |
| 0.30 | 34.0% | 0.384 | 0.508 | 0.437 | 0.664 |
| 0.35 | 20.7% | 0.427 | 0.344 | 0.381 | 0.713 |
| 0.40 | 12.1% | 0.461 | 0.218 | 0.296 | 0.734 |
| 0.50 | 4.2% | 0.536 | 0.088 | 0.151 | 0.746 |

There is no single "best" threshold. Pick one from the goal:

- **Catch as many severe crashes as possible** → lower threshold (0.20–0.25),
  higher recall, lower precision/accuracy.
- **Balanced** → around 0.30 (≈51% recall, ≈38% precision, ≈66% accuracy).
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

> The model is a severe-collision risk ranker. On a chronological holdout it
> achieves PR-AUC **0.402** vs a **0.257** base rate (**1.57× lift**) and
> ROC-AUC **0.669**. At a recall-oriented threshold it catches **77% of severe
> collisions at 33% precision**.

**Do not say this:**

> We made a model with 52% accuracy.

If you must state accuracy, state the operating point and the baseline in the
same sentence:

> "Accuracy is 53% at the high-recall threshold — below the 74% majority
> baseline **by design**, because that threshold trades accuracy for catching
> severe crashes. The ranking quality is PR-AUC 0.40 vs 0.26 baseline."

## Honest caveat

PR-AUC 0.40 / ROC-AUC 0.67 is a **modest but real** result. It is normal for
collision-severity prediction from static road and vehicle features, but it is
not spectacular. The defensible claim is that the model beats the base rate by
about **1.6×** on PR-AUC and catches most severe collisions at a usable
precision. Do not oversell it with an accuracy number that hides the trade-off.

## Where the numbers come from

- Modeling notebook: `notebooks/07_modeling/01_base_line_modeling.ipynb`
- Experiment results: `models/experiment_results.csv`
- Final test results: `models/test_results.csv`
- Split: train = Jan–Aug 2025, validation = Sep–Oct 2025, test = Nov–Dec 2025
  (chronological, no shuffling)
