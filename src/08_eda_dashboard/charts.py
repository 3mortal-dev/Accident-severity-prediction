"""Plotly chart builders and analytical takeaways for the EDA dashboard.

Every builder returns a :class:`Chart` containing a figure and a one-line
human-readable takeaway.  Titles, axis labels and hover text never expose raw
snake_case column names.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
import plotly.graph_objects as go

import metrics as m
from theme import (
    AMBER,
    BORDER,
    CANVAS,
    CORAL,
    FONT_BODY,
    FONT_DISPLAY,
    GRID,
    MUTED,
    NAVY,
    PALE_AMBER,
    PALE_CORAL,
    PALE_TEAL,
    SLATE,
    TEAL,
    WHITE,
    register_plotly_template,
)

register_plotly_template()

SEVERE_COLORS = {"Fatal": CORAL, "Serious": AMBER, "Slight": TEAL}


@dataclass
class Chart:
    figure: go.Figure
    takeaway: str


def _style(fig: go.Figure, *, height: int = 380, title: str | None = None) -> go.Figure:
    fig.update_layout(
        template="stats19",
        height=height,
        margin=dict(l=8, r=14, t=56 if title else 42, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT_BODY, size=12.5, color=NAVY),
        hoverlabel=dict(
            bgcolor=WHITE,
            bordercolor=BORDER,
            font=dict(family=FONT_BODY, size=12, color=NAVY),
        ),
    )
    if title:
        fig.update_layout(
            title=dict(
                text=title,
                x=0,
                xanchor="left",
                font=dict(family=FONT_DISPLAY, size=15.5, color=NAVY),
            )
        )
    return fig


def _placeholder(title: str, message: str, height: int = 320) -> Chart:
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font=dict(color=SLATE, size=13),
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    _style(fig, height=height, title=title)
    return Chart(fig, message)


# ---------------------------------------------------------------------------
# Tab 1 — target and temporal stability
# ---------------------------------------------------------------------------
def class_balance_chart(balance: dict[str, Any]) -> Chart:
    labels = ["Fatal", "Serious", "Slight"]
    values = [
        int(balance.get("fatal", 0)),
        int(balance.get("serious", 0)),
        int(balance.get("slight", 0)),
    ]
    total = int(balance.get("total", 0)) or int(sum(values))
    if total == 0:
        return _placeholder("Collision severity mix", "No collisions match the current filters.")
    severe_rate = float(balance.get("severe_rate", 0.0))
    share = max(total, 1)
    labels_text = [
        f"{label}<br>{value / share:.1%}" if value else ""
        for label, value in zip(labels, values)
    ]
    fig = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.63,
            sort=False,
            direction="clockwise",
            marker=dict(
                colors=[CORAL, AMBER, TEAL],
                line=dict(color=WHITE, width=2),
            ),
            text=labels_text,
            textinfo="text",
            textposition="outside",
            textfont=dict(size=12, color=NAVY),
            hovertemplate=(
                "<b>%{label}</b><br>%{value:,} collisions · %{percent}<extra></extra>"
            ),
        )
    )
    fig.add_annotation(
        text=(
            f"<span style='font-size:27px;font-weight:700;color:{NAVY}'>"
            f"{m.format_pct(severe_rate)}</span><br>"
            f"<span style='font-size:11px;letter-spacing:.08em;color:{SLATE}'>SEVERE</span>"
        ),
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        align="center",
    )
    fig.update_layout(showlegend=False)
    _style(fig, height=390, title="Collision severity mix")
    return Chart(
        fig,
        (
            f"<b>Fatal and serious collisions are {m.format_pct(severe_rate)} of the "
            f"{m.format_int(total)} collisions</b> ({m.format_int(values[0])} fatal, "
            f"{m.format_int(values[1])} serious), leaving {m.format_pct(balance.get('slight_rate', 0.0))} slight."
        ),
    )


def monthly_chart(monthly: pd.DataFrame, baseline: float) -> Chart:
    if monthly.empty or int(monthly["collisions"].sum()) == 0:
        return _placeholder(
            "Monthly collisions and severe share",
            "No collisions match the current filters.",
        )
    df = monthly.copy()
    fig = go.Figure()
    fig.add_bar(
        x=df["month_label"],
        y=df["collisions"],
        name="Collisions",
        marker=dict(color=TEAL, line=dict(color=WHITE, width=1)),
        opacity=0.88,
        customdata=np.stack([df["severe"], df["severe_rate"] * 100], axis=-1),
        hovertemplate=(
            "<b>%{x}</b><br>%{y:,} collisions<br>%{customdata[0]:,} severe"
            " · %{customdata[1]:.1f}% severe<extra></extra>"
        ),
    )
    fig.add_scatter(
        x=df["month_label"],
        y=df["severe_rate"],
        name="Severe share",
        mode="lines+markers",
        yaxis="y2",
        line=dict(color=NAVY, width=2.6),
        marker=dict(color=WHITE, line=dict(color=NAVY, width=2), size=7),
        hovertemplate="<b>%{x}</b><br>Severe share %{y:.1%}<extra></extra>",
    )
    fig.add_shape(
        type="line",
        xref="paper",
        x0=0,
        x1=1,
        yref="y2",
        y0=baseline,
        y1=baseline,
        line=dict(color=SLATE, width=1, dash="dot"),
    )
    fig.add_annotation(
        xref="paper",
        x=0,
        yref="y2",
        y=baseline,
        text=f"Overall {m.format_pct(baseline)} severe",
        showarrow=False,
        xanchor="left",
        yanchor="bottom",
        font=dict(size=10, color=SLATE),
        bgcolor="rgba(255,255,255,.86)",
        borderpad=2,
    )
    fig.add_vrect(
        x0=7.5,
        x1=9.5,
        fillcolor=PALE_AMBER,
        opacity=0.55,
        line_width=0,
        annotation_text="Validation",
        annotation_position="top right",
        annotation_font=dict(size=10, color="#8A5B12"),
    )
    fig.add_vrect(
        x0=9.5,
        x1=11.5,
        fillcolor=PALE_CORAL,
        opacity=0.45,
        line_width=0,
        annotation_text="Test",
        annotation_position="top right",
        annotation_font=dict(size=10, color="#9E3F2D"),
    )
    fig.update_xaxes(title="")
    fig.update_yaxes(title="Collisions", rangemode="tozero")
    fig.update_layout(
        yaxis2=dict(
            title="Severe share",
            overlaying="y",
            side="right",
            showgrid=False,
            tickformat=".0%",
            range=[0, max(0.45, float(df["severe_rate"].max()) * 1.25)],
            tickfont=dict(color=SLATE, size=11),
            title_font=dict(color=SLATE, size=12),
            zeroline=False,
        ),
        legend=dict(orientation="h", y=1.03, x=0),
        bargap=0.34,
    )
    _style(fig, height=400, title="Monthly collisions and severe share")
    peak = df.loc[df["collisions"].idxmax()]
    low = df.loc[df["severe_rate"].idxmin()]
    high = df.loc[df["severe_rate"].idxmax()]
    return Chart(
        fig,
        (
            f"<b>{peak['month_label']} is the busiest month ({m.format_int(peak['collisions'])} collisions)</b>; "
            f"severe share ranges from {m.format_pct(low['severe_rate'])} in {low['month_label']} "
            f"to {m.format_pct(high['severe_rate'])} in {high['month_label']}, with Sep–Oct held for validation and Nov–Dec for testing."
        ),
    )


def time_heatmap_chart(heatmap: pd.DataFrame, metric: str = "rate") -> Chart:
    if heatmap.empty or int(heatmap["collisions"].sum()) == 0:
        return _placeholder(
            "Weekday × hour pattern",
            "No collisions match the current filters.",
        )
    df = heatmap.copy()
    days = [day for day in m.DAY_ORDER if day in set(df["day"].astype(str))]
    pivot_rate = (
        df.pivot(index="day", columns="hour", values="severe_rate")
        .reindex(index=days, columns=range(24))
    )
    pivot_count = (
        df.pivot(index="day", columns="hour", values="collisions")
        .reindex(index=days, columns=range(24))
        .fillna(0)
    )
    pivot_severe = (
        df.pivot(index="day", columns="hour", values="severe")
        .reindex(index=days, columns=range(24))
        .fillna(0)
    )
    values = pivot_rate if metric == "rate" else pivot_count
    if metric == "rate":
        colorscale = [[0.0, PALE_AMBER], [0.55, AMBER], [1.0, CORAL]]
        colorbar_title = "Severe share"
    else:
        colorscale = [[0.0, "#F1F5F9"], [0.55, "#7CC9C0"], [1.0, NAVY]]
        colorbar_title = "Collisions"
    fig = go.Figure(
        go.Heatmap(
            z=values.to_numpy(dtype=float),
            x=list(range(24)),
            y=days,
            colorscale=colorscale,
            xgap=2,
            ygap=2,
            colorbar=dict(
                title=dict(text=colorbar_title, font=dict(size=11, color=SLATE)),
                tickfont=dict(size=10, color=SLATE),
                tickformat=".0%" if metric == "rate" else ",d",
                thickness=10,
                outlinewidth=0,
            ),
            customdata=np.stack(
                [
                    pivot_count.to_numpy(dtype=float),
                    pivot_severe.to_numpy(dtype=float),
                    pivot_rate.to_numpy(dtype=float) * 100,
                ],
                axis=-1,
            ),
            hovertemplate=(
                "<b>%{y}, %{x:02d}:00</b><br>%{customdata[0]:,.0f} collisions"
                "<br>%{customdata[1]:,.0f} severe · %{customdata[2]:.1f}% severe<extra></extra>"
            ),
        )
    )
    fig.update_xaxes(
        title="Hour of day",
        tickmode="array",
        tickvals=[0, 3, 6, 9, 12, 15, 18, 21, 23],
        ticktext=["00", "03", "06", "09", "12", "15", "18", "21", "23"],
    )
    fig.update_yaxes(title="", autorange="reversed")
    _style(fig, height=390, title="Weekday × hour pattern")
    peak = df.loc[df["collisions"].idxmax()]
    rate_candidates = df[df["collisions"] >= 100]
    if rate_candidates.empty:
        rate_candidates = df
    hottest = rate_candidates.loc[rate_candidates["severe_rate"].idxmax()]
    return Chart(
        fig,
        (
            f"<b>{peak['day']} at {int(peak['hour']):02d}:00 is the single busiest hour</b> "
            f"({m.format_int(peak['collisions'])} collisions); the highest severe share among busy cells is "
            f"{m.format_pct(hottest['severe_rate'])} on {hottest['day']} at {int(hottest['hour']):02d}:00."
        ),
    )


def persistence_chart(persistence: dict[str, Any]) -> Chart:
    cells = persistence.get("cells", pd.DataFrame())
    if cells is None or not isinstance(cells, pd.DataFrame) or cells.empty:
        return _placeholder(
            "Half-year persistence of severe counts",
            "No eligible grid cells remain under the current filters.",
        )
    df = cells.copy()
    rho = persistence.get("rho", {})
    rho_severe = float(rho.get("severe_count", float("nan")))
    rho_total = float(rho.get("total", float("nan")))
    top = df[df["top20"].fillna(False).astype(bool)] if "top20" in df else df.iloc[0:0]
    rest = df[~df.index.isin(top.index)]
    max_value = max(float(df[["severe_H1", "severe_H2"]].max().max()), 1.0)
    fig = go.Figure()
    fig.add_scatter(
        x=rest["severe_H1"],
        y=rest["severe_H2"],
        mode="markers",
        name="Other eligible cells",
        marker=dict(color="#CBD5E1", size=7, opacity=0.72, line=dict(width=0)),
        customdata=np.stack(
            [
                rest["total_H1"],
                rest["total_H2"],
                rest["rate_H1"] * 100,
                rest["rate_H2"] * 100,
                rest["authority"].fillna("Unknown"),
            ],
            axis=-1,
        ),
        hovertemplate=(
            "<b>%{customdata[4]}</b><br>H1: %{x:.0f} severe · %{customdata[0]:.0f} total (%{customdata[2]:.1f}%)"
            "<br>H2: %{y:.0f} severe · %{customdata[1]:.0f} total (%{customdata[3]:.1f}%)<extra></extra>"
        ),
    )
    fig.add_scatter(
        x=top["severe_H1"],
        y=top["severe_H2"],
        mode="markers",
        name="Top 20% in both halves",
        marker=dict(
            color=CORAL,
            size=10,
            opacity=0.95,
            line=dict(color=WHITE, width=1.2),
        ),
        customdata=np.stack(
            [
                top["total_H1"],
                top["total_H2"],
                top["rate_H1"] * 100,
                top["rate_H2"] * 100,
                top["authority"].fillna("Unknown"),
            ],
            axis=-1,
        ),
        hovertemplate=(
            "<b>%{customdata[4]}</b><br>H1: %{x:.0f} severe · %{customdata[0]:.0f} total (%{customdata[2]:.1f}%)"
            "<br>H2: %{y:.0f} severe · %{customdata[1]:.0f} total (%{customdata[3]:.1f}%)<extra></extra>"
        ),
    )
    fig.add_shape(
        type="line",
        x0=0,
        y0=0,
        x1=max_value,
        y1=max_value,
        line=dict(color=MUTED, width=1, dash="dot"),
    )
    q1 = persistence.get("q1")
    q2 = persistence.get("q2")
    if q1 is not None and np.isfinite(q1):
        fig.add_vline(x=q1, line=dict(color=AMBER, width=1, dash="dash"))
    if q2 is not None and np.isfinite(q2):
        fig.add_hline(y=q2, line=dict(color=AMBER, width=1, dash="dash"))
    fig.update_xaxes(title="Jan–Jun 2025 severe crashes per cell", rangemode="tozero")
    fig.update_yaxes(title="Jul–Dec 2025 severe crashes per cell", rangemode="tozero")
    fig.update_layout(legend=dict(orientation="h", y=1.03, x=0))
    _style(fig, height=400, title="Half-year persistence of severe counts")
    eligible = int(persistence.get("eligible_count", len(df)))
    top_count = int(persistence.get("top20_count", len(top)))
    return Chart(
        fig,
        (
            f"<b>Severe counts persist modestly across halves (ρ = {rho_severe:+.2f})</b>, "
            f"while total volume persists strongly (ρ = {rho_total:+.2f}); {top_count} of {eligible} eligible cells "
            f"sit in the top 20% in both halves (chance ≈ 12.8)."
        ),
    )


# ---------------------------------------------------------------------------
# Tab 2 — audit
# ---------------------------------------------------------------------------
def missingness_chart(audit: pd.DataFrame) -> Chart:
    if audit.empty:
        return _placeholder(
            "Column audit decisions by missingness pattern",
            "No audit decisions match the current filters.",
        )
    groups = [
        "Historic & 100%-null drops",
        "Structural missingness flagged",
        "Other logged decisions",
        "Derived binary flags",
    ]
    present = [group for group in groups if group in set(audit["missingness_group"])]
    present += [g for g in audit["missingness_group"].unique() if g not in present]
    counts = (
        audit.groupby(["missingness_group", "decision"], observed=True)
        .size()
        .unstack(fill_value=0)
        .reindex(index=present, columns=m.DECISION_ORDER, fill_value=0)
    )
    fig = go.Figure()
    for decision in m.DECISION_ORDER:
        fig.add_bar(
            y=counts.index.tolist(),
            x=counts[decision].tolist(),
            name=decision,
            orientation="h",
            marker=dict(color=m.DECISION_COLORS[decision], line=dict(color=WHITE, width=1)),
            hovertemplate="<b>%{y}</b><br>%{x} columns · " + decision + "<extra></extra>",
        )
    fig.update_layout(
        barmode="stack",
        legend=dict(orientation="h", y=1.04, x=0),
        bargap=0.34,
    )
    fig.update_xaxes(title="Logged columns", gridcolor=GRID)
    fig.update_yaxes(title="", autorange="reversed")
    _style(fig, height=330, title="Column audit decisions by missingness pattern")
    drop_group = counts["Drop"].idxmax() if not counts.empty else "Historic & 100%-null drops"
    return Chart(
        fig,
        (
            f"<b>Most audit decisions concentrate in {drop_group.lower()} ({int(counts.loc[drop_group].sum())} columns)</b>; "
            f"the log separates deliberate drops from genuinely structural missingness that is flagged for later handling."
        ),
    )


# ---------------------------------------------------------------------------
# Tab 3 — rare categories
# ---------------------------------------------------------------------------
def rare_chart(rare: pd.DataFrame) -> Chart:
    if rare.empty:
        return _placeholder(
            "Rare-category counts across audited columns",
            "No rare-category rows match the current filters.",
        )
    df = rare.copy()
    df["label"] = df["column_label"] + " · " + df["table"]
    df = df.sort_values("n_rare", ascending=True)
    log_values = df["n_rare"].clip(lower=0) + 1
    colors = [m.TIER_COLORS.get(tier, SLATE) for tier in df["tier"]]
    fig = go.Figure(
        go.Bar(
            x=log_values,
            y=df["label"],
            orientation="h",
            marker=dict(color=colors, line=dict(color=WHITE, width=0.6)),
            customdata=np.stack(
                [
                    df["n_rare"],
                    df["tier"],
                    df["recommended_action"],
                    df["table"],
                    df["column_label"],
                ],
                axis=-1,
            ),
            text=[
                f"{int(value):,}" if int(value) > 0 else ""
                for value in df["n_rare"]
            ],
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "<b>%{customdata[3]} · %{customdata[4]}</b><br>"
                "Rare values: %{customdata[0]:,}<br>"
                "Tier: %{customdata[1]}<br>"
                "Action: %{customdata[2]}<extra></extra>"
            ),
        )
    )
    fig.add_vline(
        x=101,
        line=dict(color=CORAL, width=1, dash="dash"),
        annotation_text="Ultra-high ≥100",
        annotation_position="top",
        annotation_font=dict(size=10, color="#9E3F2D"),
    )
    clean_rows = df[df["n_rare"] == 0]
    if not clean_rows.empty:
        fig.add_scatter(
            x=[1.07] * len(clean_rows),
            y=clean_rows["label"],
            mode="markers+text",
            text=["0"] * len(clean_rows),
            textposition="middle right",
            textfont=dict(size=10, color=SLATE),
            marker=dict(
                color=TEAL,
                size=7,
                symbol="diamond",
                line=dict(color=WHITE, width=1),
            ),
            cliponaxis=False,
            showlegend=False,
            hovertemplate=(
                "<b>%{y}</b><br>0 rare values · Clean<br>"
                "No rare-category action required<extra></extra>"
            ),
        )
    fig.update_xaxes(
        title="Rare values per column (log scale · 0 plotted at baseline)",
        type="log",
        tickvals=[1, 2, 11, 101, 1001, 10001],
        ticktext=["0", "1", "10", "100", "1,000", "10,000"],
        range=[0, 5.3],
    )
    fig.update_yaxes(title="", tickfont=dict(size=10))
    fig.update_layout(showlegend=False)
    _style(fig, height=1020, title="Rare-category counts across audited columns")
    ultra = int((df["tier"] == "Ultra-high").sum())
    moderate = int((df["tier"] == "Moderate").sum())
    clean = int((df["tier"] == "Clean").sum())
    return Chart(
        fig,
        (
            f"<b>{ultra} columns carry ultra-high rare cardinality (≥100 rare values), "
            f"{moderate} are moderate (1–99) and {clean} of {len(df)} are clean</b>; "
            f"the top offenders are geography and vehicle identifiers that should be dropped or hashed."
        ),
    )


# ---------------------------------------------------------------------------
# Tab 4 — risk drivers
# ---------------------------------------------------------------------------
def feature_chart(frame: pd.DataFrame, feature: str, baseline: float) -> Chart:
    if frame.empty:
        return _placeholder(
            f"{feature} — severe share by category",
            "No collisions match the current category or filters.",
        )
    df = frame.sort_values("severe_rate", ascending=True).copy()
    labels = df["category"].astype(str).tolist()
    rates = df["severe_rate"].to_numpy(dtype=float)
    counts = df["collisions"].to_numpy(dtype=float)
    severe = df["severe"].to_numpy(dtype=float)
    lift = rates / baseline if baseline else rates
    sizes = 10 + 18 * np.sqrt(counts / max(counts.max(), 1.0))
    colors = [CORAL if rate >= baseline else TEAL for rate in rates]
    stem_x: list[float | None] = []
    stem_y: list[str] = []
    for label, rate in zip(labels, rates):
        stem_x.extend([0.0, float(rate), None])
        stem_y.extend([label, label, label])
    fig = go.Figure()
    fig.add_scatter(
        x=stem_x,
        y=stem_y,
        mode="lines",
        line=dict(color="#CBD5E1", width=2),
        hoverinfo="skip",
        showlegend=False,
    )
    fig.add_scatter(
        x=rates,
        y=labels,
        mode="markers+text",
        marker=dict(
            color=colors,
            size=sizes,
            line=dict(color=WHITE, width=1.5),
        ),
        text=[f"{rate:.1%} · n={int(count):,}" for rate, count in zip(rates, counts)],
        textposition="middle right",
        textfont=dict(size=10, color=NAVY),
        customdata=np.stack(
            [counts, severe, lift * baseline, lift, df["category"].astype(str)],
            axis=-1,
        ),
        hovertemplate=(
            "<b>%{customdata[4]}</b><br>"
            "%{customdata[0]:,.0f} collisions · %{customdata[1]:,.0f} severe<br>"
            "Severe share %{x:.1%} · lift %{customdata[3]:.2f}× vs national<extra></extra>"
        ),
        showlegend=False,
        cliponaxis=False,
    )
    fig.add_vline(
        x=baseline,
        line=dict(color=NAVY, width=1.4, dash="dash"),
        annotation_text=f"National {m.format_pct(baseline)} severe",
        annotation_position="top",
        annotation_font=dict(size=10, color=NAVY),
    )
    fig.update_xaxes(
        title="Severe share",
        tickformat=".0%",
        rangemode="tozero",
        range=[0, max(float(rates.max()) * 1.35, 0.1)],
    )
    fig.update_yaxes(title="", automargin=True)
    _style(fig, height=max(320, 72 + 42 * len(df)), title=f"{feature} — severe share by category")
    top = df.iloc[-1]
    bottom = df.iloc[0]
    return Chart(
        fig,
        (
            f"<b>{top['category']} ranks highest for {feature.lower()} at {m.format_pct(top['severe_rate'])} severe "
            f"({m.format_int(top['collisions'])} collisions)</b>, versus {m.format_pct(bottom['severe_rate'])} "
            f"for {bottom['category']}; marker size reflects collision volume."
        ),
    )


def vehicle_flags_chart(frame: pd.DataFrame, baseline: float) -> Chart:
    if frame.empty:
        return _placeholder(
            "Severe share when a vehicle type is present",
            "No vehicle-flag results are available.",
        )
    df = frame.sort_values("severe_rate", ascending=True).copy()
    rates = df["severe_rate"].to_numpy(dtype=float)
    colors = [CORAL if rate >= baseline else TEAL for rate in rates]
    fig = go.Figure(
        go.Bar(
            x=rates,
            y=df["flag"],
            orientation="h",
            marker=dict(color=colors, line=dict(color=WHITE, width=1)),
            text=[
                f"{rate:.1%} · {int(count):,} collisions"
                for rate, count in zip(rates, df["collisions"])
            ],
            textposition="outside",
            cliponaxis=False,
            customdata=np.stack(
                [df["collisions"], df["severe"], df["lift"], df["flag"]],
                axis=-1,
            ),
            hovertemplate=(
                "<b>%{customdata[3]}</b><br>"
                "%{customdata[0]:,.0f} collisions · %{customdata[1]:,.0f} severe<br>"
                "Severe share %{x:.1%} · %{customdata[2]:.2f}× baseline<extra></extra>"
            ),
        )
    )
    fig.add_vline(
        x=baseline,
        line=dict(color=NAVY, width=1.4, dash="dash"),
        annotation_text=f"Baseline {m.format_pct(baseline)}",
        annotation_position="top",
        annotation_font=dict(size=10, color=NAVY),
    )
    fig.update_xaxes(
        title="Severe share",
        tickformat=".0%",
        range=[0, max(0.46, float(rates.max()) * 1.34)],
    )
    fig.update_yaxes(title="", autorange="reversed")
    _style(fig, height=350, title="Severe share when a vehicle type is present")
    top = df.iloc[-1]
    bottom = df.iloc[0]
    return Chart(
        fig,
        (
            f"<b>{top['flag']} has the highest severe share ({m.format_pct(top['severe_rate'])}, "
            f"{m.format_int(top['collisions'])} collisions, {top['lift']:.2f}× baseline)</b>; "
            f"{bottom['flag']} is lowest at {m.format_pct(bottom['severe_rate'])}."
        ),
    )


def casualty_chart(casualty: dict[str, Any]) -> Chart:
    labels = ["Driver / rider", "Passenger", "Pedestrian"]
    values = [
        int(casualty.get("driver_rider", 0)),
        int(casualty.get("passenger", 0)),
        int(casualty.get("pedestrian", 0)),
    ]
    total = int(casualty.get("total", 0)) or int(sum(values))
    if total == 0:
        return _placeholder("Casualty class split", "No casualty data is available.")
    fig = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.62,
            sort=False,
            marker=dict(
                colors=[NAVY, TEAL, AMBER],
                line=dict(color=WHITE, width=2),
            ),
            textinfo="label+percent",
            textposition="outside",
            textfont=dict(size=11, color=NAVY),
            hovertemplate="<b>%{label}</b><br>%{value:,} casualties · %{percent}<extra></extra>",
        )
    )
    fig.add_annotation(
        text=(
            f"<span style='font-size:22px;font-weight:700;color:{NAVY}'>"
            f"{m.format_int(total)}</span><br>"
            f"<span style='font-size:10px;letter-spacing:.08em;color:{SLATE}'>CASUALTIES</span>"
        ),
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        align="center",
    )
    fig.update_layout(showlegend=False)
    _style(fig, height=350, title="Casualty class split (EDA-only)")
    share = values[0] / total
    distinct = int(casualty.get("distinct_types", 0))
    return Chart(
        fig,
        (
            f"<b>Drivers and riders make up {share:.1%} of {m.format_int(total)} casualties</b>, "
            f"followed by passengers ({values[1] / total:.1%}) and pedestrians ({values[2] / total:.1%}); "
            f"{distinct} casualty types are observed in the cleaned table (EDA-only, excluded from modelling)."
        ),
    )


# ---------------------------------------------------------------------------
# Tab 5 — hotspots and exposure
# ---------------------------------------------------------------------------
def hotspot_map(hotspots: list[dict[str, Any]]) -> Chart:
    if not hotspots:
        return _placeholder("Nine persistent hotspot areas", "Hotspot data is unavailable.")
    df = pd.DataFrame(hotspots).reset_index(drop=True)
    df["rate"] = df["severe"] / df["total"].replace(0, np.nan)
    df["rank"] = np.arange(1, len(df) + 1)
    london = df[df["area"] != "Liverpool city centre"].copy()
    liverpool = df[df["area"] == "Liverpool city centre"].copy()
    colorscale = [[0.0, TEAL], [0.55, AMBER], [1.0, CORAL]]

    gb_text = [""] * len(df)
    if not liverpool.empty:
        gb_text[int(liverpool.index[0])] = str(liverpool.iloc[0]["area"])
    fig = go.Figure()
    fig.add_trace(
        go.Scattergeo(
            geo="geo",
            lat=df["lat"],
            lon=df["lon"],
            mode="markers+text",
            text=gb_text,
            textposition="middle right",
            textfont=dict(size=9, color=NAVY),
            showlegend=False,
            marker=dict(
                size=12 + 14 * np.sqrt(df["severe"] / max(df["severe"].max(), 1.0)),
                color=df["rate"],
                colorscale=colorscale,
                cmin=0.20,
                cmax=0.36,
                line=dict(color=WHITE, width=1.2),
                opacity=0.95,
                colorbar=dict(
                    title=dict(text="Severe share", font=dict(size=9, color=SLATE)),
                    tickformat=".0%",
                    thickness=9,
                    len=0.78,
                    x=0.985,
                    outlinewidth=0,
                    tickfont=dict(size=8, color=SLATE),
                ),
            ),
            customdata=np.stack(
                [df["severe"], df["total"], df["rate"] * 100, df["detail"], df["area"], df["rank"]],
                axis=-1,
            ),
            hovertemplate=(
                "<b>%{customdata[4]} · #%{customdata[5]:.0f}</b><br>"
                "%{customdata[0]:,.0f} severe · %{customdata[1]:,.0f} total"
                " (%{customdata[2]:.1f}%)<br>%{customdata[3]}<extra></extra>"
            ),
        )
    )
    if not london.empty:
        fig.add_trace(
            go.Scattergeo(
                geo="geo2",
                lat=london["lat"],
                lon=london["lon"],
                mode="markers+text",
                text=[f"{int(rank)}" for rank in london["rank"]],
                textposition="middle center",
                textfont=dict(size=10, color=WHITE, family="Inter, sans-serif"),
                showlegend=False,
                marker=dict(
                    size=20 + 20 * np.sqrt(london["severe"] / max(london["severe"].max(), 1.0)),
                    color=NAVY,
                    line=dict(color=WHITE, width=1.4),
                    opacity=0.96,
                ),
                customdata=np.stack(
                    [
                        london["severe"],
                        london["total"],
                        london["rate"] * 100,
                        london["detail"],
                        london["area"],
                        london["rank"],
                    ],
                    axis=-1,
                ),
                hovertemplate=(
                    "<b>%{customdata[4]} · #%{customdata[5]:.0f}</b><br>"
                    "%{customdata[0]:,.0f} severe · %{customdata[1]:,.0f} total"
                    " (%{customdata[2]:.1f}%)<br>%{customdata[3]}<extra></extra>"
                ),
            )
        )
    base_geo = dict(
        projection=dict(type="mercator"),
        scope="europe",
        showland=True,
        landcolor=CANVAS,
        showocean=True,
        oceancolor="#EAF4F6",
        showcountries=True,
        countrycolor=BORDER,
        showcoastlines=True,
        coastlinecolor="#CBD5E1",
        bgcolor="rgba(0,0,0,0)",
    )
    fig.update_layout(
        geo=dict(
            **base_geo,
            domain=dict(x=[0, 0.42], y=[0, 1]),
            lonaxis=dict(range=[-8.2, 2.2]),
            lataxis=dict(range=[49.8, 56.4]),
        ),
        geo2=dict(
            **base_geo,
            domain=dict(x=[0.48, 0.95], y=[0, 1]),
            lonaxis=dict(range=[-0.31, 0.0]),
            lataxis=dict(range=[51.41, 51.65]),
        ),
        annotations=[
            dict(
                x=0.01,
                y=0.98,
                xref="paper",
                yref="paper",
                text="GREAT BRITAIN OVERVIEW",
                showarrow=False,
                xanchor="left",
                yanchor="top",
                font=dict(size=9, color=SLATE, family="Inter, sans-serif"),
                bgcolor="rgba(255,255,255,.78)",
                borderpad=2,
            ),
            dict(
                x=0.49,
                y=0.98,
                xref="paper",
                yref="paper",
                text=f"LONDON INSET · {len(london)} OF {len(df)}",
                showarrow=False,
                xanchor="left",
                yanchor="top",
                font=dict(size=9, color=SLATE, family="Inter, sans-serif"),
                bgcolor="rgba(255,255,255,.78)",
                borderpad=2,
            ),
        ],
    )
    _style(fig, height=520, title="Nine persistent hotspot areas")
    fig.update_layout(margin=dict(l=6, r=88, t=64, b=16))
    top = df.sort_values("severe", ascending=False).iloc[0]
    non_london = df[~df["area"].str.contains("Westminster|Hackney|Southwark|London|Kensington|Wandsworth|Haringey|Hammersmith")]
    non_london_text = (
        non_london.iloc[0]["area"] if not non_london.empty else "outside London"
    )
    return Chart(
        fig,
        (
            f"<b>{top['area']} is the largest hotspot ({int(top['severe'])} severe of "
            f"{int(top['total'])} crashes)</b>; the inset separates the {len(london)} London hotspots, "
            f"while {non_london_text} is the only survivor outside London and City of London has the "
            f"highest severe share at {df.loc[df['area'].eq('City of London'), 'rate'].iat[0]:.1%}."
        ),
    )


def exposure_chart(
    exposure: pd.DataFrame,
    mode: str,
    summary: dict[str, Any],
    top_n: int = 12,
) -> Chart:
    if exposure.empty:
        return _placeholder(
            "Severe crashes by highway authority",
            "Traffic exposure data is unavailable.",
        )
    df = exposure.copy()
    gb_average = float(summary.get("gb_average", 0.0))
    if mode == "rate":
        df = df.nlargest(top_n, "severe_per_bvkm").sort_values("severe_per_bvkm", ascending=True)
        values = df["severe_per_bvkm"].to_numpy(dtype=float)
        lo = np.maximum(values - df["spb_lo"].to_numpy(dtype=float), 0)
        hi = np.maximum(df["spb_hi"].to_numpy(dtype=float) - values, 0)
        title = "Severe crashes per billion vehicle-km — top authorities"
        x_title = "Severe crashes per billion vehicle-km"
        colors = [CORAL if value >= gb_average * 2 else (AMBER if value >= gb_average else TEAL) for value in values]
        error_x = dict(
            type="data",
            array=hi,
            arrayminus=lo,
            color=SLATE,
            thickness=1.1,
            width=3,
        )
        text = [f"{value:,.0f}" for value in values]
        custom = np.stack(
            [
                df["authority"],
                df["severe"],
                df["crashes"],
                df["bvkm"],
                df["severe_rate"] * 100,
                df["severe_per_bvkm"],
                df["rank_raw"],
                df["rank_adj"],
            ],
            axis=-1,
        )
        hover = (
            "<b>%{customdata[0]}</b><br>"
            "%{customdata[5]:,.0f} severe per bn vehicle-km (95% CI shown)<br>"
            "%{customdata[1]:,.0f} severe · %{customdata[2]:,.0f} crashes<br>"
            "%{customdata[3]:,.2f} bn vehicle-km · %{customdata[4]:.1f}% severe<br>"
            "Rank: #%{customdata[7]:.0f} adjusted · #%{customdata[6]:.0f} raw<extra></extra>"
        )
        xaxis_range = [0, float(values.max()) * 1.28]
    else:
        df = df.nlargest(top_n, "severe").sort_values("severe", ascending=True)
        values = df["severe"].to_numpy(dtype=float)
        title = "Severe crashes by highway authority — raw counts"
        x_title = "Severe crashes"
        colors = [NAVY] * len(values)
        error_x = None
        text = [f"{value:,.0f}" for value in values]
        custom = np.stack(
            [
                df["authority"],
                df["severe"],
                df["crashes"],
                df["bvkm"],
                df["severe_rate"] * 100,
                df["severe_per_bvkm"],
                df["rank_raw"],
                df["rank_adj"],
            ],
            axis=-1,
        )
        hover = (
            "<b>%{customdata[0]}</b><br>"
            "%{customdata[1]:,.0f} severe · %{customdata[2]:,.0f} crashes<br>"
            "%{customdata[3]:,.2f} bn vehicle-km · %{customdata[4]:.1f}% severe<br>"
            "%{customdata[5]:,.0f} severe per bn vehicle-km<br>"
            "Rank: #%{customdata[6]:.0f} raw · #%{customdata[7]:.0f} adjusted<extra></extra>"
        )
        xaxis_range = [0, float(values.max()) * 1.22]

    fig = go.Figure(
        go.Bar(
            x=values,
            y=df["authority"],
            orientation="h",
            marker=dict(color=colors, line=dict(color=WHITE, width=1)),
            error_x=error_x,
            text=text,
            textposition="outside",
            cliponaxis=False,
            customdata=custom,
            hovertemplate=hover,
        )
    )
    if mode == "rate":
        fig.add_vline(
            x=gb_average,
            line=dict(color=NAVY, width=1.4, dash="dash"),
            annotation_text=f"GB average {gb_average:,.0f}",
            annotation_position="top right",
            annotation_font=dict(size=10, color=NAVY),
            annotation_bgcolor="rgba(255,255,255,.86)",
            annotation_borderpad=2,
        )
    fig.update_xaxes(title=x_title, range=xaxis_range, gridcolor=GRID)
    fig.update_yaxes(title="")
    _style(fig, height=max(420, 68 + 34 * len(df)), title=title)
    if mode == "rate":
        top = df.iloc[-1]
        second = df.iloc[-2] if len(df) > 1 else top
        multiple = top["severe_per_bvkm"] / gb_average if gb_average else 0
        takeaway = (
            f"<b>{top['authority']} records {top['severe_per_bvkm']:,.0f} severe crashes per billion vehicle-km "
            f"({multiple:.0f}× the GB average of {gb_average:,.0f})</b>; {second['authority']} follows at "
            f"{second['severe_per_bvkm']:,.0f}, and error bars show Poisson uncertainty."
        )
    else:
        top = df.iloc[-1]
        takeaway = (
            f"<b>{top['authority']} tops raw severe counts with {m.format_int(top['severe'])}</b>; "
            f"the raw ranking is dominated by large authorities, which is why exposure adjustment changes the order."
        )
    return Chart(fig, takeaway)


def exposure_scatter_chart(exposure: pd.DataFrame, summary: dict[str, Any]) -> Chart:
    if exposure.empty:
        return _placeholder(
            "Severe crashes versus traffic volume",
            "Traffic exposure data is unavailable.",
        )
    df = exposure[(exposure["bvkm"] > 0) & (exposure["severe"] > 0)].copy()
    elasticity = float(summary.get("elasticity", float("nan")))
    gb_average = float(summary.get("gb_average", 0.0))
    fig = go.Figure()
    fig.add_scatter(
        x=df["bvkm"],
        y=df["severe"],
        mode="markers",
        name="Highway authority",
        marker=dict(
            color=TEAL,
            size=np.clip(6 + np.sqrt(df["severe"]) * 0.8, 6, 22),
            opacity=0.72,
            line=dict(color=WHITE, width=0.7),
        ),
        customdata=np.stack(
            [df["authority"], df["severe_per_bvkm"], df["crashes"], df["severe_rate"] * 100],
            axis=-1,
        ),
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>%{x:.3f} bn vehicle-km · %{y:,.0f} severe<br>"
            "%{customdata[1]:,.0f} severe per bn vehicle-km · %{customdata[3]:.1f}% severe<extra></extra>"
        ),
    )
    if np.isfinite(elasticity):
        positive = (df["bvkm"] > 0) & (df["severe"] > 0)
        intercept = float(
            np.polyfit(
                np.log(df.loc[positive, "bvkm"].to_numpy(dtype=float)),
                np.log(df.loc[positive, "severe"].to_numpy(dtype=float)),
                1,
            )[1]
        )
        xs = np.geomspace(df.loc[positive, "bvkm"].min(), df.loc[positive, "bvkm"].max(), 60)
        ys = np.exp(intercept + elasticity * np.log(xs))
        fig.add_scatter(
            x=xs,
            y=ys,
            mode="lines",
            line=dict(color=CORAL, width=2, dash="dash"),
            name=f"Log-log fit · elasticity {elasticity:.2f}",
            hoverinfo="skip",
        )
    fig.update_xaxes(
        title="Vehicle-km (billions)",
        type="log",
        gridcolor=GRID,
        tickmode="array",
        tickvals=[0.1, 0.2, 0.5, 1, 2, 5, 10],
        ticktext=["0.1", "0.2", "0.5", "1", "2", "5", "10"],
        range=[-1.28, 1.12],
    )
    fig.update_yaxes(
        title="Severe crashes",
        type="log",
        gridcolor=GRID,
        tickmode="array",
        tickvals=[5, 10, 20, 50, 100, 200, 500, 1000],
        ticktext=["5", "10", "20", "50", "100", "200", "500", "1,000"],
        range=[0.55, 3.1],
    )
    fig.update_layout(legend=dict(orientation="h", y=1.03, x=0))
    _style(fig, height=380, title="Severe crashes scale sub-linearly with traffic volume")
    return Chart(
        fig,
        (
            f"<b>Traffic volume accounts for much of the gradient (elasticity {elasticity:.2f})</b>: "
            f"each 1% more vehicle-km is associated with about {elasticity:.2f}% more severe crashes, "
            f"leaving dense authorities above the fit line."
        ),
    )
