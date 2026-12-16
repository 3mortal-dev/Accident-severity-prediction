# STATS19 2025 — EDA Dashboard

A Dash + Plotly dashboard for exploring the STATS19 2025 accident-severity data:
target and temporal stability, data-quality audit, rare categories, road/vehicle
risk drivers, and hotspots & traffic exposure.

## Run it

From the repository root:

```bash
# (once) install dependencies into the project virtualenv
.venv/bin/pip install -r requirements.txt

# start the dashboard
.venv/bin/python src/08_eda_dashboard/app.py
```

Then open <http://localhost:8504> in your browser. Press `Ctrl+C` to stop.

Works the same backed by the live processed tables
(`data/processed/*.parquet`, `docs/EDA_log.md`, DfT traffic CSV) when they are
present, with an embedded verified snapshot used automatically for any source
that is missing.

## Preview with fallback data only

```bash
EDA_FORCE_FALLBACK=1 .venv/bin/python src/08_eda_dashboard/app.py
```

## Optional: custom port

```bash
PORT=8505 .venv/bin/python src/08_eda_dashboard/app.py
```

## Tests

```bash
.venv/bin/pytest tests/test_eda_dashboard.py -q
```

## Notes

- This is a separate EDA deliverable; `src/07_deployment/` is untouched.
- Entry point: `app.py` (`server` is also exposed for WSGI hosting, e.g.
  `gunicorn --chdir src/08_eda_dashboard app:server`).
- Traceability: `docs/EDA_log.md`, `docs/eda_summary.md`,
  `docs/hotspots_findings.md`.
