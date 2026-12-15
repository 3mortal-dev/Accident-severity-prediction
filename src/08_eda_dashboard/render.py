"""Dash component trees for each EDA tab."""

from __future__ import annotations

from typing import Any

import pandas as pd
from dash import dcc, html

import charts
import components as c
import metrics as m

DEFAULT_UI = {
    "heat_metric": "rate",
    "feature": "Speed limit",
    "exposure_mode": "rate",
    "audit_search": "",
    "rare_search": "",
}

PLOT_CONFIG = {"displayModeBar": False, "responsive": True}

HEAT_OPTIONS = [
    {"label": "Severe share", "value": "rate"},
    {"label": "Collision count", "value": "count"},
]
EXPOSURE_OPTIONS = [
    {"label": "Per billion vehicle-km", "value": "rate"},
    {"label": "Raw severe counts", "value": "raw"},
]


def raw(markup: str, class_name: str | None = None, element_id: str | None = None) -> dcc.Markdown:
    """Inject a trusted HTML string produced by :mod:`components`."""
    props: dict[str, Any] = {
        "children": c.compact_html(markup),
        "dangerously_allow_html": True,
    }
    if class_name:
        props["className"] = class_name
    if element_id:
        props["id"] = element_id
    return dcc.Markdown(**props)


def chart_card(
    chart: charts.Chart,
    *,
    graph_id: str | None = None,
    takeaway_id: str | None = None,
    prefix: str | None = None,
) -> html.Div:
    height = int(getattr(chart.figure.layout, "height", None) or 380)
    children: list[Any] = []
    if prefix:
        children.append(raw(prefix, "chart-prefix"))
    graph_props: dict[str, Any] = {
        "figure": chart.figure,
        "config": PLOT_CONFIG,
        "className": "dash-graph",
        "style": {"height": f"{height}px", "width": "100%"},
    }
    if graph_id:
        graph_props["id"] = graph_id
    children.append(dcc.Graph(**graph_props))
    children.append(raw(c.takeaway_html(chart.takeaway), element_id=takeaway_id))
    return html.Div(children, className="chart-card")


def stat_card(label: str, value: str, body: str, kind: str = "teal") -> html.Div:
    return raw(c.callout_html(label, body, kind=kind, big=value))


def section(kicker: str, title: str, sub: str | None = None) -> html.Div:
    return raw(c.section_html(kicker, title, sub))


def rule() -> html.Hr:
    return html.Hr(className="dash-rule")


def heading(text: str) -> html.H3:
    return html.H3(text, className="dash-h3")


def grid(children: list[Any], class_name: str = "grid-2") -> html.Div:
    return html.Div(children, className=f"grid {class_name}")


def stack(children: list[Any]) -> html.Div:
    return html.Div(children, className="stack")


def control_row(label: str, child: Any) -> html.Div:
    """Label a local tab control without stealing the component id."""
    return html.Div(
        [html.Span(label, className="inline-label"), child],
        className="inline-control",
    )


def search_box(element_id: str, value: str, placeholder: str) -> html.Div:
    return html.Div(
        [
            html.Span("⌕", className="search-icon", **{"aria-hidden": "true"}),
            dcc.Input(
                id=element_id,
                type="text",
                value=value,
                debounce=True,
                placeholder=placeholder,
                className="dash-input",
            ),
        ],
        className="search-wrap",
    )


def _tier_counts(rare: pd.DataFrame) -> pd.Series:
    return rare["tier"].value_counts() if not rare.empty else pd.Series(dtype=int)


# ---------------------------------------------------------------------------
# Tab 1 — target and temporal stability
# ---------------------------------------------------------------------------
def _rho(persistence: dict[str, Any], key: str) -> float | None:
    value = persistence.get("rho", {}).get(key)
    if value is None or pd.isna(value):
        return None
    return float(value)


def render_target_tab(view: dict[str, Any], ui: dict[str, Any]) -> html.Div:
    baseline = float(view["class_balance"].get("severe_rate", 0.0))
    heat_metric = ui.get("heat_metric", "rate")
    split = (
        view["monthly"][["split", "collisions"]]
        .groupby("split", sort=False)["collisions"]
        .sum()
    )
    persistence = view["persistence"]
    severe_rho = _rho(persistence, "severe_count")
    total_rho = _rho(persistence, "total")
    eligible = int(persistence.get("eligible_count", 0))

    rho_pills = " &nbsp; ".join(
        [
            c.pill(
                "ρ severe count n/a"
                if severe_rho is None
                else f"ρ severe count {severe_rho:+.2f}",
                "teal" if severe_rho is not None else "navy",
                plain=True,
            ),
            c.pill(
                "ρ total n/a" if total_rho is None else f"ρ total {total_rho:+.2f}",
                "navy",
                plain=True,
            ),
        ]
    )

    if eligible and severe_rho is not None and total_rho is not None:
        persistence_body = (
            f"Total volume is persistent (ρ ≈ {total_rho:+.2f}), while severe counts "
            f"are only moderately persistent (ρ ≈ {severe_rho:+.2f}). Hotspots are real "
            "concentrations of exposure, not deterministic severity engines."
        )
        persistence_kind = "teal"
        persistence_title = "How to read persistence"
    else:
        persistence_body = (
            "The half-year grid needs at least 10 crashes in each half-year. Relax the "
            "area, road or severity filters to compare persistence in this slice."
        )
        persistence_kind = "amber"
        persistence_title = "No persistence comparison in this slice"

    right_stack = stack(
        [
            raw(rho_pills, "chip-row"),
            stat_card(
                "Eligible grid cells",
                m.format_int(eligible),
                "0.01° cells with at least 10 crashes in both half-years.",
                "navy",
            ),
            stat_card(
                "Top 20% in both halves",
                m.format_int(persistence.get("top20_count", 0)),
                "Severe-count cells that stay in the top quintile across Jan–Jun and Jul–Dec (chance ≈ 12.8).",
                "amber",
            ),
            raw(
                c.callout_html(
                    persistence_title,
                    persistence_body,
                    kind=persistence_kind,
                )
            ),
        ]
    )

    split_cards = []
    for label, kind in zip(
        ["Train · Jan–Aug", "Validation · Sep–Oct", "Test · Nov–Dec"],
        ["teal", "amber", "coral"],
    ):
        part = label.split(" · ")[0]
        split_cards.append(
            stat_card(
                label,
                m.format_int(split.get(part, 0)),
                "Collisions allocated to this chronological block.",
                kind,
            )
        )

    return html.Div(
        [
            section(
                "01 · Target definition",
                "Severe collisions are the minority class — and their temporal signal is real but modest",
                "Fatal + serious is the modelling target. The chart, monthly profile and half-year screen all use the same filtered view.",
            ),
            grid(
                [
                    chart_card(
                        charts.class_balance_chart(view["class_balance"]),
                        graph_id="class-balance-graph",
                    ),
                    chart_card(
                        charts.monthly_chart(view["monthly"], baseline),
                        graph_id="monthly-graph",
                    ),
                ],
                "grid-target",
            ),
            rule(),
            grid(
                [
                    chart_card(
                        charts.persistence_chart(persistence),
                        graph_id="persistence-graph",
                    ),
                    right_stack,
                ],
                "grid-persistence",
            ),
            rule(),
            heading("Weekday × hour heatmap"),
            control_row(
                "Metric",
                dcc.RadioItems(
                    id="heat-metric",
                    options=HEAT_OPTIONS,
                    value=heat_metric,
                    className="dash-radio",
                    labelClassName="dash-radio-label",
                    inputClassName="dash-radio-input",
                ),
            ),
            chart_card(
                charts.time_heatmap_chart(view["heatmap"], metric=heat_metric),
                graph_id="heatmap-graph",
                takeaway_id="heatmap-takeaway",
            ),
            grid(split_cards, "grid-3"),
        ]
    )


# ---------------------------------------------------------------------------
# Search helpers shared with callbacks
# ---------------------------------------------------------------------------
AUDIT_SEARCH_COLUMNS = [
    "id",
    "table",
    "column",
    "column_label",
    "problem",
    "reason",
    "owner",
    "decision",
]
RARE_SEARCH_COLUMNS = [
    "no",
    "table",
    "column",
    "column_label",
    "tier",
    "recommended_action",
    "owner",
]


def _filter_frame(df: pd.DataFrame, search: str, columns: list[str]) -> pd.DataFrame:
    needle = (search or "").strip()
    if not needle or df.empty:
        return df
    mask = pd.Series(False, index=df.index)
    for column in columns:
        if column in df.columns:
            mask |= df[column].fillna("").astype(str).str.contains(
                needle, case=False, regex=False
            )
    return df[mask]


def filtered_audit(view: dict[str, Any], search: str) -> pd.DataFrame:
    return _filter_frame(view["audit"], search, AUDIT_SEARCH_COLUMNS)


def filtered_rare(view: dict[str, Any], search: str) -> pd.DataFrame:
    return _filter_frame(view["rare"], search, RARE_SEARCH_COLUMNS)


def audit_caption_html(view: dict[str, Any], table: pd.DataFrame) -> str:
    caption = (
        f"Showing {len(table):,} of {len(view['audit']):,} rows after sidebar filters and search."
    )
    note = ""
    if view.get("audit_duplicates"):
        note = (
            f'<span class="caption-note">{view["audit_duplicates"]} duplicate '
            f"<code>collision_year</code> decision was consolidated in this table; "
            f"the KPI still counts all {view['audit_total_logged']} logged decisions.</span>"
        )
    return f'<div class="dash-caption">{caption}{note}</div>'


def rare_caption_html(view: dict[str, Any], table: pd.DataFrame) -> str:
    return (
        f'<div class="dash-caption">Showing {len(table):,} of '
        f'{len(view["rare"]):,} rare-category rows.</div>'
    )


# ---------------------------------------------------------------------------
# Tab 2 — data quality and column audit
# ---------------------------------------------------------------------------
def render_audit_tab(view: dict[str, Any], ui: dict[str, Any]) -> html.Div:
    full_audit = view.get("audit_full", view["audit"])
    decision_counts = full_audit["decision"].value_counts()
    anomaly = view["anomalies"]
    impossible = int(anomaly["count"].sum()) if not anomaly.empty else 0
    search = ui.get("audit_search", "")
    table = filtered_audit(view, search)

    anomalies_payload = []
    if not anomaly.empty:
        for _, row in anomaly.iterrows():
            label = m.humanize_column(row.get("column"))
            anomalies_payload.append(
                {
                    "icon": "⚠",
                    "label": label,
                    "value": m.format_int(row.get("count", 0)),
                    "text": (
                        f"{c._safe(str(row.get('finding', 'Impossible value')))} — "
                        f"{c._safe(str(row.get('detail', '')))}. "
                        f"Raw field <code>{c._safe(str(row.get('column', '')))}</code>."
                    ),
                }
            )
    anomalies_payload.append(
        {
            "icon": "Σ",
            "label": "Total impossible values",
            "value": m.format_int(impossible),
            "text": "1,882 engine-capacity values above 10,000 cc and 281 driver ages below 10. Both are capacity / plausibility errors, not natural missingness.",
        }
    )

    return html.Div(
        [
            section(
                "02 · Data quality",
                "Eighty-one logged decisions make missingness an explicit contract",
                "Drop, flag or keep every audited column. The table is searchable, keeps full reasons, and exports exactly what you see.",
            ),
            grid(
                [
                    stat_card(
                        "Drop",
                        m.format_int(decision_counts.get("Drop", 0)),
                        "Columns removed or replaced by a derived feature.",
                        "coral",
                    ),
                    stat_card(
                        "Flag",
                        m.format_int(decision_counts.get("Flag", 0)),
                        "Structural missingness handled after the train-test split.",
                        "amber",
                    ),
                    stat_card(
                        "No action",
                        m.format_int(decision_counts.get("No Action", 0)),
                        "Kept with an explicit missing category.",
                        "navy",
                    ),
                    stat_card(
                        "Impossible values",
                        m.format_int(impossible),
                        "Engine capacity above 10,000 cc plus driver age below 10.",
                        "coral",
                    ),
                ],
                "grid-4",
            ),
            chart_card(
                charts.missingness_chart(full_audit),
                graph_id="missingness-graph",
            ),
            raw(c.anomaly_cards_html(anomalies_payload)),
            heading("Search the decision log"),
            search_box(
                "audit-search",
                search,
                "Try a column, reason, owner or decision ID…",
            ),
            html.Div(
                id="audit-caption",
                children=raw(audit_caption_html(view, table)),
            ),
            html.Div(
                id="audit-table-container",
                children=[raw(c.audit_table_html(table))],
            ),
            html.Div(
                [
                    html.Button(
                        "Download filtered audit CSV",
                        id="audit-download-btn",
                        className="dash-button",
                        n_clicks=0,
                    ),
                    dcc.Download(id="audit-download"),
                ],
                className="download-row",
            ),
        ]
    )


# ---------------------------------------------------------------------------
# Tab 3 — rare categories and high cardinality
# ---------------------------------------------------------------------------
def render_rare_tab(view: dict[str, Any], ui: dict[str, Any]) -> html.Div:
    rare = view["rare"]
    counts = _tier_counts(rare)
    search = ui.get("rare_search", "")
    table = filtered_rare(view, search)

    definitions = [
        ("Ultra-high · ≥100 rare values", "Ultra-high", "Drop, hash or exclude before modelling.", "coral"),
        ("Moderate · 1–99 rare values", "Moderate", "Group rare levels into an explicit “Other” bucket.", "amber"),
        ("Clean · 0 rare values", "Clean", "No rare-category action required.", "teal"),
    ]
    tier_cards = [
        stat_card(label, m.format_int(counts.get(tier, 0)), body, kind)
        for label, tier, body, kind in definitions
    ]

    return html.Div(
        [
            section(
                "03 · Cardinality control",
                "Rare categories cluster in geography and identifiers — not in the modelling features",
                "The 56-row rare-category audit uses a log scale so zero-rare columns remain visible at the baseline.",
            ),
            grid(tier_cards, "grid-3"),
            chart_card(charts.rare_chart(rare), graph_id="rare-graph"),
            search_box(
                "rare-search",
                search,
                "Column, table, tier or owner…",
            ),
            html.Div(
                id="rare-caption",
                children=raw(rare_caption_html(view, table)),
            ),
            html.Div(
                id="rare-table-container",
                children=[raw(c.rare_table_html(table))],
            ),
            html.Div(
                [
                    html.Button(
                        "Download filtered rare-category CSV",
                        id="rare-download-btn",
                        className="dash-button",
                        n_clicks=0,
                    ),
                    dcc.Download(id="rare-download"),
                ],
                className="download-row",
            ),
        ]
    )


# ---------------------------------------------------------------------------
# Tab 4 — road, environment and vehicle risk drivers
# ---------------------------------------------------------------------------
def render_drivers_tab(view: dict[str, Any], ui: dict[str, Any]) -> html.Div:
    baseline = float(view["class_balance"].get("severe_rate", 0.0))
    feature = ui.get("feature", "Speed limit")
    if feature not in m.FEATURE_SPECS:
        feature = "Speed limit"
    frame = view["feature_rates"].get(feature, pd.DataFrame())
    casualty = view["casualty"]

    return html.Div(
        [
            section(
                "04 · Risk drivers",
                "Severe share rises sharply with speed, darkness and two-wheel exposure",
                "Choose a road/environment feature, then compare vehicle-presence flags with the EDA-only casualty split.",
            ),
            control_row(
                "Feature",
                dcc.Dropdown(
                    id="feature-select",
                    options=[{"label": name, "value": name} for name in m.FEATURE_SPECS],
                    value=feature,
                    clearable=False,
                    className="dash-dropdown feature-dropdown",
                ),
            ),
            chart_card(
                charts.feature_chart(frame, feature, baseline),
                graph_id="feature-graph",
                takeaway_id="feature-takeaway",
            ),
            grid(
                [
                    chart_card(
                        charts.vehicle_flags_chart(
                            view["vehicle_flags"], float(view["vehicle_baseline"])
                        ),
                        graph_id="vehicle-graph",
                        prefix=c.pill("vehicle flags · collision-level", "teal"),
                    ),
                    chart_card(
                        charts.casualty_chart(view["casualty"]),
                        graph_id="casualty-graph",
                        prefix=c.pill("EDA-only · excluded from modelling", "coral"),
                    ),
                ],
                "grid-drivers",
            ),
            rule(),
            grid(
                [
                    stat_card(
                        "National severe share",
                        m.format_pct(baseline),
                        "Benchmark line used by the lollipop and vehicle charts.",
                        "navy",
                    ),
                    stat_card(
                        "Casualty records",
                        m.format_int(casualty.get("total", 0)),
                        "Post-outcome table analysed for description only; it is excluded from the modelling pipeline.",
                        "amber",
                    ),
                    stat_card(
                        "Observed casualty types",
                        m.format_int(casualty.get("distinct_types", 0)),
                        "Distinct non-null types in the cleaned extract; the guide’s coding table lists 33 possible codes.",
                        "teal",
                    ),
                ],
                "grid-3",
            ),
        ]
    )


# ---------------------------------------------------------------------------
# Tab 5 — hotspots and traffic exposure
# ---------------------------------------------------------------------------
def render_hotspots_tab(view: dict[str, Any], ui: dict[str, Any]) -> html.Div:
    dbscan = view["dbscan"]
    summary = view["exposure_summary"]
    rho = float(summary.get("rho", float("nan")))
    exposure_mode = ui.get("exposure_mode", "rate")
    exposure = view["exposure"]
    league = exposure.nlargest(15, "severe_per_bvkm").copy() if not exposure.empty else exposure

    return html.Div(
        [
            section(
                "05 · Spatial hotspots",
                "Nine areas survive the half-year persistence check — but vehicle-km is an imperfect denominator",
                "The grid is the reporting unit, DBSCAN is the corridor sanity check, and traffic exposure tests whether density simply reflects volume.",
            ),
            chart_card(charts.hotspot_map(view["hotspots"]), graph_id="hotspot-map"),
            grid(
                [
                    stat_card(
                        "DBSCAN cross-check",
                        f"ARI {dbscan.get('ari', 0):.2f}",
                        f"{dbscan.get('clusters', 0)} clusters at {dbscan.get('eps_m', 0)} m / "
                        f"{dbscan.get('min_samples', 0)} samples; the top five hold "
                        f"{dbscan.get('top5_severe', 0)} severe crashes.",
                        "navy",
                    ),
                    html.Div(
                        [
                            raw(
                                c.pill(f"ρ raw vs adjusted {rho:+.2f}", "teal", plain=True),
                                "chip-row",
                            ),
                            html.P(
                                "Spearman rank correlation between raw severe counts and severe "
                                "crashes per billion vehicle-km across the 207 matched authorities — "
                                "exposure adjustment reorders the league table.",
                                className="dash-caption",
                            ),
                        ],
                        className="stack",
                    ),
                    raw(
                        c.callout_html(
                            "Exposure reorders the league table",
                            f"Raw severe counts and per-vehicle-km rates correlate only moderately (ρ ≈ {rho:+.2f}). Dense authorities rank higher once "
                            "traffic volume is divided out; the adjustment is not a cosmetic relabelling.",
                            kind="teal",
                        )
                    ),
                ],
                "grid-hotspots",
            ),
            heading("The nine named hotspots"),
            raw(c.hotspot_table_html(view["hotspots"])),
            rule(),
            section(
                "Exposure",
                "Counts or rates? The denominator changes the ranking",
                "Toggle between raw severe counts and severe crashes per billion vehicle-km. Error bars show Poisson uncertainty.",
            ),
            control_row(
                "Denominator",
                dcc.RadioItems(
                    id="exposure-mode",
                    options=EXPOSURE_OPTIONS,
                    value=exposure_mode,
                    className="dash-radio",
                    labelClassName="dash-radio-label",
                    inputClassName="dash-radio-input",
                ),
            ),
            chart_card(
                charts.exposure_chart(exposure, exposure_mode, summary),
                graph_id="exposure-graph",
                takeaway_id="exposure-takeaway",
            ),
            grid(
                [
                    chart_card(
                        charts.exposure_scatter_chart(exposure, summary),
                        graph_id="exposure-scatter",
                    ),
                    stack(
                        [
                            raw(
                                c.callout_html(
                                    "Denominator caveat",
                                    "Vehicle-km counts motor traffic only. Walking and cycling exposure appear in the numerator but not the denominator, "
                                    "so central London’s per-vehicle-km rate is inflated — an overstatement, not a floor. The denominator is also a modelled "
                                    "authority-level estimate, and 2025 traffic and STATS19 figures are provisional.",
                                    kind="amber",
                                )
                            ),
                            stat_card(
                                "GB average",
                                f"{summary.get('gb_average', 0):,.0f}",
                                "Severe crashes per billion vehicle-km across the matched highway authorities.",
                                "amber",
                            ),
                        ]
                    ),
                ],
                "grid-exposure",
            ),
            html.Details(
                [
                    html.Summary("Exposure league table · top 15 by adjusted rate"),
                    raw(c.league_table_html(league)),
                ],
                className="dash-expander",
            ),
        ]
    )


def render_tab(tab: str, view: dict[str, Any], ui: dict[str, Any]) -> html.Div:
    ui = {**DEFAULT_UI, **(ui or {})}
    if tab == "audit":
        return render_audit_tab(view, ui)
    if tab == "rare":
        return render_rare_tab(view, ui)
    if tab == "drivers":
        return render_drivers_tab(view, ui)
    if tab == "hotspots":
        return render_hotspots_tab(view, ui)
    return render_target_tab(view, ui)
