"""Visual design system for the STATS19 EDA dashboard."""

from __future__ import annotations

import plotly.graph_objects as go
import plotly.io as pio

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
NAVY = "#0E2436"
TEAL = "#0E9384"
AMBER = "#DB9A2E"
CORAL = "#D2553F"
SLATE = "#586675"
CANVAS = "#F5F7FA"
WHITE = "#FFFFFF"
BORDER = "#E3E9F0"
GRID = "#EDF1F6"
MUTED = "#8B98A7"

PALE_TEAL = "#E7F6F3"
PALE_AMBER = "#FBF1DF"
PALE_CORAL = "#FBEAE6"
PALE_NAVY = "#EAF0F6"
PALE_SLATE = "#F1F4F8"

FONT_BODY = (
    "Inter, 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "
    "'Segoe UI', sans-serif"
)
FONT_DISPLAY = (
    "'Plus Jakarta Sans', Inter, -apple-system, BlinkMacSystemFont, "
    "'Segoe UI', sans-serif"
)


def register_plotly_template() -> None:
    """Register the shared Plotly template with transparent surfaces."""
    pio.templates["stats19"] = go.layout.Template(
        layout=go.Layout(
            font=dict(family=FONT_BODY, size=12.5, color=NAVY),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            colorway=[TEAL, NAVY, AMBER, CORAL, SLATE],
            margin=dict(l=10, r=14, t=52, b=12),
            hoverlabel=dict(
                bgcolor=WHITE,
                bordercolor=BORDER,
                font=dict(family=FONT_BODY, size=12, color=NAVY),
                align="left",
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                bgcolor="rgba(0,0,0,0)",
                font=dict(size=11, color=SLATE),
            ),
            xaxis=dict(
                showgrid=False,
                zeroline=False,
                linecolor=BORDER,
                tickcolor=BORDER,
                tickfont=dict(color=SLATE, size=11),
                title=dict(font=dict(color=SLATE, size=12)),
                automargin=True,
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor=GRID,
                gridwidth=1,
                zeroline=False,
                linecolor=BORDER,
                tickcolor=BORDER,
                tickfont=dict(color=SLATE, size=11),
                title=dict(font=dict(color=SLATE, size=12)),
                automargin=True,
            ),
        )
    )
    pio.templates.default = "stats19"


BASE_CSS = """
:root {
  --navy: #0E2436;
  --ink: #0B1B2A;
  --teal: #0E9384;
  --teal-deep: #0A786C;
  --amber: #DB9A2E;
  --coral: #D2553F;
  --slate: #586675;
  --canvas: #F5F7FA;
  --white: #FFFFFF;
  --surface: #FBFCFE;
  --border: #E3E9F0;
  --border-strong: #D6DEE8;
  --grid: #EDF1F6;
  --muted: #8B98A7;
  --pale-teal: #E7F6F3;
  --pale-amber: #FBF1DF;
  --pale-coral: #FBEAE6;
  --pale-navy: #EAF0F6;
  --pale-slate: #F1F4F8;
  --shadow-xs: 0 1px 2px rgba(14, 36, 54, .04);
  --shadow-sm: 0 1px 2px rgba(14, 36, 54, .05), 0 4px 12px rgba(14, 36, 54, .04);
  --shadow-md: 0 10px 28px rgba(14, 36, 54, .10);
  --radius-sm: 10px;
  --radius: 14px;
  --radius-lg: 18px;
  --font-body: Inter, 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  --font-display: 'Plus Jakarta Sans', Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

* {box-sizing: border-box;}

html {
  -webkit-text-size-adjust: 100%;
}

html, body {
  margin: 0;
  padding: 0;
  font-family: var(--font-body);
  color: var(--navy);
  background: var(--canvas);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  font-feature-settings: "cv02", "cv03", "cv04", "cv11";
}

body {font-size: 14px; line-height: 1.5;}

::selection {background: rgba(14, 147, 132, .18);}

a {color: var(--teal);}

button, input, select {font-family: inherit;}

/* ---- Page header ------------------------------------------------------- */
.page-head {
  display: flex;
  justify-content: space-between;
  gap: 1.5rem;
  padding: 1.35rem 1.6rem 1.3rem 1.6rem;
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  background:
    radial-gradient(circle at 96% 0%, rgba(14, 147, 132, .10), transparent 32%),
    linear-gradient(135deg, #FFFFFF 0%, #FBFDFF 62%, #F8FBFD 100%);
  box-shadow: var(--shadow-xs);
  margin-bottom: 1rem;
}

.page-head-main {min-width: 0;}

.eyebrow {
  display: inline-flex;
  align-items: center;
  gap: .42rem;
  font-size: .67rem;
  letter-spacing: .14em;
  text-transform: uppercase;
  font-weight: 700;
  color: var(--teal-deep);
  margin-bottom: .55rem;
}

.eyebrow-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--teal);
  box-shadow: 0 0 0 3px rgba(14, 147, 132, .14);
}

.page-head h1 {
  font-family: var(--font-display);
  font-size: clamp(1.45rem, 2.1vw, 1.85rem);
  line-height: 1.14;
  letter-spacing: -.028em;
  font-weight: 700;
  color: var(--ink);
  margin: 0 0 .42rem 0;
}

.page-head p {
  margin: 0;
  max-width: 760px;
  color: var(--slate);
  font-size: .9rem;
  line-height: 1.55;
}

.head-chips {
  display: flex;
  flex-wrap: wrap;
  gap: .4rem;
  margin-top: .9rem;
}

.meta-chip {
  display: inline-flex;
  align-items: center;
  gap: .38rem;
  padding: .3rem .62rem .3rem .5rem;
  border: 1px solid var(--border);
  border-radius: 999px;
  background: rgba(255, 255, 255, .78);
  color: var(--slate);
  font-size: .72rem;
  font-weight: 600;
  white-space: nowrap;
}

.meta-chip strong {
  color: var(--navy);
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.chip-icon {
  display: inline-flex;
  width: 14px;
  height: 14px;
  color: var(--teal);
}

.chip-icon svg {width: 100%; height: 100%;}

.page-head-aside {
  flex: 0 0 auto;
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: .55rem;
  text-align: right;
  padding-top: .15rem;
}

.mode-pill {
  display: inline-flex;
  align-items: center;
  gap: .45rem;
  padding: .38rem .7rem;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--white);
  color: var(--slate);
  font-size: .73rem;
  font-weight: 600;
  line-height: 1.2;
  box-shadow: var(--shadow-xs);
}

.mode-pill--live {
  border-color: #BFE5DF;
  background: var(--pale-teal);
  color: #0A6E63;
}

.mode-pill--snapshot {
  border-color: #F0D9AE;
  background: var(--pale-amber);
  color: #7C5410;
}

.mode-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: currentColor;
  box-shadow: 0 0 0 3px rgba(14, 147, 132, .13);
}

.mode-pill--snapshot .mode-dot {box-shadow: 0 0 0 3px rgba(219, 154, 46, .16);}

.source-coverage {
  font-size: .73rem;
  color: var(--muted);
}

.source-coverage strong {
  color: var(--navy);
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.head-note {
  max-width: 290px;
  font-size: .7rem;
  line-height: 1.45;
  color: var(--muted);
}

/* ---- Filter status ----------------------------------------------------- */
.filter-status {
  margin: 0 0 .9rem 0;
}

.filter-status-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: .4rem;
}

.status-label {
  font-size: .65rem;
  letter-spacing: .12em;
  text-transform: uppercase;
  font-weight: 700;
  color: var(--muted);
  margin-right: .12rem;
}

.status-chip {
  display: inline-flex;
  align-items: center;
  gap: .32rem;
  padding: .25rem .55rem;
  border: 1px solid var(--border);
  border-radius: 999px;
  background: var(--white);
  color: var(--slate);
  font-size: .71rem;
  font-weight: 600;
  line-height: 1.25;
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}

.status-chip strong {
  color: var(--navy);
  font-weight: 700;
}

.status-chip--accent {
  border-color: #BFE5DF;
  background: var(--pale-teal);
  color: #0A6E63;
}

.status-chip--accent strong {color: #07544C;}

.status-chip--warn {
  border-color: #F0D9AE;
  background: var(--pale-amber);
  color: #7C5410;
}

.status-chip--muted {
  border-style: dashed;
  background: transparent;
  color: var(--muted);
}

/* ---- KPI cards --------------------------------------------------------- */
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 12px;
  margin: 0 0 1.05rem 0;
}

.kpi-card {
  position: relative;
  overflow: hidden;
  background: var(--white);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: .92rem .98rem .9rem .98rem;
  box-shadow: var(--shadow-xs);
  min-height: 118px;
  transition: transform .16s ease, box-shadow .16s ease, border-color .16s ease;
}

.kpi-card:hover {
  transform: translateY(-1px);
  border-color: var(--border-strong);
  box-shadow: var(--shadow-sm);
}

.kpi-card::after {
  content: "";
  position: absolute;
  inset: 0 auto 0 0;
  width: 3px;
  background: var(--teal);
  opacity: .9;
}

.kpi-card.amber::after {background: var(--amber);}
.kpi-card.coral::after {background: var(--coral);}
.kpi-card.navy::after {background: var(--navy);}

.kpi-top {
  display: flex;
  align-items: center;
  gap: .5rem;
  margin-bottom: .52rem;
}

.kpi-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex: 0 0 auto;
  width: 27px;
  height: 27px;
  border-radius: 8px;
  background: var(--pale-teal);
  color: var(--teal-deep);
}

.kpi-card.amber .kpi-icon {background: var(--pale-amber); color: #8A5B12;}
.kpi-card.coral .kpi-icon {background: var(--pale-coral); color: #A2402D;}
.kpi-card.navy .kpi-icon {background: var(--pale-navy); color: #244B6B;}

.kpi-icon svg {width: 15px; height: 15px;}

.kpi-label {
  font-size: .66rem;
  letter-spacing: .09em;
  text-transform: uppercase;
  font-weight: 700;
  color: var(--muted);
  line-height: 1.25;
}

.kpi-value {
  font-family: var(--font-display);
  font-size: 1.62rem;
  line-height: 1.05;
  font-weight: 700;
  letter-spacing: -.035em;
  color: var(--ink);
  font-variant-numeric: tabular-nums;
}

.kpi-sub {
  margin-top: .38rem;
  font-size: .72rem;
  line-height: 1.38;
  color: var(--slate);
  font-variant-numeric: tabular-nums;
}

.kpi-sub-chunk {white-space: nowrap;}

/* ---- Section headings -------------------------------------------------- */
.section-head {
  margin: 1.15rem 0 .7rem 0;
}

.section-kicker {
  display: inline-flex;
  align-items: center;
  gap: .42rem;
  font-size: .65rem;
  letter-spacing: .14em;
  text-transform: uppercase;
  font-weight: 700;
  color: var(--teal-deep);
  margin-bottom: .24rem;
}

.section-kicker::before {
  content: "";
  width: 16px;
  height: 2px;
  border-radius: 2px;
  background: var(--teal);
}

.section-title {
  font-family: var(--font-display);
  font-size: 1.2rem;
  font-weight: 700;
  letter-spacing: -.02em;
  color: var(--ink);
  line-height: 1.25;
}

.section-sub {
  margin-top: .26rem;
  font-size: .84rem;
  color: var(--slate);
  line-height: 1.5;
  max-width: 960px;
}

/* ---- Chart card wrapper ------------------------------------------------ */
.chart-card {
  background: var(--white);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: .35rem .55rem .2rem .55rem;
  box-shadow: var(--shadow-xs);
  min-width: 0;
  transition: box-shadow .16s ease, border-color .16s ease;
}

.chart-card:hover {
  border-color: var(--border-strong);
  box-shadow: var(--shadow-sm);
}

.chart-card .dash-graph {width: 100%;}

.chart-card .js-plotly-plot .plotly .modebar {
  display: none !important;
}

.chart-prefix {
  display: flex;
  gap: .4rem;
  align-items: center;
  padding: .5rem .55rem 0 .55rem;
}

/* ---- Takeaway caption -------------------------------------------------- */
.takeaway {
  display: flex;
  gap: .55rem;
  align-items: flex-start;
  margin: .15rem .1rem .7rem .1rem;
  padding: .58rem .7rem;
  border-left: 3px solid var(--teal);
  border-radius: 0 8px 8px 0;
  background: linear-gradient(90deg, rgba(14, 147, 132, .075), rgba(14, 147, 132, 0));
  color: var(--slate);
  font-size: .79rem;
  line-height: 1.45;
}

.takeaway b {
  color: var(--navy);
  font-weight: 600;
}

.takeaway .mark {
  color: var(--teal);
  font-weight: 800;
  flex: 0 0 auto;
}

/* ---- Pills / badges ---------------------------------------------------- */
.pill {
  display: inline-flex;
  align-items: center;
  gap: .3rem;
  padding: .16rem .48rem;
  border-radius: 999px;
  font-size: .64rem;
  font-weight: 700;
  letter-spacing: .045em;
  text-transform: uppercase;
  white-space: nowrap;
  border: 1px solid transparent;
}

.pill-plain {
  text-transform: none;
  letter-spacing: .01em;
  font-size: .68rem;
}

.pill-drop {color: #9E3F2D; background: #FBEAE6; border-color: #F0C9BF;}
.pill-flag {color: #8A5B12; background: #FBF1DF; border-color: #F3D7A8;}
.pill-none {color: #46525B; background: #F1F3F5; border-color: #D8DEE4;}
.pill-teal {color: #0A6E63; background: #E7F6F3; border-color: #BFE5DF;}
.pill-amber {color: #8A5B12; background: #FBF1DF; border-color: #F3D7A8;}
.pill-coral {color: #9E3F2D; background: #FBEAE6; border-color: #F0C9BF;}
.pill-navy {color: #244B6B; background: #EAF0F6; border-color: #CAD8E5;}

.chip-row {
  display: flex;
  flex-wrap: wrap;
  gap: .4rem;
  align-items: center;
}

/* ---- Callout boxes ----------------------------------------------------- */
.callout {
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: .92rem 1rem;
  background: var(--white);
  box-shadow: var(--shadow-xs);
  height: 100%;
}

.callout.teal {background: linear-gradient(135deg, #FFFFFF, #E7F6F3); border-color: #C9E9E4;}
.callout.amber {background: linear-gradient(135deg, #FFFFFF, #FBF1DF); border-color: #F2D8AB;}
.callout.coral {background: linear-gradient(135deg, #FFFFFF, #FBEAE6); border-color: #F0C9BF;}
.callout.navy {background: linear-gradient(135deg, #FFFFFF, #EAF0F6); border-color: #CAD8E5;}

.callout h4 {
  font-family: var(--font-display);
  margin: 0 0 .32rem 0;
  font-size: .94rem;
  color: var(--ink);
  letter-spacing: -.012em;
}

.callout p {
  margin: 0;
  font-size: .8rem;
  color: var(--slate);
  line-height: 1.52;
}

.callout .big {
  font-family: var(--font-display);
  font-size: 1.44rem;
  font-weight: 700;
  color: var(--ink);
  font-variant-numeric: tabular-nums;
  line-height: 1.1;
  margin-bottom: .18rem;
}

.callout .small {
  font-size: .71rem;
  color: var(--muted);
  line-height: 1.4;
}

/* ---- Anomaly cards ----------------------------------------------------- */
.anomaly-grid {
  display: grid;
  grid-template-columns: 1fr 1fr 1.35fr;
  gap: 12px;
  margin: .8rem 0 1.05rem 0;
}

.anomaly-card {
  background: var(--white);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: .92rem 1rem;
  box-shadow: var(--shadow-xs);
}

.anomaly-card .anomaly-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 26px;
  height: 26px;
  border-radius: 8px;
  background: var(--pale-coral);
  color: #A2402D;
  font-size: .9rem;
  font-weight: 700;
  margin-bottom: .42rem;
}

.anomaly-card .anomaly-label {
  font-size: .65rem;
  text-transform: uppercase;
  letter-spacing: .1em;
  font-weight: 700;
  color: var(--coral);
  margin-bottom: .22rem;
}

.anomaly-card .anomaly-value {
  font-family: var(--font-display);
  font-size: 1.45rem;
  font-weight: 700;
  color: var(--ink);
  line-height: 1.1;
  font-variant-numeric: tabular-nums;
}

.anomaly-card .anomaly-text {
  margin-top: .32rem;
  font-size: .76rem;
  line-height: 1.48;
  color: var(--slate);
}

.anomaly-card .anomaly-text code {
  font-size: .7rem;
  color: var(--navy);
  background: var(--pale-slate);
  padding: .05rem .24rem;
  border-radius: 4px;
}

/* ---- Audit table ------------------------------------------------------- */
.audit-wrap {
  max-height: 620px;
  overflow: auto;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--white);
  margin-bottom: .75rem;
  box-shadow: var(--shadow-xs);
}

table.audit-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  font-size: .75rem;
  font-variant-numeric: tabular-nums;
}

table.audit-table thead th {
  position: sticky;
  top: 0;
  z-index: 2;
  background: #F6F8FB;
  color: var(--slate);
  text-transform: uppercase;
  font-size: .61rem;
  letter-spacing: .08em;
  font-weight: 700;
  padding: .6rem .55rem;
  border-bottom: 1px solid var(--border);
  text-align: left;
  white-space: nowrap;
}

table.audit-table tbody td {
  padding: .56rem .55rem;
  border-bottom: 1px solid #F1F5F9;
  vertical-align: top;
  color: var(--navy);
  line-height: 1.42;
}

table.audit-table tbody tr:last-child td {border-bottom: 0;}
table.audit-table tbody tr:hover td {background: #FAFCFE;}

table.audit-table td.reason {
  min-width: 270px;
  max-width: 420px;
  color: var(--slate);
}

table.audit-table td .raw-code {
  display: block;
  margin-top: .12rem;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: .62rem;
  color: var(--muted);
  word-break: break-all;
}

.progress-track {
  width: 100%;
  min-width: 92px;
  height: 6px;
  border-radius: 999px;
  background: #EDF2F7;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: 999px;
}

.progress-label {
  margin-top: .18rem;
  font-size: .65rem;
  color: var(--slate);
  font-variant-numeric: tabular-nums;
}

.mini-table {
  width: 100%;
  border-collapse: collapse;
  font-size: .77rem;
  font-variant-numeric: tabular-nums;
}

.mini-table th {
  text-align: left;
  font-size: .61rem;
  letter-spacing: .07em;
  text-transform: uppercase;
  color: var(--slate);
  background: #F6F8FB;
  padding: .5rem .55rem;
  border-bottom: 1px solid var(--border);
  white-space: nowrap;
}

.mini-table td {
  padding: .5rem .55rem;
  border-bottom: 1px solid #F1F5F9;
  color: var(--navy);
}

.mini-table tbody tr:hover td {background: #FAFCFE;}

.empty-note {
  padding: .9rem 1rem;
  border: 1px dashed var(--border);
  border-radius: 12px;
  color: var(--slate);
  background: var(--white);
  font-size: .83rem;
}

/* ---- Data sources ------------------------------------------------------ */
.source-row {
  display: flex;
  gap: .5rem;
  align-items: flex-start;
  padding: .5rem 0;
  border-bottom: 1px solid #EEF2F6;
}

.source-row:last-child {border-bottom: 0;}

.source-badge {flex: 0 0 auto; margin-top: .05rem;}

.source-body {min-width: 0;}

.source-name {
  font-size: .74rem;
  font-weight: 700;
  color: var(--navy);
  line-height: 1.25;
}

.source-detail {
  font-size: .67rem;
  color: var(--slate);
  line-height: 1.35;
}

/* ---- Misc -------------------------------------------------------------- */
.dash-caption {
  font-size: .75rem;
  line-height: 1.45;
  color: var(--slate);
  margin: .3rem 0 .45rem 0;
}

.dash-caption code {
  font-size: .71rem;
  color: var(--navy);
  background: var(--pale-slate);
  padding: .05rem .25rem;
  border-radius: 4px;
}

.caption-note {
  display: block;
  margin-top: .18rem;
  color: var(--muted);
}

hr.dash-rule {
  border: 0;
  border-top: 1px solid var(--border);
  margin: 1.2rem 0 .9rem 0;
}

h3.dash-h3 {
  font-family: var(--font-display);
  font-size: 1.02rem;
  font-weight: 700;
  letter-spacing: -.012em;
  color: var(--ink);
  margin: 1.05rem 0 .5rem 0;
}

.sidebar-note {
  border: 1px solid #F0D9AE;
  background: var(--pale-amber);
  border-radius: var(--radius-sm);
  padding: .65rem .75rem;
  color: #7C5410;
  font-size: .75rem;
  line-height: 1.45;
}

.mono-path {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: .59rem;
  color: var(--muted);
  line-height: 1.35;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* ---- Responsive -------------------------------------------------------- */
@media (max-width: 1240px) {
  .kpi-grid {grid-template-columns: repeat(3, minmax(0, 1fr));}
  .anomaly-grid {grid-template-columns: 1fr 1fr;}
}

@media (max-width: 900px) {
  .page-head {flex-direction: column; gap: 1rem; padding: 1.15rem 1.2rem;}
  .page-head-aside {align-items: flex-start; text-align: left;}
  .head-note {max-width: 100%;}
}

@media (max-width: 760px) {
  .kpi-grid {grid-template-columns: repeat(2, minmax(0, 1fr));}
  .anomaly-grid {grid-template-columns: 1fr;}
  .kpi-value {font-size: 1.42rem;}
  .page-head h1 {font-size: 1.4rem;}
  .filter-status-row {align-items: flex-start;}
}
"""

# Backwards-compatible alias for callers that imported the old Streamlit CSS.
CSS = BASE_CSS
