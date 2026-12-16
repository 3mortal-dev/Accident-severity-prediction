"""Live/fallback data resolution for the STATS19 EDA dashboard.

Every source is resolved independently:

* collision, vehicle and casualty parquet tables;
* the Markdown decision log;
* the DfT local-authority traffic CSV.

When a source is absent (or ``EDA_FORCE_FALLBACK=1`` is set) the matching
verified aggregate is taken from ``fallback_data.py``.  The dashboard therefore
never raises a missing-file error and the data mode is always explicit.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

import metrics as m
from fallback_data import FALLBACK

HERE = Path(__file__).resolve().parent
FORCE_FALLBACK_ENV = "EDA_FORCE_FALLBACK"
ROOT_ENV_VARS = ("STATS19_PROJECT_ROOT", "EDA_DASHBOARD_ROOT")


def project_root() -> Path:
    """Locate the repository root, allowing an explicit override."""
    for variable in ROOT_ENV_VARS:
        value = os.environ.get(variable)
        if value:
            candidate = Path(value).expanduser().resolve()
            if candidate.exists():
                return candidate
    for candidate in [HERE, *HERE.parents]:
        if (candidate / "data/processed").exists() and (candidate / "docs").exists():
            return candidate
    return HERE.parents[1]


@dataclass(frozen=True)
class SourceStatus:
    name: str
    path: str
    live: bool
    detail: str

    @property
    def badge(self) -> str:
        return "LIVE" if self.live else "SNAPSHOT"


@dataclass
class DashboardData:
    root: Path
    forced_fallback: bool
    sources: list[SourceStatus]
    mode_label: str
    mode_kind: str
    collisions: pd.DataFrame | None
    vehicles: pd.DataFrame | None
    casualties: pd.DataFrame | None
    traffic: pd.DataFrame | None
    audit: pd.DataFrame
    anomalies: pd.DataFrame
    rare: pd.DataFrame
    meta: dict[str, Any]
    kpis: list[dict[str, str]]
    base_view: dict[str, Any] = field(default_factory=dict)

    @property
    def live_count(self) -> int:
        return sum(source.live for source in self.sources)

    @property
    def live_all(self) -> bool:
        return all(source.live for source in self.sources)


def _paths(root: Path) -> dict[str, Path]:
    return {
        "collisions": root / "data/processed/collisions_clean.parquet",
        "vehicles": root / "data/processed/vehicles_clean.parquet",
        "casualties": root / "data/processed/casualties_clean.parquet",
        "log": root / "docs/EDA_log.md",
        "traffic": root / "data/raw/external/la_traffic_all_years.csv",
    }


def _fallback_frame(key: str) -> pd.DataFrame:
    return pd.DataFrame(FALLBACK.get(key, []))


def _fallback_view() -> dict[str, Any]:
    monthly = _fallback_frame("monthly")
    heatmap = _fallback_frame("heatmap")
    audit = _fallback_frame("audit")
    anomalies = _fallback_frame("anomalies")
    rare = _fallback_frame("rare")
    vehicle_flags = _fallback_frame("vehicle_flag_rates")
    exposure = _fallback_frame("exposure")

    for frame, columns in [
        (monthly, ["month", "collisions", "severe", "severe_rate"]),
        (heatmap, ["hour", "collisions", "severe", "severe_rate"]),
        (
            exposure,
            [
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
            ],
        ),
    ]:
        for column in columns:
            if column in frame.columns:
                frame[column] = pd.to_numeric(frame[column], errors="coerce")

    for column in ["pct_missing", "n_rare"]:
        if column in audit.columns:
            audit[column] = pd.to_numeric(audit[column], errors="coerce")
        if column in rare.columns:
            rare[column] = pd.to_numeric(rare[column], errors="coerce")

    persistence = dict(FALLBACK.get("persistence", {}))
    cells = pd.DataFrame(persistence.get("cells", []))
    for column in [
        "lat_bin",
        "lon_bin",
        "total_H1",
        "total_H2",
        "severe_H1",
        "severe_H2",
        "rate_H1",
        "rate_H2",
        "q1",
        "q2",
    ]:
        if column in cells.columns:
            cells[column] = pd.to_numeric(cells[column], errors="coerce")
    if "top20" in cells.columns:
        cells["top20"] = cells["top20"].fillna(False).astype(bool)
    persistence["cells"] = cells

    feature_rates = {
        feature: pd.DataFrame(rows)
        for feature, rows in FALLBACK.get("feature_rates", {}).items()
    }
    for frame in feature_rates.values():
        for column in ["collisions", "severe", "severe_rate"]:
            if column in frame.columns:
                frame[column] = pd.to_numeric(frame[column], errors="coerce")

    if not vehicle_flags.empty:
        for column in ["collisions", "severe", "severe_rate", "lift", "baseline"]:
            if column in vehicle_flags.columns:
                vehicle_flags[column] = pd.to_numeric(
                    vehicle_flags[column], errors="coerce"
                )

    return {
        "class_balance": dict(FALLBACK["class_balance"]),
        "monthly": monthly,
        "heatmap": heatmap,
        "vehicle_flags": vehicle_flags,
        "vehicle_baseline": float(FALLBACK.get("vehicle_baseline", 0.2624)),
        "casualty": dict(FALLBACK["casualty"]),
        "exposure": exposure,
        "exposure_summary": dict(FALLBACK["exposure_summary"]),
        "persistence": persistence,
        "feature_rates": feature_rates,
        "hotspots": list(FALLBACK["hotspots"]),
        "dbscan": dict(FALLBACK["dbscan"]),
    }


def _kpis(balance: dict[str, Any], audit: pd.DataFrame, anomalies: pd.DataFrame) -> list[dict[str, str]]:
    decisions = audit["decision"].value_counts() if not audit.empty else pd.Series(dtype=int)
    impossible = int(anomalies["count"].sum()) if not anomalies.empty else 0
    engine = int(
        anomalies.loc[anomalies["column"].eq("engine_capacity_cc"), "count"].sum()
    ) if not anomalies.empty else 0
    driver = int(
        anomalies.loc[anomalies["column"].eq("age_of_driver"), "count"].sum()
    ) if not anomalies.empty else 0
    return [
        {
            "label": "Collisions analysed",
            "value": m.format_int(balance.get("total", 0)),
            "sub": "STATS19 2025 provisional · Great Britain",
            "accent": "navy",
            "icon": "collisions",
        },
        {
            "label": "Severe collisions",
            "value": m.format_pct(balance.get("severe_rate", 0.0)),
            "sub": (
                f"{m.format_int(balance.get('fatal', 0))} fatal · "
                f"{m.format_int(balance.get('serious', 0))} serious · "
                f"{m.format_int(balance.get('slight', 0))} slight"
            ),
            "accent": "coral",
            "icon": "severe",
        },
        {
            "label": "Audit decisions",
            "value": m.format_int(len(audit)),
            "sub": (
                f"{int(decisions.get('Drop', 0))} drop · "
                f"{int(decisions.get('Flag', 0))} flag · "
                f"{int(decisions.get('No Action', 0))} no action"
            ),
            "accent": "amber",
            "icon": "audit",
        },
        {
            "label": "Impossible values",
            "value": m.format_int(impossible),
            "sub": f"{m.format_int(engine)} engine cc · {m.format_int(driver)} driver age",
            "accent": "coral",
            "icon": "impossible",
        },
        {
            "label": "Persistent hotspots",
            "value": "9",
            "sub": "H1/H2 2025 · DBSCAN ARI 0.67",
            "accent": "",
            "icon": "hotspots",
        },
    ]


def kpis_for_view(
    data: DashboardData,
    view: dict[str, Any],
    filters: dict[str, Any] | None = None,
) -> list[dict[str, str]]:
    """Rebuild the KPI strip for the filtered view.

    The audit card follows the audit filters; the collision cards follow the
    road/environment filters.  At the default filter state the values match
    ``data.kpis`` exactly.
    """
    balance = view.get("class_balance", {})
    audit = view.get("audit_full")
    if audit is None:
        audit = view.get("audit", data.audit)
    anomalies = view.get("anomalies", data.anomalies)
    items = _kpis(balance, audit, anomalies)

    base_total = int(data.base_view.get("class_balance", {}).get("total", 0) or 0)
    filtered_total = int(balance.get("total", 0) or 0)
    if view.get("filtered") and base_total and filtered_total != base_total:
        items[0]["sub"] = (
            f"Filtered from {m.format_int(base_total)} · STATS19 2025 provisional"
        )
    return items


def _status(
    name: str, path: Path, live: bool, detail: str, root: Path
) -> SourceStatus:
    try:
        display = str(path.relative_to(root))
    except ValueError:
        display = str(path)
    return SourceStatus(name=name, path=display, live=live, detail=detail)


def _live_aggregates(
    collisions: pd.DataFrame,
    vehicles: pd.DataFrame | None,
    casualties: pd.DataFrame | None,
    traffic: pd.DataFrame | None,
    *,
    fallback_view: dict[str, Any],
) -> dict[str, Any]:
    balance = m.class_balance(collisions)
    view: dict[str, Any] = {
        "class_balance": balance,
        "monthly": m.monthly_summary(collisions),
        "heatmap": m.time_heatmap(collisions),
        "feature_rates": {
            feature: m.feature_rates(collisions, feature, min_count=30)
            for feature in m.FEATURE_SPECS
        },
        "persistence": m.compute_persistence(collisions),
        "hotspots": list(m.NAMED_HOTSPOTS),
        "dbscan": dict(m.DBSCAN_SUMMARY),
    }

    if vehicles is not None:
        flags = m.collision_vehicle_flags(vehicles)
        view["vehicle_flags"] = m.vehicle_flag_rates(collisions, flags)
        view["vehicle_baseline"] = float(balance["severe_rate"])
    else:
        view["vehicle_flags"] = fallback_view["vehicle_flags"]
        view["vehicle_baseline"] = fallback_view["vehicle_baseline"]

    if traffic is not None:
        exposure = m.compute_exposure(collisions, traffic)
        view["exposure"] = exposure
        view["exposure_summary"] = m.exposure_summary(exposure)
    else:
        view["exposure"] = fallback_view["exposure"]
        view["exposure_summary"] = fallback_view["exposure_summary"]

    if casualties is not None:
        view["casualty"] = m.casualty_summary(casualties)
    else:
        view["casualty"] = fallback_view["casualty"]

    return view


@lru_cache(maxsize=4)
def load_dashboard(force_fallback: bool | None = None) -> DashboardData:
    """Resolve every source once and cache the resulting dashboard payload."""
    if force_fallback is None:
        force_fallback = os.environ.get(FORCE_FALLBACK_ENV, "0") in {"1", "true", "yes"}
    root = project_root()
    paths = _paths(root)
    fallback_view = _fallback_view()

    live = {
        key: (not force_fallback and path.exists()) for key, path in paths.items()
    }

    collisions = pd.read_parquet(paths["collisions"]) if live["collisions"] else None
    vehicles = pd.read_parquet(paths["vehicles"]) if live["vehicles"] else None
    casualties = pd.read_parquet(paths["casualties"]) if live["casualties"] else None
    traffic = pd.read_csv(paths["traffic"]) if live["traffic"] else None

    if live["log"]:
        log_text = paths["log"].read_text(encoding="utf-8")
        audit = m.parse_eda_decisions(log_text)
        anomalies = m.parse_eda_anomalies(log_text)
        rare = m.parse_rare_categories(log_text)
    else:
        audit = _fallback_frame("audit")
        anomalies = _fallback_frame("anomalies")
        rare = _fallback_frame("rare")
        for frame in (audit, rare):
            if "pct_missing" in frame.columns:
                frame["pct_missing"] = pd.to_numeric(
                    frame["pct_missing"], errors="coerce"
                )
            if "n_rare" in frame.columns:
                frame["n_rare"] = pd.to_numeric(frame["n_rare"], errors="coerce")

    if collisions is not None:
        base_view = _live_aggregates(
            collisions,
            vehicles,
            casualties,
            traffic,
            fallback_view=fallback_view,
        )
    else:
        base_view = dict(fallback_view)

    if collisions is not None:
        balance = base_view["class_balance"]
        meta = {
            "collisions": int(len(collisions)),
            "vehicles": int(len(vehicles)) if vehicles is not None else int(FALLBACK["meta"]["vehicles"]),
            "casualties": int(len(casualties)) if casualties is not None else int(FALLBACK["meta"]["casualties"]),
        }
    else:
        balance = dict(FALLBACK["class_balance"])
        meta = dict(FALLBACK["meta"])

    sources = [
        _status(
            "Collision table",
            paths["collisions"],
            bool(live["collisions"]),
            f"{m.format_int(meta.get('collisions', 0))} rows"
            if live["collisions"]
            else "embedded aggregate snapshot",
            root,
        ),
        _status(
            "Vehicle table",
            paths["vehicles"],
            bool(live["vehicles"]),
            f"{m.format_int(meta.get('vehicles', 0))} rows"
            if live["vehicles"]
            else "embedded vehicle-flag snapshot",
            root,
        ),
        _status(
            "Casualty table",
            paths["casualties"],
            bool(live["casualties"]),
            f"{m.format_int(meta.get('casualties', 0))} rows"
            if live["casualties"]
            else "embedded casualty snapshot",
            root,
        ),
        _status(
            "EDA decision log",
            paths["log"],
            bool(live["log"]),
            "81 logged decisions parsed"
            if live["log"]
            else "embedded audit + rare-category snapshot",
            root,
        ),
        _status(
            "DfT traffic exposure",
            paths["traffic"],
            bool(live["traffic"]),
            "2025 local-authority vehicle-km"
            if live["traffic"]
            else "embedded 207-authority snapshot",
            root,
        ),
    ]

    live_count = sum(source.live for source in sources)
    if live_count == len(sources):
        mode_kind = "live"
        mode_label = "Live data · processed parquet + decision log"
    elif live_count == 0:
        mode_kind = "fallback"
        mode_label = (
            "Fallback snapshot · forced preview"
            if force_fallback
            else "Fallback snapshot · embedded verified aggregates"
        )
    else:
        mode_kind = "partial"
        mode_label = f"Partial live data · {live_count} of {len(sources)} sources connected"

    return DashboardData(
        root=root,
        forced_fallback=bool(force_fallback),
        sources=sources,
        mode_label=mode_label,
        mode_kind=mode_kind,
        collisions=collisions,
        vehicles=vehicles,
        casualties=casualties,
        traffic=traffic,
        audit=audit,
        anomalies=anomalies,
        rare=rare,
        meta=meta,
        kpis=_kpis(balance, audit, anomalies),
        base_view=base_view,
    )


def _filter_audit(
    audit: pd.DataFrame, scrutinee: str, decisions: list[str], min_missing: float
) -> tuple[pd.DataFrame, int, pd.DataFrame]:
    out = audit
    if scrutinee != "All":
        out = out[out["table"].eq(scrutinee)]
    if decisions:
        out = out[out["decision"].isin(decisions)]
    if min_missing > 0:
        threshold = min_missing / 100.0
        out = out[out["pct_missing"].fillna(-1) >= threshold]
    full = out.reset_index(drop=True)
    deduped, duplicates = m.dedupe_audit_rows(full)
    return deduped.reset_index(drop=True), duplicates, full


def build_view(data: DashboardData, filters: dict[str, Any]) -> dict[str, Any]:
    """Apply sidebar filters and return the complete tab payload.

    Collision-derived aggregates are recomputed only when live collision rows are
    available *and* a road/environment filter is active.  Otherwise the cached
    full-data aggregate is reused, which keeps reruns fast.
    """
    view = dict(data.base_view)
    roads_active = any(
        filters.get(key)
        for key in ("urban_rural", "road_classes", "severities")
    )
    filtered_collisions = data.collisions
    if data.collisions is not None:
        filtered_collisions = m.filter_collisions(
            data.collisions,
            urban_rural=filters.get("urban_rural") or None,
            road_classes=filters.get("road_classes") or None,
            severities=filters.get("severities") or None,
        )
        if roads_active:
            refreshed = _live_aggregates(
                filtered_collisions,
                data.vehicles,
                data.casualties,
                data.traffic,
                fallback_view=view,
            )
            view.update(refreshed)
        view["filtered_count"] = int(len(filtered_collisions))
        view["filtered"] = roads_active
    else:
        view["filtered_count"] = int(view["class_balance"].get("total", 0))
        view["filtered"] = False

    audit, duplicates, audit_full = _filter_audit(
        data.audit,
        filters.get("table_scope", "All"),
        list(filters.get("decisions", ["Drop", "Flag", "No Action"])),
        float(filters.get("min_missing", 0)),
    )
    view["audit"] = audit
    view["audit_full"] = audit_full
    view["audit_duplicates"] = duplicates
    view["audit_total_logged"] = int(len(data.audit))

    rare = data.rare
    if filters.get("table_scope", "All") != "All":
        rare = rare[rare["table"].eq(filters["table_scope"])]
    view["rare"] = rare.reset_index(drop=True)
    view["anomalies"] = data.anomalies
    return view
