"""Dash layout: app bar, grouped filters, page header, KPIs and five tabs."""

from __future__ import annotations

from typing import Any

from dash import dcc, html

import components as c
import data_loader as dl
import render
from theme import TEAL

TAB_DEFINITIONS = [
    ("target", "Overview"),
    ("audit", "Data quality"),
    ("rare", "Rare categories"),
    ("drivers", "Risk drivers"),
    ("hotspots", "Hotspots"),
]

DEFAULT_FILTERS = {
    "table_scope": "All",
    "decisions": ["Drop", "Flag", "No Action"],
    "min_missing": 0,
    "urban_rural": [],
    "road_classes": [],
    "severities": [],
}


def _control(label: str, child: Any, help_text: str | None = None) -> html.Div:
    children: list[Any] = [
        html.Label(label, className="control-label"),
        child,
    ]
    if help_text:
        children.append(html.Div(help_text, className="control-help"))
    return html.Div(children, className="control")


def _group(
    title: str,
    children: list[Any],
    *,
    count: str | None = None,
    group_id: str | None = None,
    style: dict[str, str] | None = None,
    note: str | None = None,
) -> html.Div:
    head: list[Any] = [html.Span(title, className="group-title")]
    if count:
        head.append(html.Span(count, className="group-count"))
    body: list[Any] = [html.Div(head, className="group-head"), *children]
    if note:
        body.append(html.Div(note, className="group-note"))
    props: dict[str, Any] = {
        "children": body,
        "className": "filter-group",
    }
    if group_id:
        props["id"] = group_id
    if style is not None:
        props["style"] = style
    return html.Div(**props)


def _appbar(data: dl.DashboardData) -> html.Header:
    live = data.mode_kind == "live"
    mode_class = "mode-pill--live" if live else "mode-pill--snapshot"
    short_mode = "Live data" if live else "Snapshot"
    return html.Header(
        [
            html.Div(
                [
                    html.Div(
                        html.Span("S", className="brand-glyph"),
                        className="brand-mark",
                    ),
                    html.Div(
                        [
                            html.Div("STATS19 Analytics", className="brand-name"),
                            html.Div(
                                "EDA workspace · Great Britain · 2025",
                                className="brand-sub",
                            ),
                        ],
                        className="brand-copy",
                    ),
                ],
                className="brand",
            ),
            html.Div(
                [
                    html.Span(
                        [html.Span(className="mode-dot"), short_mode],
                        className=f"mode-pill {mode_class} appbar-mode",
                        title=data.mode_label,
                    ),
                    html.Button(
                        "Filters",
                        id="filters-toggle",
                        className="filters-toggle",
                        n_clicks=0,
                        title="Open the filter panel",
                    ),
                ],
                className="appbar-actions",
            ),
        ],
        className="appbar",
    )


def _sidebar(data: dl.DashboardData) -> html.Aside:
    live = data.collisions is not None
    road_options = (
        sorted(data.collisions["first_road_class_label"].dropna().astype(str).unique())
        if live
        else []
    )

    table_group = _group(
        "Tables & audit",
        [
            _control(
                "Table scope",
                dcc.Dropdown(
                    id="table-scope",
                    options=[
                        {"label": value, "value": value}
                        for value in ["All", "Collisions", "Vehicles", "Casualties"]
                    ],
                    value="All",
                    clearable=False,
                    className="dash-dropdown",
                ),
                "Applies to the audit, rare-category tables and their CSV exports.",
            ),
            _control(
                "Audit decision",
                dcc.Dropdown(
                    id="decisions",
                    options=[
                        {"label": value, "value": value}
                        for value in ["Drop", "Flag", "No Action"]
                    ],
                    value=["Drop", "Flag", "No Action"],
                    multi=True,
                    className="dash-dropdown",
                ),
                "Narrow the decision log by recommended action.",
            ),
            _control(
                "Minimum missingness (%)",
                dcc.Slider(
                    id="min-missing",
                    min=0,
                    max=100,
                    step=5,
                    value=0,
                    marks={value: str(value) for value in range(0, 101, 25)},
                    tooltip={"placement": "bottom", "always_visible": False},
                    updatemode="mouseup",
                    className="dash-slider",
                ),
                "Hide audit rows below this missing-value share. Blank entries appear only at 0%.",
            ),
        ],
        count="3",
    )

    live_style = {} if live else {"display": "none"}
    collision_group = _group(
        "Collision scope",
        [
            _control(
                "Urban vs rural",
                dcc.Dropdown(
                    id="urban-rural",
                    options=[
                        {"label": value, "value": value}
                        for value in ["Urban", "Rural"]
                    ],
                    value=[],
                    multi=True,
                    placeholder="All areas",
                    className="dash-dropdown",
                ),
            ),
            _control(
                "Road class",
                dcc.Dropdown(
                    id="road-class",
                    options=[
                        {"label": value, "value": value} for value in road_options
                    ],
                    value=[],
                    multi=True,
                    placeholder="All road classes",
                    className="dash-dropdown",
                ),
            ),
            _control(
                "Collision severity",
                dcc.Dropdown(
                    id="severity",
                    options=[
                        {"label": value, "value": value}
                        for value in ["Fatal", "Serious", "Slight"]
                    ],
                    value=[],
                    multi=True,
                    placeholder="All severities",
                    className="dash-dropdown",
                ),
            ),
        ],
        count="3",
        group_id="live-filters",
        style=live_style,
    )

    fallback_note = (
        html.Div(
            "Road, area and severity filters unlock when live collision rows are "
            "connected. This preview runs in fallback mode and uses the verified "
            "embedded aggregate snapshot.",
            className="sidebar-note",
        )
        if not live
        else None
    )

    source_group = _group(
        "Data sources",
        [
            render.raw(c.source_list_html(data)),
            html.Details(
                [
                    html.Summary("About the data mode"),
                    html.P(
                        "Each source resolves independently. Missing parquet, CSV or "
                        "Markdown files are replaced by a frozen, verified aggregate "
                        "snapshot, so the dashboard does not fail on a fresh clone. "
                        "Set EDA_FORCE_FALLBACK=1 to preview the snapshot deliberately.",
                        className="sidebar-caption",
                    ),
                    html.P(
                        "The deployment model and src/07_deployment/app.py are "
                        "untouched; this dashboard is a separate EDA deliverable.",
                        className="sidebar-caption",
                    ),
                ],
                className="dash-expander sidebar-expander",
            ),
        ],
        count=f"{data.live_count}/{len(data.sources)}",
    )

    sidebar_children: list[Any] = [
        html.Div(
            [
                html.Div(
                    [
                        html.Div("Workspace", className="sidebar-eyebrow"),
                        html.Div("Filters", className="sidebar-title"),
                    ]
                ),
                html.Button(
                    "Reset",
                    id="filters-reset",
                    className="reset-button",
                    n_clicks=0,
                    title="Reset every sidebar filter",
                ),
            ],
            className="sidebar-head",
        ),
        html.P(
            "Every control recomputes the active tab, the KPI strip and the filter "
            "summary instantly.",
            className="sidebar-caption",
        ),
        table_group,
        collision_group,
        fallback_note,
        source_group,
    ]
    return html.Aside(
        [child for child in sidebar_children if child is not None],
        id="filters-panel",
        className="sidebar",
    )


def _tabs() -> dcc.Tabs:
    return dcc.Tabs(
        id="tabs",
        value="target",
        children=[
            dcc.Tab(
                label=label,
                value=value,
                className="dash-tab",
                selected_className="dash-tab--selected",
            )
            for value, label in TAB_DEFINITIONS
        ],
        className="dash-tabs",
        parent_className="dash-tabs-parent",
    )


def build_layout(data: dl.DashboardData) -> html.Div:
    initial_view = dl.build_view(data, DEFAULT_FILTERS)
    initial_kpis = dl.kpis_for_view(data, initial_view, DEFAULT_FILTERS)
    initial_status = c.filter_status_html(
        DEFAULT_FILTERS,
        live_collisions=data.collisions is not None,
        filtered_count=int(initial_view.get("filtered_count", 0)),
        total_count=int(
            data.base_view.get("class_balance", {}).get("total", 0) or 0
        ),
    )
    initial_tab = render.render_tab("target", initial_view, render.DEFAULT_UI)

    page = html.Div(
        [
            render.raw(c.page_head_html(data)),
            html.Div(
                id="kpi-strip",
                children=render.raw(c.kpi_strip_html(initial_kpis)),
                className="kpi-strip",
            ),
            html.Div(
                id="filter-status",
                className="filter-status",
                children=render.raw(initial_status),
            ),
            _tabs(),
            dcc.Loading(
                id="tab-loading",
                type="circle",
                color=TEAL,
                delay_show=120,
                className="tab-loading",
                children=html.Div(
                    id="tab-content",
                    children=initial_tab,
                    className="tab-content",
                ),
            ),
            html.Hr(className="dash-rule"),
            html.P(
                "STATS19 2025 EDA dashboard · separate deliverable from the "
                "deployment app · charts use human-readable labels and one-line "
                "analytical takeaways · source values are traceable to "
                "docs/EDA_log.md and docs/hotspots_findings.md.",
                className="dash-caption",
            ),
        ],
        className="page",
    )

    return html.Div(
        [
            _appbar(data),
            html.Div(
                [
                    _sidebar(data),
                    html.Main(page, className="main"),
                ],
                className="app-body",
            ),
            dcc.Store(id="heat-metric-store", data=render.DEFAULT_UI["heat_metric"]),
            dcc.Store(id="feature-store", data=render.DEFAULT_UI["feature"]),
            dcc.Store(id="exposure-store", data=render.DEFAULT_UI["exposure_mode"]),
            dcc.Store(id="audit-search-store", data=render.DEFAULT_UI["audit_search"]),
            dcc.Store(id="rare-search-store", data=render.DEFAULT_UI["rare_search"]),
        ],
        className="app-frame",
    )
