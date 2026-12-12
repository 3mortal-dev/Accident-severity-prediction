# Presentation

A 20-slide, 16:9 graduation-project deck built from the repository's own data and
saved model. Every chart is generated from `data/processed/*.parquet`, the saved
pipeline `models/best_baseline_pipeline.joblib`, and `models/experiment_results.csv`.

## Files

| File | What it is |
|---|---|
| `Accident_Severity_Prediction.pptx` | The editable deck (20 slides, speaker notes included) |
| `Accident_Severity_Prediction.pdf` | Print/backup copy |
| `make_charts.py` | Rebuilds every chart into `assets/` from the data and model |
| `build_deck.py` | Rebuilds the `.pptx` from the charts and the appendix numbers |
| `assets/` | Generated PNG charts + `appendix_numbers.json` |

## Rebuild

From the repository root, with the virtual environment active:

```bash
.venv/bin/python docs/presentation/make_charts.py
.venv/bin/python docs/presentation/build_deck.py
```

To refresh the PDF:

```bash
libreoffice --headless --convert-to pdf \
  --outdir docs/presentation \
  docs/presentation/Accident_Severity_Prediction.pptx
```

`make_charts.py` needs the clean parquet files and the saved joblib. Build them first
with the commands in [../reproducibility.md](../reproducibility.md).

## Slide inventory and timing

The default is a 15-minute talk plus 5 minutes of Q&A.

| # | Slide | Section | Minutes |
|---|---|---|---:|
| 1 | Title | — | 0.5 |
| 2 | Severe crashes are rare | Problem | 1.5 |
| 3 | What we built — and did not | Scope | 1.0 |
| 4 | Three linked tables | Data | 1.0 |
| 5 | The class imbalance | Target | 1.0 |
| 6 | From raw files to a model | Method | 0.75 |
| 7 | Fix what is always wrong | Cleaning | 0.75 |
| 8 | Four questions before modelling | EDA | 1.0 |
| 9 | We removed anything the future knows | Leakage | 1.25 |
| 10 | 33 features | Features | 1.0 |
| 11 | Three time blocks | Validation | 0.75 |
| 12 | 12 experiments | Models | 0.75 |
| 13 | Held-out test | Results | 1.25 |
| 14 | Why 53%, not 74% | Accuracy paradox | 1.5 |
| 15 | Threshold is a decision | Operating point | 0.75 |
| 16 | Every area had an owner | Team | 0.5 |
| 17 | Limitations and next steps | Assessment | 0.75 |
| 18 | Takeaway | Close | 0.25 |
| 19–20 | Appendix | Reference | as needed |

**Total:** about 15 minutes for slides 1–18.

If you have only 10 minutes: drop slides 6, 7, 10, 15, and 16, and merge slide 8
into slide 4. If you have 20 minutes: add a short live demo of loading the joblib
and scoring a few rows after slide 13.

## Editing notes

- Speaker notes are in the PowerPoint notes pane for every slide.
- The deck uses Calibri and a four-colour palette (navy, teal, amber, red).
- Charts are PNGs at 200 dpi, so they stay sharp on a projector.
- The appendix numbers match `docs/evaluation.md` and `models/test_results.csv`.
- Never report 53% accuracy as the headline. The claim is PR-AUC 0.402 vs a 0.257
  base rate (1.57× lift), with 77% recall at 33% precision.
