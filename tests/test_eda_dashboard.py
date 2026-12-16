"""Tests for the STATS19 2025 EDA dashboard."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "src" / "08_eda_dashboard"
if str(MODULE) not in sys.path:
    sys.path.insert(0, str(MODULE))

import charts  # noqa: E402
import components as comp  # noqa: E402
import data_loader as dl  # noqa: E402
import metrics as m  # noqa: E402
from dash import dcc, html  # noqa: E402
from fallback_data import FALLBACK  # noqa: E402
import app as dash_app  # noqa: E402
import layout as dash_layout  # noqa: E402
import render as dash_render  # noqa: E402

SNAKE_CASE = re.compile(r"[a-z0-9]+_[a-z0-9]+")


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def log_text() -> str:
    return (ROOT / "docs/EDA_log.md").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def collisions() -> pd.DataFrame:
    return pd.read_parquet(ROOT / "data/processed/collisions_clean.parquet")


@pytest.fixture(scope="module")
def vehicles() -> pd.DataFrame:
    return pd.read_parquet(ROOT / "data/processed/vehicles_clean.parquet")


@pytest.fixture(scope="module")
def casualties() -> pd.DataFrame:
    return pd.read_parquet(ROOT / "data/processed/casualties_clean.parquet")


@pytest.fixture(scope="module")
def traffic() -> pd.DataFrame:
    return pd.read_csv(ROOT / "data/raw/external/la_traffic_all_years.csv")


@pytest.fixture(scope="module")
def live_dashboard() -> dl.DashboardData:
    os.environ.pop("EDA_FORCE_FALLBACK", None)
    os.environ.pop("STATS19_PROJECT_ROOT", None)
    os.environ.pop("EDA_DASHBOARD_ROOT", None)
    dl.load_dashboard.cache_clear()
    return dl.load_dashboard(False)


@pytest.fixture(scope="module")
def fallback_dashboard() -> dl.DashboardData:
    dl.load_dashboard.cache_clear()
    return dl.load_dashboard(True)


def default_filters(**overrides):
    filters = {
        "table_scope": "All",
        "decisions": ["Drop", "Flag", "No Action"],
        "min_missing": 0,
        "urban_rural": [],
        "road_classes": [],
        "severities": [],
    }
    filters.update(overrides)
    return filters


# ---------------------------------------------------------------------------
# Markdown parsing
# ---------------------------------------------------------------------------
def test_parse_decisions(log_text: str):
    decisions = m.parse_eda_decisions(log_text)
    assert len(decisions) == 81
    assert decisions["decision"].value_counts().to_dict() == {
        "Drop": 41,
        "Flag": 26,
        "No Action": 14,
    }
    assert decisions["table"].value_counts().to_dict() == {
        "Vehicles": 55,
        "Collisions": 25,
        "Casualties": 1,
    }
    row_018 = decisions.loc[decisions["id"] == "018"].iloc[0]
    assert pd.isna(row_018["pct_missing"])
    assert row_018["column"] == "first_road_number"
    assert row_018["decision"] == "Flag"
    assert decisions["missingness_group"].value_counts().to_dict() == {
        "Historic & 100%-null drops": 33,
        "Structural missingness flagged": 24,
        "Other logged decisions": 21,
        "Derived binary flags": 3,
    }


def test_duplicate_collision_year_is_consolidated_only_for_table(log_text: str):
    decisions = m.parse_eda_decisions(log_text)
    collision_year = decisions[decisions["column"] == "collision_year"]
    assert sorted(collision_year["id"].tolist()) == ["075", "077"]
    deduped, duplicates = m.dedupe_audit_rows(decisions)
    assert duplicates == 1
    assert len(deduped) == 80
    assert int(deduped["column"].eq("collision_year").sum()) == 1
    # The second_road_number rows are distinct decisions and must remain.
    assert len(deduped[deduped["column"] == "second_road_number"]) == 2


def test_parse_anomalies(log_text: str):
    anomalies = m.parse_eda_anomalies(log_text)
    assert len(anomalies) == 2
    by_column = anomalies.set_index("column")
    assert int(by_column.loc["engine_capacity_cc", "count"]) == 1882
    assert int(by_column.loc["age_of_driver", "count"]) == 281
    assert int(anomalies["count"].sum()) == 2163


def test_parse_rare_categories(log_text: str):
    rare = m.parse_rare_categories(log_text)
    assert len(rare) == 56
    assert rare["tier"].value_counts().to_dict() == {
        "Clean": 24,
        "Moderate": 23,
        "Ultra-high": 9,
    }
    assert int(rare["n_rare"].eq(0).sum()) == 24
    assert m.rare_tier(100) == "Ultra-high"
    assert m.rare_tier(99) == "Moderate"
    assert m.rare_tier(0) == "Clean"


def test_human_labels_contain_no_snake_case(log_text: str):
    decisions = m.parse_eda_decisions(log_text)
    rare = m.parse_rare_categories(log_text)
    for value in pd.concat([decisions["column_label"], rare["column_label"]]):
        assert "_" not in str(value)
    assert m.humanize_column("engine_capacity_cc") == "Engine capacity (cc)"
    assert m.humanize_column("lsoa_of_accident_location") == "Collision LSOA"
    assert m.humanize_decision("no action") == "No Action"
    assert m.humanize_table("vehicle") == "Vehicles"


# ---------------------------------------------------------------------------
# Aggregation constants
# ---------------------------------------------------------------------------
def test_class_balance(collisions: pd.DataFrame):
    balance = m.class_balance(collisions)
    assert balance["total"] == 101525
    assert balance["fatal"] == 1453
    assert balance["serious"] == 25191
    assert balance["slight"] == 74881
    assert balance["severe"] == 26644
    assert balance["severe_rate"] == pytest.approx(0.2624378232, rel=1e-6)
    assert balance["slight_rate"] == pytest.approx(0.7375621768, rel=1e-6)


def test_monthly_and_chronological_split(collisions: pd.DataFrame):
    monthly = m.monthly_summary(collisions)
    assert len(monthly) == 12
    assert int(monthly["collisions"].sum()) == 101525
    assert int(monthly["severe"].sum()) == 26644
    assert monthly.loc[monthly["month"] <= 8, "split"].eq("Train").all()
    assert monthly.loc[monthly["month"].isin([9, 10]), "split"].eq("Validation").all()
    assert monthly.loc[monthly["month"].isin([11, 12]), "split"].eq("Test").all()
    assert monthly["month_label"].tolist()[0] == "Jan"
    assert monthly["month_label"].tolist()[-1] == "Dec"


def test_time_heatmap(collisions: pd.DataFrame):
    heatmap = m.time_heatmap(collisions)
    assert len(heatmap) == 168
    assert int(heatmap["collisions"].sum()) == 101525
    assert set(heatmap["day"]) == set(m.DAY_ORDER)
    assert set(heatmap["hour"]) == set(range(24))
    assert heatmap["severe_rate"].between(0, 1).all()


def test_feature_rates(collisions: pd.DataFrame):
    speed = m.feature_rates(collisions, "Speed limit", min_count=30)
    assert len(speed) == 6
    assert speed.iloc[0]["category"] == "60 mph"
    assert speed.iloc[0]["severe_rate"] == pytest.approx(0.36376, abs=1e-4)
    assert int(speed.iloc[0]["collisions"]) == 12709
    for feature in m.FEATURE_SPECS:
        frame = m.feature_rates(collisions, feature, min_count=30)
        assert not frame.empty, feature
        assert frame["collisions"].ge(30).all()
        assert not any("_" in str(cat) for cat in frame["category"])


def test_vehicle_flags_and_rates(vehicles: pd.DataFrame, collisions: pd.DataFrame):
    flags = m.collision_vehicle_flags(vehicles)
    rates = m.vehicle_flag_rates(collisions, flags)
    assert len(rates) == 6
    top = rates.iloc[0]
    assert top["flag"] == "Motorcycle involved"
    assert top["severe_rate"] == pytest.approx(0.38408, abs=1e-4)
    assert int(top["collisions"]) == 16244
    assert top["lift"] == pytest.approx(1.4635, abs=1e-3)
    assert rates["baseline"].iloc[0] == pytest.approx(0.2624378, rel=1e-5)


def test_casualty_summary(casualties: pd.DataFrame):
    summary = m.casualty_summary(casualties)
    assert summary["total"] == 127883
    assert summary["fatal"] == 1538
    assert summary["serious"] == 27758
    assert summary["slight"] == 98587
    assert summary["driver_rider"] == 83976
    assert summary["passenger"] == 23929
    assert summary["pedestrian"] == 19978
    assert summary["distinct_types"] == 22


def test_exposure_merge_and_summary(collisions: pd.DataFrame, traffic: pd.DataFrame):
    exposure = m.compute_exposure(collisions, traffic)
    summary = m.exposure_summary(exposure)
    assert len(exposure) == 207
    assert int(exposure["crashes"].sum()) == 101495
    assert int(exposure["severe"].sum()) == 26640
    assert summary["gb_average"] == pytest.approx(77.769, abs=0.01)
    assert summary["rho"] == pytest.approx(0.445, abs=0.002)
    assert summary["elasticity"] == pytest.approx(0.742, abs=0.003)
    top = exposure.iloc[0]
    assert top["authority"] == "City of London"
    assert top["severe_per_bvkm"] == pytest.approx(925.67, abs=0.5)
    # Code-to-name remaps resolve to the DfT authority names instead of raw codes.
    remapped = exposure[exposure["hw"].isin(["E08000038", "E08000039"])]
    assert set(remapped["authority"]) == {"Barnsley", "Sheffield"}
    assert "Heathrow" not in set(exposure["authority"].astype(str))
    top_rates = [record["authority"] for record in summary["top_rate"][:5]]
    assert top_rates == [
        "City of London",
        "Westminster",
        "Hackney",
        "Southwark",
        "Islington",
    ]


def test_persistence(collisions: pd.DataFrame):
    persistence = m.compute_persistence(collisions)
    assert persistence["eligible_count"] == 320
    assert persistence["top20_count"] == 25
    assert persistence["q1"] == pytest.approx(5.0)
    assert persistence["q2"] == pytest.approx(5.0)
    assert persistence["rho"]["severe_count"] == pytest.approx(0.35294, abs=0.002)
    assert persistence["rho"]["severe_rate"] == pytest.approx(0.17041, abs=0.002)
    assert persistence["rho"]["total"] == pytest.approx(0.62934, abs=0.002)
    assert len(persistence["cells"]) == 320


def test_filter_collisions(collisions: pd.DataFrame):
    rural = m.filter_collisions(collisions, urban_rural=["Rural"])
    assert len(rural) == 34373
    assert rural["urban_or_rural_area_label"].eq("Rural").all()
    fatal = m.filter_collisions(collisions, severities=["Fatal"])
    assert len(fatal) == 1453
    assert fatal["collision_severity_label"].eq("Fatal").all()
    motorway = m.filter_collisions(collisions, road_classes=["Motorway"])
    assert len(motorway) > 0
    assert motorway["first_road_class_label"].eq("Motorway").all()


# ---------------------------------------------------------------------------
# Loader, modes and parity
# ---------------------------------------------------------------------------
def test_live_mode_metadata(live_dashboard: dl.DashboardData):
    assert live_dashboard.mode_kind == "live"
    assert live_dashboard.live_count == len(live_dashboard.sources) == 5
    assert all(source.live for source in live_dashboard.sources)
    assert live_dashboard.forced_fallback is False
    kpis = {item["label"]: item for item in live_dashboard.kpis}
    assert kpis["Collisions analysed"]["value"] == "101,525"
    assert kpis["Severe collisions"]["value"] == "26.2%"
    assert "1,453 fatal" in kpis["Severe collisions"]["sub"]
    assert "25,191 serious" in kpis["Severe collisions"]["sub"]
    assert "74,881 slight" in kpis["Severe collisions"]["sub"]
    assert kpis["Audit decisions"]["value"] == "81"
    assert kpis["Impossible values"]["value"] == "2,163"
    assert "1,882 engine cc" in kpis["Impossible values"]["sub"]
    assert "281 driver age" in kpis["Impossible values"]["sub"]
    assert kpis["Persistent hotspots"]["value"] == "9"
    assert "ARI 0.67" in kpis["Persistent hotspots"]["sub"]


def test_fallback_mode_metadata(fallback_dashboard: dl.DashboardData):
    assert fallback_dashboard.mode_kind == "fallback"
    assert fallback_dashboard.live_count == 0
    assert all(not source.live for source in fallback_dashboard.sources)
    assert fallback_dashboard.collisions is None
    assert "Fallback" in fallback_dashboard.mode_label
    assert fallback_dashboard.kpis[0]["value"] == "101,525"
    assert fallback_dashboard.kpis[1]["value"] == "26.2%"
    assert fallback_dashboard.kpis[2]["value"] == "81"
    assert fallback_dashboard.kpis[3]["value"] == "2,163"
    assert fallback_dashboard.kpis[4]["value"] == "9"


def test_fallback_payload_schema():
    for key in [
        "meta",
        "class_balance",
        "monthly",
        "heatmap",
        "audit",
        "anomalies",
        "rare",
        "feature_rates",
        "vehicle_flag_rates",
        "casualty",
        "exposure",
        "exposure_summary",
        "persistence",
        "hotspots",
        "dbscan",
    ]:
        assert key in FALLBACK, key
    assert len(FALLBACK["monthly"]) == 12
    assert len(FALLBACK["heatmap"]) == 168
    assert len(FALLBACK["audit"]) == 81
    assert len(FALLBACK["rare"]) == 56
    assert len(FALLBACK["exposure"]) == 207
    assert len(FALLBACK["persistence"]["cells"]) == 320
    assert len(FALLBACK["hotspots"]) == 9


def test_live_and_fallback_parity(
    live_dashboard: dl.DashboardData, fallback_dashboard: dl.DashboardData
):
    live = dl.build_view(live_dashboard, default_filters())
    fallback = dl.build_view(fallback_dashboard, default_filters())
    assert live["class_balance"] == fallback["class_balance"]
    assert int(live["monthly"]["collisions"].sum()) == int(
        fallback["monthly"]["collisions"].sum()
    )
    assert int(live["heatmap"]["collisions"].sum()) == int(
        fallback["heatmap"]["collisions"].sum()
    )
    assert len(live["audit"]) == len(fallback["audit"]) == 80
    assert len(live["audit_full"]) == len(fallback["audit_full"]) == 81
    assert live["audit_duplicates"] == fallback["audit_duplicates"] == 1
    assert len(live["rare"]) == len(fallback["rare"]) == 56
    for feature in m.FEATURE_SPECS:
        live_frame = live["feature_rates"][feature]
        fallback_frame = fallback["feature_rates"][feature]
        assert len(live_frame) == len(fallback_frame)
        assert np.allclose(
            live_frame["severe_rate"].to_numpy(),
            fallback_frame["severe_rate"].to_numpy(),
        )
    assert len(live["vehicle_flags"]) == len(fallback["vehicle_flags"]) == 6
    assert np.allclose(
        live["vehicle_flags"]["severe_rate"].to_numpy(),
        fallback["vehicle_flags"]["severe_rate"].to_numpy(),
    )
    assert live["casualty"] == fallback["casualty"]
    for key in ["gb_average", "rho", "elasticity"]:
        assert live["exposure_summary"][key] == pytest.approx(
            fallback["exposure_summary"][key], rel=1e-9
        )
    assert live["persistence"]["eligible_count"] == fallback["persistence"]["eligible_count"] == 320
    assert live["persistence"]["top20_count"] == fallback["persistence"]["top20_count"] == 25
    assert live["persistence"]["rho"]["severe_count"] == pytest.approx(
        fallback["persistence"]["rho"]["severe_count"], rel=1e-9
    )
    assert len(live["hotspots"]) == len(fallback["hotspots"]) == 9
    assert live["dbscan"] == fallback["dbscan"]


def test_sidebar_filters_apply_to_audit_and_views(live_dashboard: dl.DashboardData):
    data = live_dashboard
    view = dl.build_view(
        data,
        default_filters(
            table_scope="Collisions",
            decisions=["Drop"],
            min_missing=90,
        ),
    )
    assert not view["audit"].empty
    assert view["audit"]["table"].eq("Collisions").all()
    assert view["audit"]["decision"].eq("Drop").all()
    assert view["audit"]["pct_missing"].ge(0.90).all()
    assert view["rare"]["table"].eq("Collisions").all()
    assert view["audit_full"].shape[0] >= view["audit"].shape[0]

    filtered = dl.build_view(
        data,
        default_filters(
            urban_rural=["Rural"],
            road_classes=["Motorway"],
            severities=["Fatal"],
        ),
    )
    assert filtered["filtered"] is True
    assert filtered["filtered_count"] > 0
    assert filtered["filtered_count"] < 101525
    assert filtered["class_balance"]["total"] == filtered["filtered_count"]
    assert filtered["class_balance"]["fatal"] == filtered["filtered_count"]
    assert filtered["exposure"]["crashes"].sum() == filtered["filtered_count"]


def test_fallback_ignores_road_filters(fallback_dashboard: dl.DashboardData):
    data = fallback_dashboard
    view = dl.build_view(
        data,
        default_filters(urban_rural=["Rural"], severities=["Fatal"]),
    )
    assert view["filtered"] is False
    assert view["class_balance"]["total"] == 101525
    # Audit filters still work because the decision log snapshot is embedded.
    scoped = dl.build_view(data, default_filters(table_scope="Vehicles", decisions=["Flag"]))
    assert scoped["audit"]["table"].eq("Vehicles").all()
    assert scoped["audit"]["decision"].eq("Flag").all()


def test_missing_sources_fall_back_independently(tmp_path, monkeypatch, log_text):
    (tmp_path / "docs").mkdir(parents=True)
    (tmp_path / "data/processed").mkdir(parents=True)
    (tmp_path / "docs/EDA_log.md").write_text(log_text, encoding="utf-8")
    monkeypatch.setenv("STATS19_PROJECT_ROOT", str(tmp_path))
    monkeypatch.delenv("EDA_FORCE_FALLBACK", raising=False)
    dl.load_dashboard.cache_clear()
    try:
        data = dl.load_dashboard(False)
        assert data.mode_kind == "partial"
        assert data.live_count == 1
        assert data.collisions is None
        assert data.sources[0].live is False
        assert data.sources[3].live is True
        assert len(data.audit) == 81
        assert data.base_view["class_balance"]["total"] == 101525
        assert "Partial live data" in data.mode_label
    finally:
        dl.load_dashboard.cache_clear()


def test_force_fallback_env_overrides_live_files(monkeypatch):
    monkeypatch.setenv("EDA_FORCE_FALLBACK", "1")
    dl.load_dashboard.cache_clear()
    try:
        data = dl.load_dashboard()
        assert data.mode_kind == "fallback"
        assert "forced preview" in data.mode_label
        assert data.collisions is None
    finally:
        dl.load_dashboard.cache_clear()
        monkeypatch.delenv("EDA_FORCE_FALLBACK", raising=False)


# ---------------------------------------------------------------------------
# Charts and label contract
# ---------------------------------------------------------------------------
def _all_charts(view: dict) -> dict[str, charts.Chart]:
    baseline = float(view["class_balance"]["severe_rate"])
    return {
        "class": charts.class_balance_chart(view["class_balance"]),
        "monthly": charts.monthly_chart(view["monthly"], baseline),
        "heat_rate": charts.time_heatmap_chart(view["heatmap"], "rate"),
        "heat_count": charts.time_heatmap_chart(view["heatmap"], "count"),
        "persistence": charts.persistence_chart(view["persistence"]),
        "missingness": charts.missingness_chart(view["audit_full"]),
        "rare": charts.rare_chart(view["rare"]),
        "feature": charts.feature_chart(
            view["feature_rates"]["Speed limit"], "Speed limit", baseline
        ),
        "vehicle": charts.vehicle_flags_chart(
            view["vehicle_flags"], float(view["vehicle_baseline"])
        ),
        "casualty": charts.casualty_chart(view["casualty"]),
        "map": charts.hotspot_map(view["hotspots"]),
        "exposure_rate": charts.exposure_chart(
            view["exposure"], "rate", view["exposure_summary"]
        ),
        "exposure_raw": charts.exposure_chart(
            view["exposure"], "raw", view["exposure_summary"]
        ),
        "exposure_scatter": charts.exposure_scatter_chart(
            view["exposure"], view["exposure_summary"]
        ),
    }


@pytest.mark.parametrize("mode", ["live", "fallback"])
def test_every_chart_has_takeaway_and_clean_labels(mode, live_dashboard, fallback_dashboard):
    data = live_dashboard if mode == "live" else fallback_dashboard
    view = dl.build_view(data, default_filters())
    chart_map = _all_charts(view)
    assert len(chart_map) == 14
    for name, chart in chart_map.items():
        assert chart.figure.data, name
        assert len(chart.takeaway) > 20, name
        assert not SNAKE_CASE.search(chart.takeaway), f"{name}: {chart.takeaway}"
        layout = chart.figure.layout
        texts = [
            layout.title.text or "",
            layout.xaxis.title.text or "",
            layout.yaxis.title.text or "",
        ]
        for text in texts:
            assert not SNAKE_CASE.search(text), f"{name}: {text}"
        for trace in chart.figure.data:
            if getattr(trace, "name", None):
                assert not SNAKE_CASE.search(str(trace.name))


def test_specific_chart_contracts(live_dashboard: dl.DashboardData):
    view = dl.build_view(live_dashboard, default_filters())
    baseline = view["class_balance"]["severe_rate"]
    chart_map = _all_charts(view)

    class_chart = chart_map["class"].figure
    assert class_chart.data[0].type == "pie"
    assert class_chart.data[0].hole == 0.63
    assert list(class_chart.data[0].values) == [1453, 25191, 74881]

    missing = chart_map["missingness"].figure
    assert len(missing.data) == 3
    assert sum(sum(trace.x) for trace in missing.data) == 81

    rare = chart_map["rare"].figure
    assert rare.layout.xaxis.type == "log"
    assert len(rare.data[0].y) == 56
    assert len(set(rare.data[0].marker.color)) == 3
    rare_take = chart_map["rare"].takeaway
    assert "9 columns" in rare_take
    assert "24 of 56" in rare_take

    feature = chart_map["feature"]
    assert feature.figure.data[1].mode == "markers+text"
    assert any(
        "National 26.2% severe" in (annotation.text or "")
        for annotation in feature.figure.layout.annotations
    )
    assert any("n=" in str(text) for text in feature.figure.data[1].text)
    # Benchmark is drawn as a vertical line shape with x0 == x1 == baseline.
    assert any(
        shape.x0 is not None
        and shape.x1 is not None
        and abs(float(shape.x0) - float(shape.x1)) < 1e-9
        and abs(float(shape.x0) - baseline) < 1e-9
        for shape in feature.figure.layout.shapes
    )

    vehicle = chart_map["vehicle"].figure
    assert len(vehicle.data[0].y) == 6
    assert vehicle.data[0].y[-1] == "Motorcycle involved"
    assert "38.4%" in chart_map["vehicle"].takeaway

    casualty = chart_map["casualty"].figure
    assert casualty.data[0].type == "pie"
    assert list(casualty.data[0].values) == [83976, 23929, 19978]
    assert "EDA-only" in chart_map["casualty"].figure.layout.title.text

    hotspot = chart_map["map"].figure
    assert len(hotspot.data[0].lat) == 9
    assert "Central Westminster" in chart_map["map"].takeaway

    rate_chart = chart_map["exposure_rate"]
    raw_chart = chart_map["exposure_raw"]
    assert rate_chart.figure.layout.title.text != raw_chart.figure.layout.title.text
    assert "per billion" in rate_chart.figure.layout.title.text.lower()
    assert "raw" in raw_chart.figure.layout.title.text.lower()
    assert rate_chart.figure.data[0].error_x.array is not None
    assert raw_chart.figure.data[0].error_x.array is None
    assert rate_chart.figure.data[0].y[-1] == "City of London"
    assert len(rate_chart.figure.data[0].y) == 12
    assert len(raw_chart.figure.data[0].y) == 12
    # Shared rank correlation badge is available to the UI.
    assert live_dashboard.base_view["exposure_summary"]["rho"] == pytest.approx(0.445, abs=0.002)
    dbscan = live_dashboard.base_view["dbscan"]
    assert dbscan == {"clusters": 21, "top5_severe": 138, "ari": 0.67, "eps_m": 300, "min_samples": 10}


# ---------------------------------------------------------------------------
# Dash layout, tabs and callbacks
# ---------------------------------------------------------------------------
def _walk(component):
    yield component
    children = getattr(component, "children", None)
    if isinstance(children, (list, tuple)):
        for child in children:
            if hasattr(child, "_prop_names"):
                yield from _walk(child)
    elif hasattr(children, "_prop_names"):
        yield from _walk(children)


def _components(tree, kind):
    return [component for component in _walk(tree) if isinstance(component, kind)]


def _by_id(tree, element_id):
    for component in _walk(tree):
        if getattr(component, "id", None) == element_id:
            return component
    raise AssertionError(f"component not found: {element_id}")


def _all_text(tree) -> str:
    texts: list[str] = []
    for component in _walk(tree):
        children = getattr(component, "children", None)
        if isinstance(children, str):
            texts.append(children)
        elif isinstance(children, (list, tuple)):
            texts.extend(item for item in children if isinstance(item, str))
    return "\n".join(texts)


def test_dash_routes_respond(live_dashboard):
    client = dash_app.server.test_client()
    index = client.get("/")
    assert index.status_code == 200
    assert b"STATS19" in index.data
    layout_response = client.get("/_dash-layout")
    assert layout_response.status_code == 200
    assert layout_response.get_json()
    dependencies = client.get("/_dash-dependencies")
    assert dependencies.status_code == 200
    assert len(dependencies.get_json()) >= 8


def test_layout_has_five_tabs_and_controls(live_dashboard):
    tree = dash_layout.build_layout(live_dashboard)
    tabs = _components(tree, dcc.Tabs)
    assert len(tabs) == 1
    assert [tab.label for tab in tabs[0].children] == [
        "Overview",
        "Data quality",
        "Rare categories",
        "Risk drivers",
        "Hotspots",
    ]
    expected_ids = {
        "table-scope",
        "decisions",
        "min-missing",
        "live-filters",
        "urban-rural",
        "road-class",
        "severity",
        "tabs",
        "tab-content",
        "tab-loading",
        "kpi-strip",
        "filter-status",
        "filters-panel",
        "filters-toggle",
        "filters-reset",
        "heat-metric-store",
        "feature-store",
        "exposure-store",
        "audit-search-store",
        "rare-search-store",
    }
    actual_ids = {
        getattr(component, "id", None)
        for component in _walk(tree)
        if getattr(component, "id", None)
    }
    assert expected_ids <= actual_ids
    assert len(_components(tree, dcc.Graph)) == 4
    live_filters = _by_id(tree, "live-filters")
    assert live_filters.style.get("display") != "none"


def test_fallback_layout_hides_live_filters(fallback_dashboard):
    tree = dash_layout.build_layout(fallback_dashboard)
    live_filters = _by_id(tree, "live-filters")
    assert live_filters.style.get("display") == "none"
    text = _all_text(tree)
    assert "Fallback snapshot" in text
    assert "fallback mode" in text
    assert len(_components(tree, dcc.Graph)) == 4


def test_every_tab_renders_expected_chart_count(live_dashboard, fallback_dashboard):
    expected = {
        "target": 4,
        "audit": 1,
        "rare": 1,
        "drivers": 3,
        "hotspots": 3,
    }
    for data in (live_dashboard, fallback_dashboard):
        view = dl.build_view(data, default_filters())
        counts = {}
        for tab in expected:
            tree = dash_render.render_tab(tab, view, dash_render.DEFAULT_UI)
            counts[tab] = len(_components(tree, dcc.Graph))
        assert counts == expected
        assert sum(counts.values()) == 12


def test_callbacks_are_registered():
    registered = "\n".join(dash_app.app.callback_map)
    for expected in [
        "tab-content.children",
        "kpi-strip.children",
        "filter-status.children",
        "heatmap-graph.figure",
        "feature-graph.figure",
        "exposure-graph.figure",
        "audit-table-container.children",
        "rare-table-container.children",
        "audit-download.data",
        "rare-download.data",
    ]:
        assert expected in registered, expected


def test_every_sidebar_filter_is_an_input_to_the_refresh_callback():
    spec = next(
        value
        for key, value in dash_app.app.callback_map.items()
        if key.startswith("..tab-content.children")
    )
    input_ids = {item["id"] for item in spec["inputs"]}
    assert {
        "tabs",
        "table-scope",
        "decisions",
        "min-missing",
        "urban-rural",
        "road-class",
        "severity",
    } <= input_ids
    output_ids = {str(output.component_id) for output in spec["output"]}
    assert {"tab-content", "kpi-strip", "filter-status"} <= output_ids

    reset = next(
        value
        for key, value in dash_app.app.callback_map.items()
        if key.startswith("..table-scope.value")
    )
    assert any(item.component_id == "filters-reset" for item in reset["raw_inputs"])
    assert {
        str(output.component_id) for output in reset["output"]
    } == {
        "table-scope",
        "decisions",
        "min-missing",
        "urban-rural",
        "road-class",
        "severity",
    }

    toggle = dash_app.app.callback_map["filters-panel.className"]
    assert any(item.component_id == "filters-toggle" for item in toggle["raw_inputs"])


def test_kpis_track_the_filtered_view(live_dashboard):
    filters = default_filters(severities=["Fatal"])
    view = dl.build_view(live_dashboard, filters)
    kpis = {
        item["label"]: item for item in dl.kpis_for_view(live_dashboard, view, filters)
    }
    assert kpis["Collisions analysed"]["value"] == "1,453"
    assert kpis["Severe collisions"]["value"] == "100.0%"
    assert "Filtered from 101,525" in kpis["Collisions analysed"]["sub"]
    assert "1,453 fatal" in kpis["Severe collisions"]["sub"]

    status = comp.filter_status_html(
        filters,
        live_collisions=True,
        filtered_count=view["filtered_count"],
        total_count=101525,
    )
    assert "1 active filter" in status
    assert "Severity · Fatal" in status
    assert "1,453" in status


def test_default_kpis_match_the_loaded_payload(live_dashboard):
    view = dl.build_view(live_dashboard, default_filters())
    assert dl.kpis_for_view(live_dashboard, view, default_filters()) == live_dashboard.kpis


def test_fallback_filter_status_explains_missing_road_filters(fallback_dashboard):
    filters = default_filters()
    view = dl.build_view(fallback_dashboard, filters)
    status = comp.filter_status_html(
        filters,
        live_collisions=False,
        filtered_count=view["filtered_count"],
        total_count=101525,
    )
    assert "fallback mode" in status
    assert "No filters applied" in status


def test_audit_filters_change_the_audit_kpi(live_dashboard):
    filters = default_filters(
        table_scope="Collisions",
        decisions=["Drop"],
        min_missing=90,
    )
    view = dl.build_view(live_dashboard, filters)
    kpis = {
        item["label"]: item for item in dl.kpis_for_view(live_dashboard, view, filters)
    }
    assert kpis["Audit decisions"]["value"] == f"{len(view['audit_full']):,}"
    assert "drop" in kpis["Audit decisions"]["sub"]
    assert "0 flag" in kpis["Audit decisions"]["sub"]


def test_filtered_persistence_handles_an_empty_grid(live_dashboard):
    filters = default_filters(severities=["Fatal"])
    view = dl.build_view(live_dashboard, filters)
    tree = dash_render.render_tab("target", view, dash_render.DEFAULT_UI)
    text = _all_text(tree)
    assert "+nan" not in text
    assert "No persistence comparison in this slice" in text


def test_audit_search_caption_and_markup(live_dashboard):
    view = dl.build_view(live_dashboard, default_filters())
    table = dash_render.filtered_audit(view, "engine")
    assert len(table) == 2
    caption = dash_render.audit_caption_html(view, table)
    assert "Showing 2 of 80 rows" in caption
    assert "duplicate" in caption
    assert "collision_year" in caption
    markup = comp.audit_table_html(table)
    assert "progress-fill" in markup
    assert "pill " in markup
    assert "engine_capacity_cc" in markup
    assert "engine" in markup.lower()


def test_rare_search_filters_table(live_dashboard):
    view = dl.build_view(live_dashboard, default_filters())
    table = dash_render.filtered_rare(view, "Ultra-high")
    assert not table.empty
    assert table["tier"].eq("Ultra-high").all()
    caption = dash_render.rare_caption_html(view, table)
    assert f"Showing {len(table)} of 56 rare-category rows" in caption

