"""Pure HTML builders shared by the Dash dashboard.

Every function returns a compact HTML string; the Dash layer injects it with
``dangerously_set_inner_html``.  Keeping the markup here means the visual
language lives in one place and is easy to unit-test without a browser.
"""

from __future__ import annotations

import html
import re
from typing import Any

import pandas as pd

from metrics import DECISION_COLORS, TIER_COLORS, format_int, format_pct

_NEWLINE_INDENT = re.compile(r"[ \t]*\n[ \t]*")

ALL_DECISIONS = ("Drop", "Flag", "No Action")

PILL_CLASSES = {
    "drop": "pill-drop",
    "flag": "pill-flag",
    "none": "pill-none",
    "teal": "pill-teal",
    "amber": "pill-amber",
    "coral": "pill-coral",
    "navy": "pill-navy",
}

_ICON_PATHS = {
    "collisions": (
        '<path d="M12 21s7-5.1 7-11a7 7 0 1 0-14 0c0 5.9 7 11 7 11Z"/>'
        '<circle cx="12" cy="10" r="2.6"/>'
    ),
    "severe": (
        '<path d="M12 3.6 2.9 20h18.2L12 3.6Z"/>'
        '<path d="M12 9v4.6"/><path d="M12 16.9v.1"/>'
    ),
    "audit": (
        '<rect x="5" y="3.8" width="14" height="17.2" rx="2.4"/>'
        '<path d="M9 4.4V3h6v1.4"/><path d="m8.8 12.4 2 2 4.4-4.4"/>'
    ),
    "impossible": (
        '<circle cx="12" cy="12" r="8.6"/><path d="M12 7.4v5.2"/>'
        '<path d="M12 16.3v.1"/>'
    ),
    "hotspots": (
        '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="3.1"/>'
        '<path d="M12 1.7v3.1M12 19.2v3.1M1.7 12h3.1M19.2 12h3.1"/>'
    ),
}


def compact_html(markup: str) -> str:
    """Collapse indentation so the injected HTML stays on one line."""
    return _NEWLINE_INDENT.sub(" ", markup).strip()


def icon(name: str, class_name: str = "icon") -> str:
    """Return a small stroke icon from the inline SVG sprite."""
    paths = _ICON_PATHS.get(name, _ICON_PATHS["audit"])
    return (
        f'<span class="{class_name}" aria-hidden="true">'
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
        f"{paths}</svg></span>"
    )


def pill(label: str, kind: str = "none", *, plain: bool = False) -> str:
    css = PILL_CLASSES.get(kind, PILL_CLASSES["none"])
    extra = " pill-plain" if plain else ""
    return f'<span class="pill {css}{extra}">{html.escape(str(label))}</span>'


def decision_pill(decision: str) -> str:
    mapping = {"Drop": "drop", "Flag": "flag", "No Action": "none"}
    return pill(decision.upper(), mapping.get(decision, "none"))


def tier_pill(tier: str) -> str:
    mapping = {"Ultra-high": "coral", "Moderate": "amber", "Clean": "teal"}
    return pill(tier.upper(), mapping.get(tier, "none"))


def page_head_html(data: Any) -> str:
    """Compact page header with the data-mode badge and headline stats."""
    balance = data.base_view.get("class_balance", {})
    live = data.mode_kind == "live"
    mode_class = "mode-pill--live" if live else "mode-pill--snapshot"
    coverage = f"{data.live_count}/{len(data.sources)}"
    headline = [
        ("collisions", format_int(balance.get("total", 0)), "collisions"),
        (
            "severe",
            format_pct(balance.get("severe_rate", 0.0)),
            "severe collisions",
        ),
        ("audit", format_int(len(data.audit)), "audit decisions"),
        ("hotspots", "9", "persistent hotspots"),
    ]
    chips = "".join(
        f'<span class="meta-chip">{icon(name, "chip-icon")}'
        f"<strong>{html.escape(value)}</strong> {html.escape(label)}</span>"
        for name, value, label in headline
    )
    return compact_html(
        f"""
        <section class="page-head">
          <div class="page-head-main">
            <div class="eyebrow"><span class="eyebrow-dot"></span>
              Exploratory data analysis · STATS19 2025</div>
            <h1>Accident severity in Great Britain</h1>
            <p>
              Five connected views of data quality, temporal stability, rare categories,
              road and vehicle risk, and spatial hotspots — every chart driven by the
              same filtered slice of the collision table.
            </p>
            <div class="head-chips">{chips}</div>
          </div>
          <div class="page-head-aside">
            <span class="mode-pill {mode_class}">
              <span class="mode-dot"></span>{html.escape(data.mode_label)}
            </span>
            <div class="source-coverage"><strong>{coverage}</strong> sources live · STATS19 2025 provisional</div>
            <div class="head-note">
              Leakage-safe pipeline · casualty fields are EDA-only and excluded from modelling.
            </div>
          </div>
        </section>
        """
    )


def kpi_strip_html(items: list[dict[str, str]]) -> str:
    cards = []
    for item in items:
        sub = str(item.get("sub", ""))
        if " · " in sub:
            chunks = [
                f'<span class="kpi-sub-chunk">{html.escape(chunk)}</span>'
                for chunk in sub.split(" · ")
            ]
            sub_html = " · ".join(chunks)
        else:
            sub_html = f'<span class="kpi-sub-chunk">{html.escape(sub)}</span>'
        cards.append(
            f"""
            <div class="kpi-card {item.get('accent', '')}">
              <div class="kpi-top">
                {icon(str(item.get('icon', 'audit')), 'kpi-icon')}
                <div class="kpi-label">{html.escape(item['label'])}</div>
              </div>
              <div class="kpi-value">{html.escape(item['value'])}</div>
              <div class="kpi-sub">{sub_html}</div>
            </div>
            """
        )
    return compact_html(f'<div class="kpi-grid">{"".join(cards)}</div>')


def _decision_summary(decisions: list[str]) -> str:
    if not decisions or set(decisions) == set(ALL_DECISIONS):
        return "All decisions"
    return "Decisions · " + ", ".join(decisions)


def active_filter_count(filters: dict[str, Any]) -> int:
    """Count the sidebar controls that are narrowing the current view."""
    decisions = list(filters.get("decisions") or [])
    count = 0
    if filters.get("table_scope", "All") != "All":
        count += 1
    if decisions and set(decisions) != set(ALL_DECISIONS):
        count += 1
    if float(filters.get("min_missing", 0) or 0) > 0:
        count += 1
    count += sum(
        1
        for key in ("urban_rural", "road_classes", "severities")
        if filters.get(key)
    )
    return count


def filter_status_html(
    filters: dict[str, Any],
    *,
    live_collisions: bool,
    filtered_count: int,
    total_count: int,
) -> str:
    """Explain the current filter slice directly above the tab strip."""
    chips: list[str] = []
    active = active_filter_count(filters)

    if live_collisions and filtered_count != total_count:
        value = (
            f'<strong>{format_int(filtered_count)}</strong> of '
            f"{format_int(total_count)} collisions"
        )
        chips.append(f'<span class="status-chip status-chip--accent">{value}</span>')
    else:
        value = f'<strong>{format_int(filtered_count)}</strong> collisions'
        chips.append(f'<span class="status-chip status-chip--accent">{value}</span>')

    scope = filters.get("table_scope", "All") or "All"
    chips.append(
        '<span class="status-chip">'
        + ("All tables" if scope == "All" else f"Tables · {html.escape(str(scope))}")
        + "</span>"
    )
    chips.append(
        f'<span class="status-chip">{html.escape(_decision_summary(list(filters.get("decisions") or [])))}</span>'
    )

    min_missing = float(filters.get("min_missing", 0) or 0)
    if min_missing > 0:
        chips.append(
            f'<span class="status-chip">Missing ≥ {min_missing:g}%</span>'
        )

    if live_collisions:
        area = list(filters.get("urban_rural") or [])
        road = list(filters.get("road_classes") or [])
        severity = list(filters.get("severities") or [])
        chips.append(
            '<span class="status-chip">'
            + ("All areas" if not area else "Area · " + ", ".join(area))
            + "</span>"
        )
        chips.append(
            '<span class="status-chip">'
            + ("All road classes" if not road else "Road · " + ", ".join(road))
            + "</span>"
        )
        chips.append(
            '<span class="status-chip">'
            + ("All severities" if not severity else "Severity · " + ", ".join(severity))
            + "</span>"
        )
    else:
        chips.append(
            '<span class="status-chip status-chip--warn">'
            "Road filters need live collision rows · fallback mode"
            "</span>"
        )

    label = (
        f"{active} active filter{'s' if active != 1 else ''}"
        if active
        else "No filters applied"
    )
    chips.append(
        f'<span class="status-chip status-chip--muted">{label}</span>'
    )
    return compact_html(
        '<div class="filter-status-row">'
        '<span class="status-label">Current view</span>'
        + "".join(chips)
        + "</div>"
    )


def section_html(kicker: str, title: str, sub: str | None = None) -> str:
    sub_html = f'<div class="section-sub">{sub}</div>' if sub else ""
    return compact_html(
        f"""
        <div class="section-head">
          <div class="section-kicker">{html.escape(kicker)}</div>
          <div class="section-title">{html.escape(title)}</div>
          {sub_html}
        </div>
        """
    )


def takeaway_html(text: str) -> str:
    return compact_html(
        f'<div class="takeaway"><span class="mark">↳</span><span>{text}</span></div>'
    )


def callout_html(
    title: str,
    body: str,
    kind: str = "teal",
    big: str | None = None,
    small: str | None = None,
) -> str:
    big_html = f'<div class="big">{html.escape(big)}</div>' if big else ""
    small_html = f'<div class="small">{small}</div>' if small else ""
    return compact_html(
        f"""
        <div class="callout {kind}">
          {big_html}
          <h4>{html.escape(title)}</h4>
          <p>{body}</p>
          {small_html}
        </div>
        """
    )


def anomaly_cards_html(anomalies: list[dict[str, Any]]) -> str:
    cards = []
    for item in anomalies:
        cards.append(
            f"""
            <div class="anomaly-card">
              <div class="anomaly-icon">{item.get('icon', '⚠')}</div>
              <div class="anomaly-label">{html.escape(item['label'])}</div>
              <div class="anomaly-value">{html.escape(item['value'])}</div>
              <div class="anomaly-text">{item['text']}</div>
            </div>
            """
        )
    return compact_html(f'<div class="anomaly-grid">{"".join(cards)}</div>')


def _safe(value: object, fallback: str = "—") -> str:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return fallback
    text = str(value).strip()
    return html.escape(text) if text else fallback


def audit_table_html(df: pd.DataFrame, show_raw_code: bool = True) -> str:
    """Render the searchable audit decisions as a styled HTML table."""
    if df.empty:
        return '<div class="empty-note">No audit decisions match the current filters.</div>'
    rows = []
    for _, row in df.iterrows():
        pct = row.get("pct_missing")
        pct_text = "Not recorded" if pd.isna(pct) else format_pct(float(pct), 2)
        width = 0 if pd.isna(pct) else max(2.0, min(100.0, float(pct) * 100))
        color = DECISION_COLORS.get(str(row.get("decision")), "#586675")
        raw_code = (
            f'<span class="raw-code">{html.escape(str(row.get("column", "")))}</span>'
            if show_raw_code
            else ""
        )
        reason = _safe(row.get("reason"), "—").replace("\n", "<br>")
        problem = _safe(row.get("problem"), "—").replace("\n", "<br>")
        rows.append(
            f"""
            <tr>
              <td>{_safe(row.get('id'))}</td>
              <td>{_safe(row.get('table'))}</td>
              <td><strong>{_safe(row.get('column_label'))}</strong>{raw_code}</td>
              <td>{problem}</td>
              <td>
                <div class="progress-track">
                  <div class="progress-fill" style="width:{width:.1f}%;background:{color}"></div>
                </div>
                <div class="progress-label">{pct_text}</div>
              </td>
              <td>{decision_pill(str(row.get('decision', 'No Action')))}</td>
              <td class="reason">{reason}</td>
              <td>{_safe(row.get('owner'))}</td>
            </tr>
            """
        )
    return compact_html(
        f"""
        <div class="audit-wrap">
          <table class="audit-table">
            <thead>
              <tr>
                <th>ID</th><th>Table</th><th>Column</th><th>Problem</th>
                <th>Missing</th><th>Decision</th><th>Reason</th><th>Owner</th>
              </tr>
            </thead>
            <tbody>{''.join(rows)}</tbody>
          </table>
        </div>
        """
    )


def rare_table_html(df: pd.DataFrame) -> str:
    if df.empty:
        return '<div class="empty-note">No rare-category rows match the current filters.</div>'
    rows = []
    for _, row in df.iterrows():
        rows.append(
            f"""
            <tr>
              <td>{_safe(row.get('no'))}</td>
              <td>{_safe(row.get('table'))}</td>
              <td><strong>{_safe(row.get('column_label'))}</strong>
                  <span class="raw-code">{html.escape(str(row.get('column', '')))}</span></td>
              <td>{format_int(row.get('n_rare'))}</td>
              <td>{tier_pill(str(row.get('tier', 'Clean')))}</td>
              <td>{_safe(row.get('recommended_action'))}</td>
              <td>{_safe(row.get('owner'))}</td>
            </tr>
            """
        )
    return compact_html(
        f"""
        <div class="audit-wrap">
          <table class="audit-table">
            <thead>
              <tr>
                <th>No</th><th>Table</th><th>Column</th><th>Rare values</th>
                <th>Tier</th><th>Recommended action</th><th>Owner</th>
              </tr>
            </thead>
            <tbody>{''.join(rows)}</tbody>
          </table>
        </div>
        """
    )


def hotspot_table_html(hotspots: list[dict[str, Any]]) -> str:
    if not hotspots:
        return '<div class="empty-note">Hotspot data is unavailable.</div>'
    rows = []
    ordered = sorted(hotspots, key=lambda item: item["severe"], reverse=True)
    for rank, item in enumerate(ordered, start=1):
        rate = item["severe"] / item["total"] if item["total"] else float("nan")
        rows.append(
            f"""
            <tr>
              <td>{rank}</td>
              <td><strong>{html.escape(str(item['area']))}</strong></td>
              <td>{format_int(item['severe'])}</td>
              <td>{format_int(item['total'])}</td>
              <td>{format_pct(rate)}</td>
              <td class="reason">{html.escape(str(item.get('detail', '')))}</td>
            </tr>
            """
        )
    return compact_html(
        f"""
        <div class="audit-wrap" style="max-height:420px;">
          <table class="audit-table">
            <thead>
              <tr><th>#</th><th>Hotspot area</th><th>Severe</th><th>Total</th><th>Severe share</th><th>Key detail</th></tr>
            </thead>
            <tbody>{''.join(rows)}</tbody>
          </table>
        </div>
        """
    )


def league_table_html(exposure: pd.DataFrame) -> str:
    if exposure.empty:
        return '<div class="empty-note">Exposure data is unavailable.</div>'
    rows = []
    for _, row in exposure.iterrows():
        rows.append(
            f"""
            <tr>
              <td><strong>{html.escape(str(row.get('authority', '—')))}</strong></td>
              <td>{format_int(row.get('severe', 0))}</td>
              <td>{format_int(row.get('crashes', 0))}</td>
              <td>{float(row.get('bvkm', 0.0)):,.3f}</td>
              <td>{format_pct(float(row.get('severe_rate', 0.0)))}</td>
              <td>{float(row.get('severe_per_bvkm', 0.0)):,.0f}</td>
              <td>#{int(row.get('rank_raw', 0))}</td>
              <td>#{int(row.get('rank_adj', 0))}</td>
            </tr>
            """
        )
    return compact_html(
        f"""
        <table class="mini-table">
          <thead>
            <tr>
              <th>Authority</th><th>Severe crashes</th><th>All crashes</th>
              <th>Vehicle-km (bn)</th><th>Severe share</th>
              <th>Severe / bn vehicle-km</th><th>Raw rank</th><th>Adjusted rank</th>
            </tr>
          </thead>
          <tbody>{''.join(rows)}</tbody>
        </table>
        """
    )


def source_list_html(data: Any) -> str:
    rows = []
    for source in data.sources:
        badge = pill("LIVE", "teal") if source.live else pill("SNAPSHOT", "amber")
        rows.append(
            f"""
            <div class="source-row">
              <div class="source-badge">{badge}</div>
              <div class="source-body">
                <div class="source-name">{html.escape(source.name)}</div>
                <div class="source-detail">{html.escape(source.detail)}</div>
                <div class="mono-path" title="{html.escape(source.path)}">{html.escape(source.path)}</div>
              </div>
            </div>
            """
        )
    return compact_html(
        f"""
        {''.join(rows)}
        """
    )
