# Accident Severity Prediction

## Setup the Python environment

1. Open a terminal in the project folder.

2. Create the virtual environment:

```bash
python3 -m venv .venv
```

3. Activate it:

**Linux or macOS:**

```bash
source .venv/bin/activate
```

**Windows (Command Prompt):**

```bash
.venv\Scripts\activate
```

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

4. Install the project requirements:

```bash
python -m pip install -r requirements.txt
```

5. Run a script while the environment is active:

```bash
python src/01_data_preparation/prepare_casualties.py
python src/01_data_preparation/prepare_collisions.py
python src/01_data_preparation/prepare_vehicles.py
python src/01_data_preparation/prepare_guide.py
```

The matching notebooks are in `notebooks/01_decoding/`.

Raw source files are saved in `data/raw/`, decoded tables in `data/decoded/`, and clean tables in `data/processed/`.

## Project structure

```text
src/                        Python scripts
  01_decoding/              Add label columns from the code guide
  03_cleaning/              Clean the decoded tables
  05_feature_selection_engineering/  Model feature engineering
  06_split_preprocess/      Chronological split + preprocessing pipelines
notebooks/                  Jupyter notebooks
  01_decoding/
  02_exploration/
  03_cleaning/
  04_eda/
  07_modeling/              Baseline experiments + final test evaluation
models/                     Saved experiment results and the winner pipeline
data/
  raw/                      Original downloaded files
  decoded/                  Decoded tables (stage 1 output)
  processed/                Clean tables (final output)
```

## Model results (2025 STATS19)

Severe collisions (fatal or serious) are **26.2%** of the cleaned collisions, so
**accuracy is not a meaningful headline metric**: always predicting "slight"
already scores **~74%**. The model is therefore framed as a severe-collision
**risk ranker** and judged with PR-AUC / ROC-AUC plus an operating-point
trade-off.

Chronological split (no shuffling):

| Split | Months | Rows | Severe |
|---|---|---|---|
| Train | Jan–Aug 2025 | 66,738 | 26.4% |
| Validation | Sep–Oct 2025 | 17,194 | 26.1% |
| Test | Nov–Dec 2025 | 17,593 | 25.7% |

Held-out test results (XGBoost, threshold chosen on validation):

| Metric | Value |
|---|---|
| PR-AUC | **0.402** (base rate 0.257 → **1.57× lift**) |
| ROC-AUC | **0.669** |
| Recall at t ≈ 0.22 | **0.774** |
| Precision at t ≈ 0.22 | 0.327 |
| F1 at t ≈ 0.22 | 0.459 |
| Accuracy at t ≈ 0.22 | 0.533 |
| Majority-class accuracy | 0.743 |

**How to read this:** at the recall-oriented threshold the model catches ~77% of
severe collisions with ~33% precision. Its accuracy (53%) is below the 74%
majority baseline **by design** — that threshold trades accuracy for recall. At
t ≈ 0.30 the model reaches ~51% recall at ~38% precision (accuracy ~66%); at
t = 0.50 accuracy is ~75% but recall is only ~9%. Full numbers are in
`models/test_results.csv` and `models/experiment_results.csv`.

> **Do not report "52% accuracy."** Report PR-AUC 0.40 vs 0.26 baseline and the
> precision/recall operating point instead. Accuracy is a secondary diagnostic,
> always shown next to the majority baseline.
