"""Regenerate ``fallback_data.py`` from the current live EDA artefacts.

Usage (from the repository root)::

    .venv/bin/python src/08_eda_dashboard/build_fallback.py

The generated module embeds a compact, verified snapshot of every aggregate the
dashboard needs.  The Streamlit app loads this snapshot automatically whenever a
live parquet/CSV/Markdown source is missing.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import metrics as m  # noqa: E402


def _clean(value: Any) -> Any:
    """Recursively convert pandas/numpy values into JSON-safe primitives."""
    if value is None:
        return None
    if isinstance(value, (float, np.floating)):
        number = float(value)
        return number if math.isfinite(number) else None
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    if isinstance(value, dict):
        return {str(key): _clean(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [_clean(item) for item in value]
    if pd.isna(value):
        return None
    return value


def _records(df: pd.DataFrame, columns: list[str] | None = None) -> list[dict[str, Any]]:
    if columns is not None:
        df = df[[column for column in columns if column in df.columns]]
    return _clean(df.to_dict("records"))


def build_payload() -> dict[str, Any]:
    collisions = pd.read_parquet(ROOT / "data/processed/collisions_clean.parquet")
    vehicles = pd.read_parquet(ROOT / "data/processed/vehicles_clean.parquet")
    casualties = pd.read_parquet(ROOT / "data/processed/casualties_clean.parquet")
    traffic = pd.read_csv(ROOT / "data/raw/external/la_traffic_all_years.csv")
    log_text = (ROOT / "docs/EDA_log.md").read_text(encoding="utf-8")

    balance = m.class_balance(collisions)
    monthly = m.monthly_summary(collisions)
    heatmap = m.time_heatmap(collisions)

    audit = m.parse_eda_decisions(log_text)
    anomalies = m.parse_eda_anomalies(log_text)
    rare = m.parse_rare_categories(log_text)

    feature_rates = {
        feature: m.feature_rates(collisions, feature, min_count=30)
        for feature in m.FEATURE_SPECS
    }
    flags = m.collision_vehicle_flags(vehicles)
    vehicle_flags = m.vehicle_flag_rates(collisions, flags)
    casualty = m.casualty_summary(casualties)

    exposure = m.compute_exposure(collisions, traffic)
    exp_summary = m.exposure_summary(exposure)
    persistence = m.compute_persistence(collisions)

    exposure_columns = [
        "authority",
        "hw",
        "crashes",
        "severe",
        "bvkm",
        "severe_rate",
        "severe_per_bvkm",
        "crashes_per_bvkm",
        "spb_lo",
        "spb_hi",
        "rank_raw",
        "rank_adj",
    ]
    cell_columns = [
        "lat_bin",
        "lon_bin",
        "total_H1",
        "total_H2",
        "severe_H1",
        "severe_H2",
        "rate_H1",
        "rate_H2",
        "top20",
        "authority",
    ]

    payload: dict[str, Any] = {
        "meta": {
            "dataset": "STATS19 2025 Great Britain",
            "collisions": int(len(collisions)),
            "vehicles": int(len(vehicles)),
            "casualties": int(len(casualties)),
            "logged_decisions": int(len(audit)),
            "deduplicated_decisions": int(len(m.dedupe_audit_rows(audit)[0])),
            "duplicate_decisions_consolidated": int(m.dedupe_audit_rows(audit)[1]),
            "exposure_authorities": int(exp_summary.get("authorities", 0)),
            "exposure_crashes": int(exp_summary.get("crashes", 0)),
            "exposure_severe": int(exp_summary.get("severe", 0)),
        },
        "class_balance": balance,
        "monthly": _records(monthly),
        "heatmap": _records(heatmap),
        "audit": _records(audit),
        "anomalies": _records(anomalies),
        "rare": _records(rare),
        "feature_rates": {
            feature: _records(frame) for feature, frame in feature_rates.items()
        },
        "vehicle_flag_rates": _records(vehicle_flags),
        "vehicle_baseline": float(balance["severe_rate"]),
        "casualty": casualty,
        "exposure": _records(exposure, exposure_columns),
        "exposure_summary": _clean(exp_summary),
        "persistence": {
            "cells": _records(persistence["cells"], cell_columns),
            "eligible_count": int(persistence["eligible_count"]),
            "top20_count": int(persistence["top20_count"]),
            "rho": _clean(persistence["rho"]),
            "q1": float(persistence["q1"]),
            "q2": float(persistence["q2"]),
        },
        "hotspots": _clean(m.NAMED_HOTSPOTS),
        "dbscan": _clean(m.DBSCAN_SUMMARY),
    }
    return _clean(payload)


def main() -> None:
    payload = build_payload()
    destination = HERE / "fallback_data.py"
    encoded = json.dumps(payload, indent=1, allow_nan=False, ensure_ascii=False)
    content = (
        '"""Embedded verified snapshot of the STATS19 2025 EDA aggregates.\n\n'
        "Auto-generated by ``build_fallback.py``.  Do not edit by hand; regenerate\n"
        "from the live parquet/CSV/Markdown artefacts instead.\n"
        '"""\n\n'
        "from __future__ import annotations\n\n"
        "import json\n\n"
        'FALLBACK_JSON = r"""\n'
        f"{encoded}\n"
        '"""\n\n'
        "FALLBACK = json.loads(FALLBACK_JSON)\n"
    )
    destination.write_text(content, encoding="utf-8")
    size_kb = destination.stat().st_size / 1024
    print(f"Wrote {destination} ({size_kb:.1f} KB)")
    print(
        "Decisions:",
        payload["meta"]["logged_decisions"],
        "| Rare rows:",
        len(payload["rare"]),
        "| Exposure authorities:",
        payload["meta"]["exposure_authorities"],
        "| Persistence cells:",
        payload["persistence"]["eligible_count"],
    )
    print(
        "Exposure GB avg:",
        round(payload["exposure_summary"]["gb_average"], 3),
        "| rho:",
        round(payload["exposure_summary"]["rho"], 3),
        "| elasticity:",
        round(payload["exposure_summary"]["elasticity"], 3),
    )


if __name__ == "__main__":
    main()
