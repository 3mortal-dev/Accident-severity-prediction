"""Streamlit deployment for the STATS19 accident-severity risk model.

The app lives in ``src/07_deployment``.  It finds the repository root by walking
up from this file, so it also works when started from another working directory.
Set ``ACCIDENT_PROJECT_ROOT`` to override the detected repository.

The modelling code is imported from the project itself:

* ``src/05_feature_selection_engineering/feature_engineering_module.py``
* ``src/06_split_preprocess/split.py``
* ``src/06_split_preprocess/preprocess.py``
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.metrics import (
    average_precision_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

# ---------------------------------------------------------------------------
# Page setup and light visual polish
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Accident Severity Risk",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .block-container {max-width: 1220px; padding-top: 1.2rem; padding-bottom: 3rem;}
      .hero {
        padding: 1.35rem 1.5rem 1.25rem 1.5rem;
        border: 1px solid #dfe7ef;
        border-radius: 18px;
        background:
          radial-gradient(circle at 92% 12%, rgba(228, 87, 46, .13), transparent 32%),
          linear-gradient(115deg, #ffffff 0%, #f4f8fb 100%);
        margin-bottom: 1rem;
      }
      .hero .eyebrow {
        font-size: .72rem; letter-spacing: .16em; font-weight: 800;
        color: #c2410c; text-transform: uppercase; margin-bottom: .35rem;
      }
      .hero h1 {font-size: 2.05rem; line-height: 1.12; margin: 0 0 .35rem 0; color: #0f172a;}
      .hero p {margin: 0; max-width: 830px; color: #475569; font-size: .98rem;}
      [data-testid="stMetric"] {
        background: #ffffff; border: 1px solid #e2e8f0; border-radius: 14px;
        padding: .8rem .95rem; box-shadow: 0 1px 2px rgba(15, 23, 42, .04);
      }
      [data-testid="stMetricLabel"] {color: #64748b;}
      .risk-card {
        border-radius: 16px; padding: 1rem 1.1rem; border: 1px solid #e2e8f0;
        background: #fff; margin-bottom: .7rem;
      }
      .risk-flag {border-left: 6px solid #dc2626; background: #fff7f5;}
      .risk-watch {border-left: 6px solid #d97706; background: #fffaf0;}
      .risk-low {border-left: 6px solid #059669; background: #f4fbf7;}
      .small-muted {color: #64748b; font-size: .86rem;}
      .sidebar-note {color: #64748b; font-size: .78rem; line-height: 1.45;}
      div[data-testid="stExpander"] details {border-radius: 12px;}
      .stTabs [data-baseweb="tab-list"] {gap: .35rem;}
      .stTabs [data-baseweb="tab"] {border-radius: 9px 9px 0 0;}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Paths, model and data access
# ---------------------------------------------------------------------------
def _looks_like_project_root(candidate: Path) -> bool:
    """Use source files as markers, not only git-ignored parquet data."""
    markers = [
        candidate / "src" / "05_feature_selection_engineering" / "feature_engineering_module.py",
        candidate / "src" / "06_split_preprocess" / "split.py",
        candidate / "src" / "06_split_preprocess" / "preprocess.py",
        candidate / "data" / "processed" / "collisions_clean.parquet",
        candidate / ".git",
    ]
    return any(marker.exists() for marker in markers)


def find_project_root() -> Path | None:
    """Find the repository containing the shared modelling source files."""
    candidates: list[Path] = []
    env_root = os.getenv("ACCIDENT_PROJECT_ROOT")
    if env_root:
        candidates.append(Path(env_root).expanduser())
    candidates.extend([APP_DIR, *APP_DIR.parents, Path.cwd(), *Path.cwd().parents])
    seen: set[Path] = set()
    for candidate in candidates:
        candidate = candidate.resolve()
        if candidate in seen:
            continue
        seen.add(candidate)
        if _looks_like_project_root(candidate):
            return candidate
    return None


PROJECT_ROOT = find_project_root()
DATA_DIR = PROJECT_ROOT / "data" / "processed" if PROJECT_ROOT else None
HAS_PROCESSED_DATA = bool(
    DATA_DIR
    and (DATA_DIR / "collisions_clean.parquet").exists()
    and (DATA_DIR / "vehicles_clean.parquet").exists()
)

# The fitted pipeline serialises functions from src/06_split_preprocess/preprocess.py.
# Add the project modelling folders before joblib loads the artifact.
SOURCE_DIRS = []
if PROJECT_ROOT is not None:
    SOURCE_DIRS = [
        PROJECT_ROOT / "src" / "06_split_preprocess",
        PROJECT_ROOT / "src" / "05_feature_selection_engineering",
    ]
for source_dir in SOURCE_DIRS:
    if source_dir.exists() and str(source_dir) not in sys.path:
        sys.path.insert(0, str(source_dir))


@st.cache_resource(show_spinner=False)
def load_artifact() -> dict:
    """Load the XGBoost artifact, falling back to the legacy baseline."""
    candidates: list[Path] = []

    if PROJECT_ROOT is not None:
        candidates.append(
            PROJECT_ROOT / "models" / "xgboost_severity_pipeline.joblib"
        )

    candidates.append(APP_DIR / "artifacts" / "xgboost_model.joblib")
    candidates.append(APP_DIR / "artifacts" / "best_model.joblib")

    if PROJECT_ROOT is not None:
        candidates.append(
            PROJECT_ROOT / "models" / "best_baseline_pipeline.joblib"
        )

    for candidate in candidates:
        if candidate.exists():
            return joblib.load(candidate)

    raise FileNotFoundError(
        "Model artifact not found. Run src/models_for_kaggle/04_xgboost.py "
        "to build models/xgboost_severity_pipeline.joblib and "
        f"{APP_DIR / 'artifacts' / 'xgboost_model.joblib'}."
    )


@st.cache_data(show_spinner=False)
def load_collisions() -> pd.DataFrame | None:
    if DATA_DIR is None:
        return None
    path = DATA_DIR / "collisions_clean.parquet"
    if not path.exists():
        return None
    return pd.read_parquet(path)


@st.cache_data(show_spinner=False)
def load_vehicles() -> pd.DataFrame | None:
    if DATA_DIR is None:
        return None
    path = DATA_DIR / "vehicles_clean.parquet"
    if not path.exists():
        return None
    return pd.read_parquet(path)


try:
    ARTIFACT = load_artifact()
    MODEL_ERROR: str | None = None
except Exception as exc:  # pragma: no cover - shown in the UI
    ARTIFACT = None
    MODEL_ERROR = f"{type(exc).__name__}: {exc}"


def model_available() -> bool:
    return ARTIFACT is not None


# ---------------------------------------------------------------------------
# Domain metadata (codes come from the 2025 STATS19 code guide)
# ---------------------------------------------------------------------------
DAY_OF_WEEK = [
    (1, "Sunday"),
    (2, "Monday"),
    (3, "Tuesday"),
    (4, "Wednesday"),
    (5, "Thursday"),
    (6, "Friday"),
    (7, "Saturday"),
]

CATEGORY_OPTIONS: dict[str, list[tuple[object, str]]] = {
    "day_of_week": DAY_OF_WEEK,
    "first_road_class": [
        (1, "Motorway"),
        (2, "A(M)"),
        (3, "A road"),
        (4, "B road"),
        (5, "C road"),
        (6, "Unclassified"),
        (None, "Not recorded / unknown"),
    ],
    "second_road_class": [
        (0, "Not at junction or within 20 m"),
        (1, "Motorway"),
        (2, "A(M)"),
        (3, "A road"),
        (4, "B road"),
        (5, "C road"),
        (6, "Unclassified"),
        (9, "Unknown"),
        (None, "Not recorded / unknown"),
    ],
    "road_type": [
        (1, "Roundabout"),
        (2, "One-way street"),
        (3, "Dual carriageway"),
        (6, "Single carriageway"),
        (7, "Slip road"),
        (9, "Unknown"),
    ],
    "junction_detail": [
        (0, "Not at junction or within 20 m"),
        (13, "T or staggered junction"),
        (16, "Crossroads"),
        (17, "Junction with more than four arms"),
        (18, "Private drive or entrance"),
        (19, "Other junction"),
        (99, "Unknown (self reported)"),
        (None, "Not recorded / unknown"),
    ],
    "junction_control": [
        (1, "Authorised person"),
        (2, "Auto traffic signal"),
        (3, "Stop sign"),
        (4, "Give way or uncontrolled"),
        (None, "Not applicable / unknown"),
    ],
    "pedestrian_crossing": [
        (0, "No physical crossing within 50 m"),
        (11, "School crossing patrol"),
        (12, "Other authorised person"),
        (13, "Zebra crossing"),
        (14, "Pelican / puffin / toucan crossing"),
        (15, "Pedestrian phase at traffic signal"),
        (16, "Footbridge or subway"),
        (17, "Central refuge"),
        (None, "Not recorded / unknown"),
    ],
    "light_conditions": [
        (1, "Daylight"),
        (4, "Darkness - lights lit"),
        (5, "Darkness - lights unlit"),
        (6, "Darkness - no lighting"),
        (7, "Darkness - lighting unknown"),
        (None, "Not recorded / unknown"),
    ],
    "weather_conditions": [
        (1, "Fine, no high winds"),
        (2, "Raining, no high winds"),
        (3, "Snowing, no high winds"),
        (4, "Fine, high winds"),
        (5, "Raining, high winds"),
        (6, "Snowing, high winds"),
        (7, "Fog or mist"),
        (8, "Other"),
        (9, "Unknown"),
    ],
    "road_surface_conditions": [
        (1, "Dry"),
        (2, "Wet or damp"),
        (3, "Snow"),
        (4, "Frost or ice"),
        (5, "Flood over 3 cm"),
        (9, "Unknown (self reported)"),
        (None, "Not recorded / unknown"),
    ],
    "special_conditions_at_site": [
        (-1, "Data missing or out of range"),
        (0, "None recorded"),
        (1, "Auto traffic signal - out"),
        (2, "Auto signal part defective"),
        (3, "Road sign or marking defective"),
        (4, "Roadworks"),
        (5, "Road surface defective"),
        (6, "Oil or diesel"),
        (7, "Mud"),
        (9, "Unknown (self reported)"),
    ],
    "carriageway_hazards": [
        (None, "No hazard recorded"),
        (11, "Defective traffic signals"),
        (12, "Signing or markings defective"),
        (13, "Roadworks"),
        (14, "Oil or diesel"),
        (15, "Mud"),
        (16, "Dislodged vehicle load"),
        (17, "Other object in carriageway"),
        (18, "Involvement with previous collision"),
        (19, "Pedestrian in carriageway"),
        (20, "Animal in carriageway"),
        (21, "Poor or defective road surface"),
    ],
    "urban_or_rural_area": [
        (1, "Urban"),
        (2, "Rural"),
        (None, "Not recorded / unknown"),
    ],
    "trunk_road_flag": [
        (1, "Trunk road"),
        (2, "Non-trunk road"),
        (None, "Not recorded / unknown"),
    ],
}

CATEGORY_LABELS = {
    col: {code: label for code, label in options}
    for col, options in CATEGORY_OPTIONS.items()
}
CATEGORY_LABEL_TO_CODE = {
    col: {label: code for code, label in options}
    for col, options in CATEGORY_OPTIONS.items()
}
CATEGORY_CODES = {
    col: [code for code, _ in options] for col, options in CATEGORY_OPTIONS.items()
}

SPEED_LIMITS = [20, 30, 40, 50, 60, 70]
DEFAULT_LA = "E10000016"


def code_select(
    label: str,
    column: str,
    *,
    index: int = 0,
    help_text: str | None = None,
    key: str | None = None,
):
    """Select a STATS19 code while displaying its human-readable meaning."""
    return st.selectbox(
        label,
        CATEGORY_CODES[column],
        index=index,
        format_func=lambda code: CATEGORY_LABELS[column].get(code, str(code)),
        help=help_text,
        key=key,
    )


def model_threshold() -> float:
    if not ARTIFACT:
        return 0.22
    return float(ARTIFACT.get("threshold", 0.22))


def base_rate() -> float:
    if not ARTIFACT:
        return 0.257
    metrics = ARTIFACT.get("test_metrics") or {}
    majority = metrics.get("majority_accuracy")
    if majority is not None:
        return float(1.0 - majority)
    return 0.257


# ---------------------------------------------------------------------------
# Feature construction and scoring
# ---------------------------------------------------------------------------
BASE_FEATURE_COLUMNS = [
    "longitude",
    "latitude",
    "number_of_vehicles",
    "day_of_week",
    "local_authority_highway_current",
    "first_road_class",
    "road_type",
    "speed_limit",
    "junction_detail",
    "junction_control",
    "second_road_class",
    "pedestrian_crossing",
    "light_conditions",
    "weather_conditions",
    "road_surface_conditions",
    "special_conditions_at_site",
    "carriageway_hazards",
    "urban_or_rural_area",
    "trunk_road_flag",
]

VEHICLE_FLAGS = [
    "veh_has_cycle",
    "veh_has_motorcycle",
    "veh_has_hgv",
    "veh_has_bus",
    "veh_has_escooter",
    "veh_has_towing",
]

DERIVED_FLAGS = [
    "is_weekend",
    "is_rush_hour",
    "is_night",
    "is_dark",
    "is_dark_no_lights",
    "is_high_speed",
    "has_carriageway_hazard",
]


def add_derived_features(df: pd.DataFrame) -> pd.DataFrame:
    """Recreate src/05_feature_selection_engineering/feature_engineering_module.py."""
    out = df.copy()

    if "datetime" in out.columns:
        dt = pd.to_datetime(out["datetime"], errors="coerce")
        if "hour" not in out.columns or out["hour"].isna().all():
            out["hour"] = dt.dt.hour
        if "day_of_week" not in out.columns or out["day_of_week"].isna().all():
            out["day_of_week"] = ((dt.dt.day_of_week + 1) % 7) + 1

    if "hour" not in out.columns:
        out["hour"] = np.nan
    out["hour"] = pd.to_numeric(out["hour"], errors="coerce")

    if "day_of_week" not in out.columns:
        out["day_of_week"] = np.nan
    out["day_of_week"] = pd.to_numeric(out["day_of_week"], errors="coerce")

    weekend = out["day_of_week"].isin([1, 7])
    out["is_weekend"] = weekend.fillna(False).astype(bool)
    out["is_rush_hour"] = (
        out["hour"].isin([7, 8, 9, 16, 17, 18]) & ~out["is_weekend"]
    ).fillna(False).astype(bool)
    out["is_night"] = (
        out["hour"].isin([22, 23, 0, 1, 2, 3, 4, 5])
    ).fillna(False).astype(bool)

    if "light_conditions" in out.columns:
        light = pd.to_numeric(out["light_conditions"], errors="coerce")
    else:
        out["light_conditions"] = np.nan
        light = pd.Series(np.nan, index=out.index)
    out["is_dark"] = light.isin([4, 5, 6, 7]).fillna(False).astype(bool)
    out["is_dark_no_lights"] = light.isin([5, 6]).fillna(False).astype(bool)

    if "speed_limit" in out.columns:
        speed = pd.to_numeric(out["speed_limit"], errors="coerce")
    else:
        out["speed_limit"] = np.nan
        speed = pd.Series(np.nan, index=out.index)
    out["is_high_speed"] = (speed >= 60).fillna(False).astype(bool)

    if "carriageway_hazards" in out.columns:
        hazards = out["carriageway_hazards"]
        hazards = hazards.replace(r"^\s*$", np.nan, regex=True)
        hazards = hazards.replace({"None": np.nan, "none": np.nan, "nan": np.nan})
        out["has_carriageway_hazard"] = hazards.notna()
    else:
        out["carriageway_hazards"] = np.nan
        out["has_carriageway_hazard"] = False
    out["has_carriageway_hazard"] = out["has_carriageway_hazard"].astype(bool)

    for column in VEHICLE_FLAGS:
        if column not in out.columns:
            out[column] = False
        out[column] = out[column].fillna(0).astype(bool)

    if "number_of_vehicles" not in out.columns or out["number_of_vehicles"].isna().all():
        if "veh_count" in out.columns:
            out["number_of_vehicles"] = out["veh_count"]

    if "veh_count" not in out.columns:
        out["veh_count"] = np.nan
    out["veh_count"] = pd.to_numeric(out["veh_count"], errors="coerce")
    if "number_of_vehicles" in out.columns:
        out["veh_count"] = out["veh_count"].fillna(
            pd.to_numeric(out["number_of_vehicles"], errors="coerce")
        )

    return out


def _normalise_category(series: pd.Series, column: str) -> pd.Series:
    """Accept numeric codes or human-readable labels in uploaded files."""
    reverse = CATEGORY_LABEL_TO_CODE.get(column, {})

    def convert(value):
        if pd.isna(value):
            return np.nan
        if isinstance(value, (int, float, np.integer, np.floating)):
            return value
        text = str(value).strip()
        try:
            return float(text) if "." in text else int(text)
        except ValueError:
            pass
        return reverse.get(text, np.nan)

    return pd.to_numeric(series.map(convert), errors="coerce")


def prepare_batch(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = [str(column).strip() for column in out.columns]

    # Keep the schema complete: missing optional fields become NA and are
    # handled by the fitted pipeline (XGBoost handles missing values natively).
    for column in [*BASE_FEATURE_COLUMNS, *VEHICLE_FLAGS, "hour"]:
        if column not in out.columns:
            out[column] = np.nan

    for column in CATEGORY_OPTIONS:
        if column in out.columns:
            out[column] = _normalise_category(out[column], column)

    for column in [
        "latitude",
        "longitude",
        "speed_limit",
        "number_of_vehicles",
        "veh_count",
        "hour",
    ]:
        if column in out.columns:
            out[column] = pd.to_numeric(out[column], errors="coerce")

    return add_derived_features(out)


def feature_frame(values: dict) -> pd.DataFrame:
    row = {**values}
    row.setdefault("number_of_vehicles", 1)
    row.setdefault("veh_count", row["number_of_vehicles"])
    row.setdefault("local_authority_highway_current", DEFAULT_LA)
    df = pd.DataFrame([row])
    df = add_derived_features(df)
    features = ARTIFACT.get("feature_columns") if ARTIFACT else None
    if features:
        df = df.reindex(columns=features)
    return df


def score_frame(df: pd.DataFrame) -> np.ndarray:
    if not ARTIFACT:
        raise RuntimeError(MODEL_ERROR or "Model is unavailable.")
    features = ARTIFACT["feature_columns"]
    missing = [column for column in features if column not in df.columns]
    if missing:
        raise ValueError(f"Missing model feature columns: {missing}")
    return ARTIFACT["pipeline"].predict_proba(df[features])[:, 1]


def risk_band(probability: float) -> tuple[str, str, str]:
    threshold = model_threshold()
    if probability >= threshold:
        return (
            "Flagged: elevated severity risk",
            "risk-flag",
            "#dc2626",
        )
    if probability >= threshold * 0.65:
        return (
            "Watch: above-average risk",
            "risk-watch",
            "#d97706",
        )
    return (
        "Below the operating threshold",
        "risk-low",
        "#059669",
    )


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
st.sidebar.markdown("## 🚦 Severity risk")
st.sidebar.caption("STATS19 · 2025 · England & Wales")

NAV_ITEMS = [
    "Risk checker",
    "Batch scoring",
    "Model performance",
    "Data insights",
]
page = st.sidebar.radio("Navigate", NAV_ITEMS, label_visibility="collapsed")

st.sidebar.divider()
if model_available():
    st.sidebar.markdown(
        f"""
        <div class="sidebar-note">
          <b>Model:</b> {ARTIFACT.get('model_name', 'XGBoost')}<br>
          <b>Operating threshold:</b> {model_threshold():.1%}<br>
          <b>Base severe rate:</b> {base_rate():.1%}<br>
          <b>Data:</b> {'available' if HAS_PROCESSED_DATA else 'not found'}
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    st.sidebar.error("Model not loaded")

st.sidebar.divider()
with st.sidebar.expander("How to read the score"):
    st.markdown(
        "The model ranks collisions by the **chance they involve a fatal or "
        "serious injury**. It is a screening aid, not a causal finding.\n\n"
        "At the saved threshold the model deliberately trades precision for "
        "recall: it catches most severe collisions while flagging a sizeable "
        "number of slight ones. Accuracy is **not** the headline metric."
    )


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
      <div class="eyebrow">STATS19 · 2025 · decision support</div>
      <h1>Accident Severity Risk Explorer</h1>
      <p>
        Score a collision record for the probability that it involves a
        <b>fatal or serious</b> injury. Explore the operating point, the
        held-out test performance, and the historical patterns behind the model.
      </p>
    </div>
    """,
    unsafe_allow_html=True,
)

if not model_available():
    st.error("The model could not be loaded.")
    st.code(MODEL_ERROR or "Unknown error")
    st.info(
        "Expected file: `models/xgboost_severity_pipeline.joblib` or "
        "`src/07_deployment/artifacts/xgboost_model.joblib`. "
        "Run `python src/models_for_kaggle/04_xgboost.py` to build it."
    )
    st.stop()


# ---------------------------------------------------------------------------
# Page: risk checker
# ---------------------------------------------------------------------------
def render_result(values: dict, probability: float) -> None:
    label, css_class, colour = risk_band(probability)
    threshold = model_threshold()

    left, right = st.columns([1.05, 1], gap="large")
    with left:
        st.markdown(
            f"""
            <div class="risk-card {css_class}">
              <div class="small-muted">Severity risk</div>
              <div style="font-size:2.2rem;font-weight:800;color:{colour};line-height:1.1;">
                {probability:.1%}
              </div>
              <div style="font-weight:700;color:#0f172a;margin-top:.2rem;">{label}</div>
              <div class="small-muted" style="margin-top:.45rem;">
                Severe = fatal or serious injury. Base rate in 2025 was
                {base_rate():.1%}.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        c1, c2 = st.columns(2)
        c1.metric("Flag threshold", f"{threshold:.1%}")
        c2.metric(
            "Difference",
            f"{probability - threshold:+.1%}",
            delta_color="inverse" if probability >= threshold else "normal",
        )

        if probability >= threshold:
            st.warning(
                "This record is **above the operating threshold**. Prioritise it "
                "for review or intervention, while treating the score as a "
                "screening signal rather than proof of severity."
            )
        else:
            st.success(
                "This record is **below the operating threshold**. It is not "
                "flagged by the model, but operational judgement still matters."
            )

        st.caption(
            "Score is generated by the saved XGBoost pipeline. Do not interpret "
            "it as a causal effect of any single input."
        )

    with right:
        gauge_colour = colour
        steps = [
            {"range": [0, max(threshold * 65, 1)], "color": "#e9f7ef"},
            {"range": [max(threshold * 65, 1), threshold * 100], "color": "#fff5db"},
            {"range": [threshold * 100, 100], "color": "#fde8e3"},
        ]
        fig = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=probability * 100,
                number={"suffix": "%", "font": {"size": 38, "color": "#0f172a"}},
                title={
                    "text": f"Model score<br><span style='font-size:0.78em;color:#64748b'>flag line {threshold:.1%}</span>",
                    "font": {"size": 15},
                },
                gauge={
                    "axis": {
                        "range": [0, 100],
                        "tickwidth": 0,
                        "tickcolor": "#94a3b8",
                        "tickfont": {"size": 10},
                    },
                    "bar": {"color": gauge_colour, "thickness": 0.29},
                    "bgcolor": "white",
                    "borderwidth": 0,
                    "steps": steps,
                    "threshold": {
                        "line": {"color": "#0f172a", "width": 4},
                        "thickness": 0.78,
                        "value": threshold * 100,
                    },
                },
            )
        )
        fig.update_layout(
            height=300,
            margin=dict(l=12, r=12, t=58, b=8),
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    with st.expander("Review the submitted inputs", expanded=False):
        summary = pd.DataFrame(
            [
                ("Latitude / longitude", f"{values['latitude']:.5f}, {values['longitude']:.5f}"),
                ("Local authority", str(values.get("local_authority_highway_current", DEFAULT_LA))),
                ("Road class", CATEGORY_LABELS["first_road_class"].get(values.get("first_road_class"), "Unknown")),
                ("Road type", CATEGORY_LABELS["road_type"].get(values.get("road_type"), "Unknown")),
                ("Speed limit", f"{values.get('speed_limit', '—')} mph"),
                ("Day / hour", f"{CATEGORY_LABELS['day_of_week'].get(values.get('day_of_week'), '—')} · {int(values.get('hour', 0)):02d}:00"),
                ("Light", CATEGORY_LABELS["light_conditions"].get(values.get("light_conditions"), "Unknown")),
                ("Weather", CATEGORY_LABELS["weather_conditions"].get(values.get("weather_conditions"), "Unknown")),
                ("Surface", CATEGORY_LABELS["road_surface_conditions"].get(values.get("road_surface_conditions"), "Unknown")),
                ("Vehicles", str(values.get("number_of_vehicles", 1))),
            ],
            columns=["Input", "Value"],
        )
        st.dataframe(summary, hide_index=True, width="stretch")


if page == "Risk checker":
    st.subheader("Score one collision")
    st.caption("Enter the record details. Derived time, darkness and vehicle-type flags are generated automatically.")

    with st.form("risk_form", border=True):
        with st.expander("📍 Location and road", expanded=True):
            c1, c2, c3 = st.columns([1, 1, 1.2])
            latitude = c1.number_input(
                "Latitude",
                min_value=49.0,
                max_value=61.5,
                value=51.5074,
                step=0.0001,
                format="%.5f",
            )
            longitude = c2.number_input(
                "Longitude",
                min_value=-8.0,
                max_value=2.0,
                value=-0.1278,
                step=0.0001,
                format="%.5f",
            )
            la_code = c3.text_input(
                "Local authority highway code",
                value=DEFAULT_LA,
                help="STATS19 code such as E10000016. Unknown codes are handled safely.",
            )

            c1, c2, c3 = st.columns(3)
            first_road_class = c1.selectbox(
                "First road class",
                CATEGORY_CODES["first_road_class"],
                index=2,
                format_func=lambda code: CATEGORY_LABELS["first_road_class"][code],
            )
            second_road_class = c2.selectbox(
                "Second road class",
                CATEGORY_CODES["second_road_class"],
                index=0,
                format_func=lambda code: CATEGORY_LABELS["second_road_class"][code],
            )
            road_type = c3.selectbox(
                "Road type",
                CATEGORY_CODES["road_type"],
                index=3,
                format_func=lambda code: CATEGORY_LABELS["road_type"][code],
            )

            c1, c2, c3, c4 = st.columns(4)
            speed_limit = c1.selectbox("Speed limit (mph)", SPEED_LIMITS, index=1)
            urban_or_rural = c2.selectbox(
                "Area",
                CATEGORY_CODES["urban_or_rural_area"],
                index=0,
                format_func=lambda code: CATEGORY_LABELS["urban_or_rural_area"][code],
            )
            trunk_road = c3.selectbox(
                "Trunk road",
                CATEGORY_CODES["trunk_road_flag"],
                index=1,
                format_func=lambda code: CATEGORY_LABELS["trunk_road_flag"][code],
            )
            number_of_vehicles = c4.number_input(
                "Number of vehicles",
                min_value=1,
                max_value=17,
                value=2,
                step=1,
            )

            c1, c2 = st.columns(2)
            junction_detail = c1.selectbox(
                "Junction detail",
                CATEGORY_CODES["junction_detail"],
                index=0,
                format_func=lambda code: CATEGORY_LABELS["junction_detail"][code],
            )
            pedestrian_crossing = c2.selectbox(
                "Pedestrian crossing",
                CATEGORY_CODES["pedestrian_crossing"],
                index=0,
                format_func=lambda code: CATEGORY_LABELS["pedestrian_crossing"][code],
            )

        with st.expander("🕒 Time and conditions", expanded=True):
            c1, c2, c3 = st.columns(3)
            day_of_week = c1.selectbox(
                "Day of week",
                CATEGORY_CODES["day_of_week"],
                index=5,
                format_func=lambda code: CATEGORY_LABELS["day_of_week"][code],
            )
            hour = c2.slider("Hour of day", 0, 23, 17, format="%02d:00")
            light_conditions = c3.selectbox(
                "Light conditions",
                CATEGORY_CODES["light_conditions"],
                index=0,
                format_func=lambda code: CATEGORY_LABELS["light_conditions"][code],
            )

            c1, c2 = st.columns(2)
            weather_conditions = c1.selectbox(
                "Weather",
                CATEGORY_CODES["weather_conditions"],
                index=0,
                format_func=lambda code: CATEGORY_LABELS["weather_conditions"][code],
            )
            road_surface = c2.selectbox(
                "Road surface",
                CATEGORY_CODES["road_surface_conditions"],
                index=0,
                format_func=lambda code: CATEGORY_LABELS["road_surface_conditions"][code],
            )

            carriageway_hazards = st.selectbox(
                "Carriageway hazard",
                CATEGORY_CODES["carriageway_hazards"],
                index=0,
                format_func=lambda code: CATEGORY_LABELS["carriageway_hazards"][code],
            )

        with st.expander("🚗 Vehicle mix", expanded=False):
            st.caption("Tick any vehicle type present in the collision.")
            c1, c2, c3, c4, c5, c6 = st.columns(6)
            veh_cycle = c1.checkbox("Cycle", value=False)
            veh_motorcycle = c2.checkbox("Motorcycle", value=False)
            veh_hgv = c3.checkbox("HGV", value=False)
            veh_bus = c4.checkbox("Bus / coach", value=False)
            veh_escooter = c5.checkbox("E-scooter", value=False)
            veh_towing = c6.checkbox("Towing", value=False)

        submitted = st.form_submit_button(
            "Assess severity risk", type="primary", width="stretch"
        )

    if submitted:
        values = {
            "latitude": float(latitude),
            "longitude": float(longitude),
            "local_authority_highway_current": la_code.strip() or np.nan,
            "first_road_class": first_road_class,
            "second_road_class": second_road_class,
            "road_type": road_type,
            "speed_limit": speed_limit,
            "urban_or_rural_area": urban_or_rural,
            "trunk_road_flag": trunk_road,
            "number_of_vehicles": int(number_of_vehicles),
            "junction_detail": junction_detail,
            "pedestrian_crossing": pedestrian_crossing,
            "day_of_week": day_of_week,
            "hour": int(hour),
            "light_conditions": light_conditions,
            "weather_conditions": weather_conditions,
            "road_surface_conditions": road_surface,
            "carriageway_hazards": carriageway_hazards,
            "veh_has_cycle": veh_cycle,
            "veh_has_motorcycle": veh_motorcycle,
            "veh_has_hgv": veh_hgv,
            "veh_has_bus": veh_bus,
            "veh_has_escooter": veh_escooter,
            "veh_has_towing": veh_towing,
        }
        try:
            probability = float(score_frame(feature_frame(values))[0])
            st.session_state["last_result"] = {"values": values, "probability": probability}
        except Exception as exc:
            st.error(f"Could not score this record: {type(exc).__name__}: {exc}")

    if "last_result" in st.session_state:
        st.divider()
        st.subheader("Assessment")
        result = st.session_state["last_result"]
        render_result(result["values"], result["probability"])
        if st.button("Clear assessment"):
            del st.session_state["last_result"]
            st.rerun()


# ---------------------------------------------------------------------------
# Page: batch scoring
# ---------------------------------------------------------------------------
elif page == "Batch scoring":
    st.subheader("Score a table of collisions")
    st.caption(
        "Upload a CSV with one collision per row. Numeric STATS19 codes are "
        "preferred, but the human-readable labels used in this app also work."
    )

    required = [
        "latitude",
        "longitude",
        "speed_limit",
        "number_of_vehicles",
        "day_of_week",
        "hour",
    ]
    template = pd.DataFrame(
        [
            {
                "latitude": 51.5074,
                "longitude": -0.1278,
                "local_authority_highway_current": DEFAULT_LA,
                "first_road_class": 3,
                "second_road_class": 0,
                "road_type": 6,
                "speed_limit": 30,
                "junction_detail": 0,
                "pedestrian_crossing": 0,
                "day_of_week": 6,
                "hour": 17,
                "light_conditions": 1,
                "weather_conditions": 1,
                "road_surface_conditions": 1,
                "carriageway_hazards": np.nan,
                "urban_or_rural_area": 1,
                "trunk_road_flag": 2,
                "number_of_vehicles": 2,
                "veh_has_cycle": False,
                "veh_has_motorcycle": False,
                "veh_has_hgv": False,
                "veh_has_bus": False,
                "veh_has_escooter": False,
                "veh_has_towing": False,
            }
        ]
    )

    c1, c2 = st.columns([1.4, 1])
    with c1:
        uploaded = st.file_uploader("CSV file", type=["csv"])
    with c2:
        st.download_button(
            "Download CSV template",
            template.to_csv(index=False).encode("utf-8"),
            file_name="collision_batch_template.csv",
            mime="text/csv",
            width="stretch",
        )

    if uploaded is None:
        st.info(
            "Required columns: "
            + ", ".join(f"`{column}`" for column in required)
            + ". If `datetime` is supplied, `hour` and `day_of_week` can be omitted."
        )
    else:
        try:
            raw = pd.read_csv(uploaded)
        except Exception as exc:
            st.error(f"Could not read the CSV: {exc}")
            st.stop()

        if raw.empty:
            st.warning("The uploaded file has no rows.")
            st.stop()

        has_time = "datetime" in raw.columns
        missing = [
            column
            for column in required
            if column not in raw.columns
            and not (has_time and column in {"hour", "day_of_week"})
        ]
        if missing:
            st.error("Missing required columns: " + ", ".join(f"`{c}`" for c in missing))
            st.stop()

        try:
            batch = prepare_batch(raw)
            probabilities = score_frame(batch)
        except Exception as exc:
            st.error(f"Could not score the file: {type(exc).__name__}: {exc}")
            st.stop()

        result = raw.copy()
        result["severe_probability"] = probabilities
        result["risk_level"] = [
            "High" if p >= model_threshold() else ("Watch" if p >= model_threshold() * 0.65 else "Low")
            for p in probabilities
        ]
        result["flagged_at_threshold"] = probabilities >= model_threshold()

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Rows scored", f"{len(result):,}")
        m2.metric("Flagged", f"{int(result['flagged_at_threshold'].sum()):,}")
        m3.metric("Mean probability", f"{probabilities.mean():.1%}")
        m4.metric("Highest probability", f"{probabilities.max():.1%}")

        show_cols = [
            column
            for column in [
                "latitude",
                "longitude",
                "day_of_week",
                "hour",
                "speed_limit",
                "road_type",
                "severe_probability",
                "risk_level",
                "flagged_at_threshold",
            ]
            if column in result.columns
        ]
        st.dataframe(
            result[show_cols].sort_values("severe_probability", ascending=False),
            hide_index=True,
            width="stretch",
        )

        if {"latitude", "longitude"}.issubset(result.columns):
            st.markdown("**Flagged records on the map**")
            map_data = result.loc[
                result["flagged_at_threshold"], ["latitude", "longitude"]
            ].dropna()
            if map_data.empty:
                st.info("No flagged records with valid coordinates.")
            else:
                st.map(map_data.rename(columns={"latitude": "lat", "longitude": "lon"}).head(2000))

        st.download_button(
            "Download scored CSV",
            result.to_csv(index=False).encode("utf-8"),
            file_name="scored_collisions.csv",
            mime="text/csv",
            type="primary",
        )
        st.caption(
            "The score is a ranking signal. At the saved threshold the model is "
            "tuned for recall, so expect a meaningful number of false positives."
        )


# ---------------------------------------------------------------------------
# Page: model performance
# ---------------------------------------------------------------------------
elif page == "Model performance":
    st.subheader("Held-out test performance")
    metrics = ARTIFACT.get("test_metrics") or {}
    threshold = model_threshold()
    base = base_rate()
    pr_auc = metrics.get("test_pr_auc")
    roc_auc = metrics.get("test_roc_auc")

    c1, c2, c3, c4 = st.columns(4)
    if pr_auc is not None:
        lift = pr_auc / base if base else np.nan
        c1.metric("PR-AUC", f"{pr_auc:.3f}", f"{lift:.2f}× base rate")
    if roc_auc is not None:
        c2.metric("ROC-AUC", f"{roc_auc:.3f}")
    if metrics.get("test_recall") is not None:
        c3.metric("Recall", f"{metrics['test_recall']:.1%}", f"at t = {threshold:.2f}")
    if metrics.get("test_precision") is not None:
        c4.metric("Precision", f"{metrics['test_precision']:.1%}", f"at t = {threshold:.2f}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Base severe rate", f"{base:.1%}")
    if metrics.get("test_f1") is not None:
        c2.metric("F1", f"{metrics['test_f1']:.3f}")
    if metrics.get("test_accuracy") is not None:
        c3.metric("Accuracy", f"{metrics['test_accuracy']:.1%}")
    if metrics.get("majority_accuracy") is not None:
        c4.metric("Always-slight accuracy", f"{metrics['majority_accuracy']:.1%}")

    st.warning(
        "**Accuracy is not the headline metric.** Severe collisions are only "
        f"~{base:.0%} of the data, so always predicting *slight* already scores "
        f"~{metrics.get('majority_accuracy', 0.74):.0%}. The saved threshold is "
        "recall-oriented; it intentionally accepts more false positives."
    )

    st.divider()
    st.subheader("Curves on the chronological test split")
    test_data = None
    stored_targets = ARTIFACT.get("test_targets")
    stored_probabilities = ARTIFACT.get("test_probabilities")
    if stored_targets is not None and stored_probabilities is not None:
        stored_targets = np.asarray(stored_targets)
        stored_probabilities = np.asarray(stored_probabilities)
        if len(stored_targets) > 0:
            test_data = (stored_targets, stored_probabilities)

    if test_data is None:
        try:
            from feature_engineering_module import build_modeling_table
            from split import split_by_date

            @st.cache_data(show_spinner="Building test predictions…")
            def test_predictions():
                if PROJECT_ROOT is None or not HAS_PROCESSED_DATA:
                    return None
                collisions = pd.read_parquet(DATA_DIR / "collisions_clean.parquet")
                vehicles = pd.read_parquet(DATA_DIR / "vehicles_clean.parquet")
                X, y = build_modeling_table(collisions, vehicles, keep_datetime_for_split=True)
                (_, _), (_, _), (X_test, y_test) = split_by_date(X, y)
                pipeline = load_artifact()["pipeline"]
                probabilities = pipeline.predict_proba(X_test)[:, 1]
                return y_test.to_numpy(), probabilities

            test_data = test_predictions()
        except Exception as exc:
            test_data = None
            st.info(f"Test curves need the repository's processed tables. ({type(exc).__name__})")

    if test_data is None:
        st.info(
            "Held-out predictions were not saved with the model artifact and the "
            "processed parquet tables were not found. The saved metrics above "
            "are still shown, but live curves are unavailable."
        )
    else:
        y_test, probabilities = test_data
        precision, recall, _ = precision_recall_curve(y_test, probabilities)
        fpr, tpr, _ = roc_curve(y_test, probabilities)

        left, right = st.columns(2)
        pr_fig = go.Figure()
        pr_fig.add_trace(
            go.Scatter(
                x=recall,
                y=precision,
                mode="lines",
                name=f"Model (AP={average_precision_score(y_test, probabilities):.3f})",
                line=dict(color="#e4572e", width=3),
            )
        )
        pr_fig.add_hline(
            y=float(np.mean(y_test)),
            line_dash="dash",
            line_color="#64748b",
            annotation_text=f"Base rate {np.mean(y_test):.1%}",
        )
        pr_fig.update_layout(
            title="Precision–recall curve",
            xaxis_title="Recall",
            yaxis_title="Precision",
            height=370,
            margin=dict(l=10, r=10, t=50, b=10),
            legend=dict(orientation="h", y=1.02, x=0),
        )
        left.plotly_chart(pr_fig, width="stretch")

        roc_fig = go.Figure()
        roc_fig.add_trace(
            go.Scatter(
                x=fpr,
                y=tpr,
                mode="lines",
                name=f"Model (AUC={roc_auc_score(y_test, probabilities):.3f})",
                line=dict(color="#0f766e", width=3),
            )
        )
        roc_fig.add_trace(
            go.Scatter(
                x=[0, 1],
                y=[0, 1],
                mode="lines",
                name="Chance",
                line=dict(color="#94a3b8", dash="dash"),
            )
        )
        roc_fig.update_layout(
            title="ROC curve",
            xaxis_title="False positive rate",
            yaxis_title="True positive rate",
            height=370,
            margin=dict(l=10, r=10, t=50, b=10),
            legend=dict(orientation="h", y=1.02, x=0),
        )
        right.plotly_chart(roc_fig, width="stretch")

        st.subheader("Operating-point trade-off")
        rows = []
        for cut in np.round(np.arange(0.10, 0.71, 0.05), 2):
            predicted = probabilities >= cut
            rows.append(
                {
                    "threshold": cut,
                    "flagged_%": 100 * predicted.mean(),
                    "precision": precision_score(y_test, predicted, zero_division=0),
                    "recall": recall_score(y_test, predicted, zero_division=0),
                    "f1": 2
                    * precision_score(y_test, predicted, zero_division=0)
                    * recall_score(y_test, predicted, zero_division=0)
                    / max(
                        precision_score(y_test, predicted, zero_division=0)
                        + recall_score(y_test, predicted, zero_division=0),
                        1e-9,
                    ),
                }
            )
        tradeoff = pd.DataFrame(rows)
        tradeoff["selected"] = np.isclose(tradeoff["threshold"], round(threshold, 2))
        st.dataframe(
            tradeoff.style.format(
                {
                    "threshold": "{:.2f}",
                    "flagged_%": "{:.1f}",
                    "precision": "{:.3f}",
                    "recall": "{:.3f}",
                    "f1": "{:.3f}",
                }
            ),
            hide_index=True,
            width="stretch",
        )
        st.caption(
            "Rows are computed from the chronological Nov–Dec 2025 test split. "
            "The model itself never sees the test labels."
        )

    with st.expander("Why not report accuracy?"):
        st.markdown(
            "The target is imbalanced. At the saved recall-oriented threshold the "
            "model catches most severe collisions but flags many slight ones. "
            "Accuracy therefore falls below the always-slight baseline **by design**.\n\n"
            "Use **PR-AUC vs the base rate** to judge ranking quality, then choose "
            "an operating threshold that matches the intervention budget."
        )


# ---------------------------------------------------------------------------
# Page: data insights
# ---------------------------------------------------------------------------
else:
    st.subheader("Historical patterns in the 2025 data")
    collisions = load_collisions()
    if collisions is None:
        st.info(
            "Processed collision data was not found. Set `ACCIDENT_PROJECT_ROOT` "
            "to the repository root to enable these charts."
        )
    else:
        data = collisions.dropna(subset=["severe"]).copy()
        data["datetime"] = pd.to_datetime(data["datetime"], errors="coerce")
        data["hour"] = data["datetime"].dt.hour
        data["severe"] = data["severe"].astype(int)

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Collisions", f"{len(data):,}")
        c2.metric("Severe", f"{data['severe'].mean():.1%}")
        c3.metric("Fatal or serious", f"{int(data['severe'].sum()):,}")
        c4.metric("Date span", f"{data['datetime'].min():%b %Y} – {data['datetime'].max():%b %Y}")

        tab1, tab2, tab3 = st.tabs(["By hour", "By road type", "By area"])
        with tab1:
            by_hour = (
                data.groupby("hour", observed=True)["severe"]
                .agg(["mean", "size"])
                .reset_index()
                .rename(columns={"mean": "severe_rate", "size": "collisions"})
            )
            fig = px.line(
                by_hour,
                x="hour",
                y="severe_rate",
                markers=True,
                labels={"hour": "Hour of day", "severe_rate": "Severe rate"},
                title="Severe rate by hour of day",
            )
            fig.update_traces(line_color="#e4572e", line_width=3, marker_size=7)
            fig.update_yaxes(tickformat=".0%")
            fig.update_layout(height=390, margin=dict(l=10, r=10, t=50, b=10))
            st.plotly_chart(fig, width="stretch")

        with tab2:
            road_col = "road_type_label" if "road_type_label" in data.columns else "road_type"
            by_road = (
                data.groupby(road_col, observed=True)["severe"]
                .agg(["mean", "size"])
                .reset_index()
                .rename(columns={"mean": "severe_rate", "size": "collisions"})
                .query("collisions >= 100")
                .sort_values("severe_rate", ascending=False)
            )
            fig = px.bar(
                by_road,
                x="severe_rate",
                y=road_col,
                orientation="h",
                text=by_road["severe_rate"].map(lambda value: f"{value:.0%}"),
                labels={"severe_rate": "Severe rate", road_col: "Road type"},
                title="Severe rate by road type (100+ collisions)",
            )
            fig.update_traces(marker_color="#0f766e", textposition="outside")
            fig.update_xaxes(tickformat=".0%")
            fig.update_layout(height=390, margin=dict(l=10, r=10, t=50, b=10))
            st.plotly_chart(fig, width="stretch")

        with tab3:
            la_col = "local_authority_highway_current"
            by_la = (
                data.groupby(la_col, observed=True)["severe"]
                .agg(["mean", "size"])
                .reset_index()
                .rename(columns={"mean": "severe_rate", "size": "collisions"})
                .query("collisions >= 300")
                .sort_values("severe_rate", ascending=False)
                .head(15)
            )
            fig = px.bar(
                by_la,
                x="severe_rate",
                y=la_col,
                orientation="h",
                text=by_la["severe_rate"].map(lambda value: f"{value:.0%}"),
                labels={"severe_rate": "Severe rate", la_col: "Local authority code"},
                title="Highest severe rates by local authority (300+ collisions)",
            )
            fig.update_traces(marker_color="#7c3aed", textposition="outside")
            fig.update_xaxes(tickformat=".0%")
            fig.update_layout(height=430, margin=dict(l=10, r=10, t=50, b=10))
            st.plotly_chart(fig, width="stretch")

        st.caption(
            "These are descriptive patterns, not causal effects. Reporting "
            "practices and exposure also vary across areas and times."
        )


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.divider()
st.caption(
    "Streamlit deployment in src/07_deployment. The folder is currently "
    "untracked; no Git add, commit, or push was performed. "
    "Model and metrics: 2025 STATS19 severe-collision risk ranker."
)
