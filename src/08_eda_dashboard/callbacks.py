"""Dash callbacks: filters, tab rendering, local toggles, search and downloads."""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from dash import Input, Output, State, dcc

import charts
import components as c
import data_loader as dl
import render
from layout import DEFAULT_FILTERS


def register_callbacks(app: Any, data: dl.DashboardData) -> None:
    """Register every callback against ``app`` using one loaded data payload."""

    @lru_cache(maxsize=32)
    def cached_view(
        table_scope: str,
        decisions: tuple[str, ...],
        min_missing: float,
        urban_rural: tuple[str, ...],
        road_classes: tuple[str, ...],
        severities: tuple[str, ...],
    ) -> dict[str, Any]:
        return dl.build_view(
            data,
            {
                "table_scope": table_scope,
                "decisions": list(decisions),
                "min_missing": min_missing,
                "urban_rural": list(urban_rural),
                "road_classes": list(road_classes),
                "severities": list(severities),
            },
        )

    def filters_for(
        table_scope: str | None,
        decisions: list[str] | None,
        min_missing: float | None,
        urban_rural: list[str] | None,
        road_classes: list[str] | None,
        severities: list[str] | None,
    ) -> dict[str, Any]:
        return {
            "table_scope": table_scope or "All",
            "decisions": list(decisions or []),
            "min_missing": float(min_missing or 0),
            "urban_rural": list(urban_rural or []),
            "road_classes": list(road_classes or []),
            "severities": list(severities or []),
        }

    def view_for(
        table_scope: str | None,
        decisions: list[str] | None,
        min_missing: float | None,
        urban_rural: list[str] | None,
        road_classes: list[str] | None,
        severities: list[str] | None,
    ) -> dict[str, Any]:
        return cached_view(
            table_scope or "All",
            tuple(sorted(decisions or [])),
            float(min_missing or 0),
            tuple(sorted(urban_rural or [])),
            tuple(sorted(road_classes or [])),
            tuple(sorted(severities or [])),
        )

    filter_inputs = (
        Input("table-scope", "value"),
        Input("decisions", "value"),
        Input("min-missing", "value"),
        Input("urban-rural", "value"),
        Input("road-class", "value"),
        Input("severity", "value"),
    )

    filter_states = (
        State("table-scope", "value"),
        State("decisions", "value"),
        State("min-missing", "value"),
        State("urban-rural", "value"),
        State("road-class", "value"),
        State("severity", "value"),
    )

    def current_status(filters: dict[str, Any], view: dict[str, Any]) -> str:
        return c.filter_status_html(
            filters,
            live_collisions=data.collisions is not None,
            filtered_count=int(view.get("filtered_count", 0)),
            total_count=int(
                data.base_view.get("class_balance", {}).get("total", 0) or 0
            ),
        )

    # ---- Active tab + filters + live KPI/status refresh -------------------
    @app.callback(
        Output("tab-content", "children"),
        Output("kpi-strip", "children"),
        Output("filter-status", "children"),
        Input("tabs", "value"),
        *filter_inputs,
        State("heat-metric-store", "data"),
        State("feature-store", "data"),
        State("exposure-store", "data"),
        State("audit-search-store", "data"),
        State("rare-search-store", "data"),
        prevent_initial_call=True,
    )
    def _refresh_view(
        tab: str | None,
        table_scope: str | None,
        decisions: list[str] | None,
        min_missing: float | None,
        urban_rural: list[str] | None,
        road_classes: list[str] | None,
        severities: list[str] | None,
        heat_metric: str | None,
        feature: str | None,
        exposure_mode: str | None,
        audit_search: str | None,
        rare_search: str | None,
    ) -> tuple[Any, Any, Any]:
        filters = filters_for(
            table_scope,
            decisions,
            min_missing,
            urban_rural,
            road_classes,
            severities,
        )
        view = view_for(
            table_scope,
            decisions,
            min_missing,
            urban_rural,
            road_classes,
            severities,
        )
        ui = {
            "heat_metric": heat_metric or "rate",
            "feature": feature or "Speed limit",
            "exposure_mode": exposure_mode or "rate",
            "audit_search": audit_search or "",
            "rare_search": rare_search or "",
        }
        return (
            render.render_tab(tab or "target", view, ui),
            render.raw(c.kpi_strip_html(dl.kpis_for_view(data, view, filters))),
            render.raw(current_status(filters, view)),
        )

    # ---- Reset every filter to the default slice --------------------------
    @app.callback(
        Output("table-scope", "value"),
        Output("decisions", "value"),
        Output("min-missing", "value"),
        Output("urban-rural", "value"),
        Output("road-class", "value"),
        Output("severity", "value"),
        Input("filters-reset", "n_clicks"),
        prevent_initial_call=True,
    )
    def _reset_filters(n_clicks: int | None) -> tuple[Any, ...]:
        return (
            DEFAULT_FILTERS["table_scope"],
            list(DEFAULT_FILTERS["decisions"]),
            DEFAULT_FILTERS["min_missing"],
            list(DEFAULT_FILTERS["urban_rural"]),
            list(DEFAULT_FILTERS["road_classes"]),
            list(DEFAULT_FILTERS["severities"]),
        )

    # ---- Mobile filter drawer --------------------------------------------
    @app.callback(
        Output("filters-panel", "className"),
        Input("filters-toggle", "n_clicks"),
        prevent_initial_call=True,
    )
    def _toggle_filters(n_clicks: int | None) -> str:
        return "sidebar sidebar--open" if (n_clicks or 0) % 2 else "sidebar"

    # ---- Weekday × hour heatmap ------------------------------------------
    @app.callback(
        Output("heatmap-graph", "figure"),
        Output("heatmap-takeaway", "children"),
        Output("heat-metric-store", "data"),
        Input("heat-metric", "value"),
        *filter_states,
        prevent_initial_call=True,
    )
    def _update_heatmap(
        metric: str | None,
        table_scope: str | None,
        decisions: list[str] | None,
        min_missing: float | None,
        urban_rural: list[str] | None,
        road_classes: list[str] | None,
        severities: list[str] | None,
    ) -> tuple[Any, Any, str]:
        active = metric or "rate"
        view = view_for(
            table_scope,
            decisions,
            min_missing,
            urban_rural,
            road_classes,
            severities,
        )
        chart = charts.time_heatmap_chart(view["heatmap"], metric=active)
        return (
            chart.figure,
            c.takeaway_html(chart.takeaway),
            active,
        )

    # ---- Feature selector -------------------------------------------------
    @app.callback(
        Output("feature-graph", "figure"),
        Output("feature-takeaway", "children"),
        Output("feature-store", "data"),
        Input("feature-select", "value"),
        *filter_states,
        prevent_initial_call=True,
    )
    def _update_feature(
        feature: str | None,
        table_scope: str | None,
        decisions: list[str] | None,
        min_missing: float | None,
        urban_rural: list[str] | None,
        road_classes: list[str] | None,
        severities: list[str] | None,
    ) -> tuple[Any, Any, str]:
        active = feature or "Speed limit"
        view = view_for(
            table_scope,
            decisions,
            min_missing,
            urban_rural,
            road_classes,
            severities,
        )
        baseline = float(view["class_balance"].get("severe_rate", 0.0))
        frame = view["feature_rates"].get(active)
        if frame is None:
            frame = view["feature_rates"].get("Speed limit")
        chart = charts.feature_chart(frame, active, baseline)
        return chart.figure, c.takeaway_html(chart.takeaway), active

    # ---- Exposure mode ----------------------------------------------------
    @app.callback(
        Output("exposure-graph", "figure"),
        Output("exposure-takeaway", "children"),
        Output("exposure-store", "data"),
        Input("exposure-mode", "value"),
        *filter_states,
        prevent_initial_call=True,
    )
    def _update_exposure(
        mode: str | None,
        table_scope: str | None,
        decisions: list[str] | None,
        min_missing: float | None,
        urban_rural: list[str] | None,
        road_classes: list[str] | None,
        severities: list[str] | None,
    ) -> tuple[Any, Any, str]:
        active = mode or "rate"
        view = view_for(
            table_scope,
            decisions,
            min_missing,
            urban_rural,
            road_classes,
            severities,
        )
        chart = charts.exposure_chart(
            view["exposure"], active, view["exposure_summary"]
        )
        return chart.figure, c.takeaway_html(chart.takeaway), active

    # ---- Audit search -----------------------------------------------------
    @app.callback(
        Output("audit-table-container", "children"),
        Output("audit-caption", "children"),
        Output("audit-search-store", "data"),
        Input("audit-search", "value"),
        *filter_states,
        prevent_initial_call=True,
    )
    def _search_audit(
        search: str | None,
        table_scope: str | None,
        decisions: list[str] | None,
        min_missing: float | None,
        urban_rural: list[str] | None,
        road_classes: list[str] | None,
        severities: list[str] | None,
    ) -> tuple[Any, Any, str]:
        view = view_for(
            table_scope,
            decisions,
            min_missing,
            urban_rural,
            road_classes,
            severities,
        )
        table = render.filtered_audit(view, search or "")
        return (
            [render.raw(c.audit_table_html(table))],
            render.raw(render.audit_caption_html(view, table)),
            search or "",
        )

    # ---- Rare-table search ------------------------------------------------
    @app.callback(
        Output("rare-table-container", "children"),
        Output("rare-caption", "children"),
        Output("rare-search-store", "data"),
        Input("rare-search", "value"),
        *filter_states,
        prevent_initial_call=True,
    )
    def _search_rare(
        search: str | None,
        table_scope: str | None,
        decisions: list[str] | None,
        min_missing: float | None,
        urban_rural: list[str] | None,
        road_classes: list[str] | None,
        severities: list[str] | None,
    ) -> tuple[Any, Any, str]:
        view = view_for(
            table_scope,
            decisions,
            min_missing,
            urban_rural,
            road_classes,
            severities,
        )
        table = render.filtered_rare(view, search or "")
        return (
            [render.raw(c.rare_table_html(table))],
            render.raw(render.rare_caption_html(view, table)),
            search or "",
        )

    # ---- CSV downloads ----------------------------------------------------
    @app.callback(
        Output("audit-download", "data"),
        Input("audit-download-btn", "n_clicks"),
        *filter_states,
        State("audit-search-store", "data"),
        prevent_initial_call=True,
    )
    def _download_audit(
        n_clicks: int | None,
        table_scope: str | None,
        decisions: list[str] | None,
        min_missing: float | None,
        urban_rural: list[str] | None,
        road_classes: list[str] | None,
        severities: list[str] | None,
        search: str | None,
    ) -> Any:
        if not n_clicks:
            return None
        view = view_for(
            table_scope,
            decisions,
            min_missing,
            urban_rural,
            road_classes,
            severities,
        )
        table = render.filtered_audit(view, search or "")
        if table.empty:
            return None
        return dcc.send_string(
            table.to_csv(index=False), "stats19_2025_audit_filtered.csv"
        )

    @app.callback(
        Output("rare-download", "data"),
        Input("rare-download-btn", "n_clicks"),
        *filter_states,
        State("rare-search-store", "data"),
        prevent_initial_call=True,
    )
    def _download_rare(
        n_clicks: int | None,
        table_scope: str | None,
        decisions: list[str] | None,
        min_missing: float | None,
        urban_rural: list[str] | None,
        road_classes: list[str] | None,
        severities: list[str] | None,
        search: str | None,
    ) -> Any:
        if not n_clicks:
            return None
        view = view_for(
            table_scope,
            decisions,
            min_missing,
            urban_rural,
            road_classes,
            severities,
        )
        table = render.filtered_rare(view, search or "")
        if table.empty:
            return None
        return dcc.send_string(
            table.to_csv(index=False), "stats19_2025_rare_categories_filtered.csv"
        )
