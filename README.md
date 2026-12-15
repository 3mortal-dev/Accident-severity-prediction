# Accident Severity Prediction — Hotspot Dashboard

Dash 3.x + Plotly dashboard for descriptive road-accident hotspot analysis
(UK STATS19 2025, Great Britain). Shows **where** and **when** severe (fatal or
serious) crashes concentrate, and whether hotspots are real or noise.

This is a **descriptive** tool — counts, rates, and persistence. It is not a
prediction model.

## Contents

- `app.py` — layout and callbacks
- `config.py` — all paths, column names, colours, thresholds
- `data.py` — load-once, joins/derives, master filter
- `figures.py` — one figure-building function per chart
- `insights.py` — auto-generated insight text
- `assets/style.css` — custom styling
- `make_sample_data.py` — generates fake data so the app runs offline
- `requirements.txt` — pinned versions
- `tests/test_data.py` — filtering / aggregation tests
- `Dockerfile` — gunicorn build for Hugging Face Spaces (Docker)

## Schema note

The dashboard reads `data/processed/hotspot_cells.parquet` and
`data/processed/collisions_clean.parquet` (the real repo files). Their columns
differ from the original spec, so all names are mapped in `config.py` and
missing optional columns (vehicle flags, KSI breakdown, road class) are derived
or guarded — a missing column hides its chart instead of crashing.

## Run locally

```bash
# create / activate the venv, then:
pip install -r requirements.txt

# option A: real data (already in the repo)
python app.py

# option B: generated sample data (no real data needed)
python make_sample_data.py
python app.py   # set DATA_SOURCE=sample in app.py / config to point at sample
```

Open http://localhost:8050.

The app loads both parquet files once at startup and never sends the full
crash table to the browser — only small aggregates go into `dcc.Store`.

## Deploy to Hugging Face Spaces (Docker)

1. Create a new Space, select **Docker** as the SDK.
2. Push this repo (the `Dockerfile`, `requirements.txt`, app files, and the
   two parquet inputs under `data/processed/`).
3. HF Spaces builds the image and runs `gunicorn -b 0.0.0.0:7860 app:server`.

The Space only needs `data/processed/hotspot_cells.parquet` and
`data/processed/collisions_clean.parquet` — no raw data, no secrets.

## Tests

```bash
pytest tests/
```

## Design & performance

- One master callback filters both frames and writes a small aggregate payload
  to a single `dcc.Store`; each figure has its own callback reading the store.
- Map uses token-free `carto-positron` / `carto-darkmatter` tiles.
- Light theme by default with a dark-mode toggle (Plotly templates and tiles
  follow the theme).
- Target: <1 s per interaction on ~100k rows.
- Filters: month, hour, weekday, police force, urban/rural, road type, speed
  limit, vehicle involvement, min crashes per cell, map metric, map layers,
  reset.
- KPI cards, hotspot map with cell click → detail panel, hour×weekday heatmap,
  monthly trend, rate-by-dimension bar charts, top-15 table, H1-vs-H2
  persistence scatter, auto insights, methodology expander.
