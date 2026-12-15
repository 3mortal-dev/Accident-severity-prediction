"""Pure data helpers for the STATS19 2025 EDA dashboard.

This module deliberately has no Streamlit dependency so that parsing and
aggregation logic can be unit-tested.  The dashboard-specific cached loaders
live in ``data_loader.py``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

import numpy as np
import pandas as pd
from scipy.stats import chi2, spearmanr

# ---------------------------------------------------------------------------
# Vocabulary
# ---------------------------------------------------------------------------
TABLE_ORDER = ["Collisions", "Vehicles", "Casualties"]
DECISION_ORDER = ["Drop", "Flag", "No Action"]
RARE_TIER_ORDER = ["Ultra-high", "Moderate", "Clean"]
DAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

DECISION_COLORS = {
    "Drop": "#D2553F",
    "Flag": "#DB9A2E",
    "No Action": "#586675",
}
TIER_COLORS = {
    "Ultra-high": "#D2553F",
    "Moderate": "#DB9A2E",
    "Clean": "#0E9384",
}

_TABLE_ALIASES = {
    "collision": "Collisions",
    "collisions": "Collisions",
    "vehicle": "Vehicles",
    "vehicles": "Vehicles",
    "casualty": "Casualties",
    "casualties": "Casualties",
}

_DECISION_ALIASES = {
    "drop": "Drop",
    "flag": "Flag",
    "no action": "No Action",
    "no_action": "No Action",
    "none": "No Action",
}

# Human-readable labels.  The audit table keeps the raw code as a monospace
# sub-label for traceability, but chart axes never show snake_case.
LABEL_OVERRIDES = {
    "age_of_casualty_label": "Casualty age (label)",
    "age_of_driver": "Driver age",
    "age_of_driver_label": "Driver age (label)",
    "age_of_vehicle": "Vehicle age",
    "carriageway_hazards": "Carriageway hazards",
    "carriageway_hazards_historic": "Carriageway hazards (historic)",
    "casualty_class": "Casualty class",
    "casualty_type": "Casualty type",
    "collision_year": "Collision year",
    "driver_distance_banding": "Driver distance band",
    "driver_distance_banding_label": "Driver distance band (label)",
    "driver_imd_decile": "Driver IMD decile",
    "driver_imd_decile_label": "Driver IMD decile (label)",
    "engine_capacity_cc": "Engine capacity (cc)",
    "engine_capacity_cc_label": "Engine capacity (label)",
    "first_road_class": "First road class",
    "first_road_class_label": "First road class (label)",
    "first_road_number": "First road number",
    "generic_make_model": "Vehicle make & model",
    "generic_make_model_label": "Vehicle make & model (label)",
    "hit_object_in_carriageway": "Hit object in carriageway",
    "hit_object_in_carriageway_label": "Hit object in carriageway (label)",
    "hit_object_off_carriageway": "Hit object off carriageway",
    "hit_object_off_carriageway_label": "Hit object off carriageway (label)",
    "junction_detail": "Junction detail",
    "junction_detail_historic": "Junction detail (historic)",
    "junction_detail_historic_label": "Junction detail (historic, label)",
    "light_conditions": "Light conditions",
    "local_authority_district": "Local authority district",
    "local_authority_highway": "Highway authority",
    "local_authority_highway_current": "Highway authority (current)",
    "local_authority_highway_current_label": "Highway authority (current, label)",
    "local_authority_ons_district": "Local authority (ONS district)",
    "local_authority_ons_district_label": "Local authority (ONS district, label)",
    "lsoa_of_accident_location": "Collision LSOA",
    "lsoa_of_casualty": "Casualty LSOA",
    "lsoa_of_driver": "Driver LSOA",
    "pedestrian_crossing_human_control_historic": "Pedestrian crossing control (historic)",
    "pedestrian_crossing_physical_facilities_historic": "Pedestrian crossing facilities (historic)",
    "propulsion_code": "Propulsion type",
    "propulsion_code_label": "Propulsion type (label)",
    "road_surface_conditions": "Road surface",
    "road_surface_conditions_label": "Road surface (label)",
    "road_type": "Road type",
    "road_type_label": "Road type (label)",
    "second_road_number": "Second road number",
    "skidding_and_overturning": "Skidding & overturning",
    "skidding_and_overturning_label": "Skidding & overturning (label)",
    "special_conditions_at_site": "Special conditions at site",
    "speed_limit": "Speed limit",
    "speed_limit_label": "Speed limit (label)",
    "towing_and_articulation": "Towing & articulation",
    "towing_and_articulation_label": "Towing & articulation (label)",
    "urban_or_rural_area": "Urban vs rural",
    "urban_or_rural_area_label": "Urban vs rural (label)",
    "vehicle_left_hand_drive": "Left-hand drive",
    "vehicle_left_hand_drive_label": "Left-hand drive (label)",
    "vehicle_leaving_carriageway": "Vehicle leaving carriageway",
    "vehicle_leaving_carriageway_label": "Vehicle leaving carriageway (label)",
    "vehicle_location_restricted_lane": "Restricted lane",
    "vehicle_location_restricted_lane_historic": "Restricted lane (historic)",
    "vehicle_manoeuvre": "Vehicle manoeuvre",
    "vehicle_manoeuvre_historic": "Vehicle manoeuvre (historic)",
    "vehicle_manoeuvre_historic_label": "Vehicle manoeuvre (historic, label)",
    "vehicle_manoeuvre_label": "Vehicle manoeuvre (label)",
    "vehicle_reference": "Vehicle reference",
    "vehicle_type": "Vehicle type",
    "vehicle_type_label": "Vehicle type (label)",
    "weather_conditions": "Weather",
    "weather_conditions_label": "Weather (label)",
}

_ACRONYMS = {
    "cc": "cc",
    "dbscan": "DBSCAN",
    "eda": "EDA",
    "hgv": "HGV",
    "imd": "IMD",
    "lsoa": "LSOA",
    "ons": "ONS",
    "pr": "PR",
    "roc": "ROC",
}

CATEGORY_OVERRIDES = {
    "Darkness - lights lit": "Darkness · lights lit",
    "Darkness - no lighting": "Darkness · no lighting",
    "Darkness - lights unlit": "Darkness · lights unlit",
    "Darkness - lighting unknown": "Darkness · lighting unknown",
    "Fine no high winds": "Fine, no high winds",
    "Raining no high winds": "Raining, no high winds",
    "Raining + high winds": "Raining + high winds",
    "Fine + high winds": "Fine + high winds",
    "Snowing no high winds": "Snowing, no high winds",
    "Snowing + high winds": "Snowing + high winds",
    "Fog or mist": "Fog or mist",
    "unknown (self reported)": "Unknown (self-reported)",
    "Wet or damp": "Wet or damp",
    "Frost or ice": "Frost or ice",
    "Flood over 3cm. deep": "Flood over 3 cm",
    "Not at junction or within 20 metres": "Not at a junction",
    "T or staggered junction": "T or staggered junction",
    "Junction with more than four arms (not roundabout)": "More than four arms",
    "Using private drive or entrance": "Private drive / entrance",
    "Other junction": "Other junction",
    "Crossroads": "Crossroads",
    "Roundabout": "Roundabout",
    "Unclassified": "Unclassified",
    "Motorway": "Motorway",
    "A(M)": "A(M)",
    "Single carriageway": "Single carriageway",
    "Dual carriageway": "Dual carriageway",
    "One way street": "One-way street",
    "Slip road": "Slip road",
    "Unknown": "Unknown",
}

FEATURE_SPECS: dict[str, dict[str, str]] = {
    "Speed limit": {"column": "speed_limit", "kind": "speed"},
    "Road class": {"column": "first_road_class_label", "kind": "label"},
    "Light conditions": {"column": "light_conditions_label", "kind": "label"},
    "Road surface": {"column": "road_surface_conditions_label", "kind": "label"},
    "Weather": {"column": "weather_conditions_label", "kind": "label"},
    "Urban vs rural": {"column": "urban_or_rural_area_label", "kind": "label"},
    "Junction detail": {"column": "junction_detail_label", "kind": "label"},
}

VEHICLE_FLAGS = {
    "is_motorcycle": "Motorcycle involved",
    "is_cycle": "Pedal cycle involved",
    "is_hgv": "HGV involved",
    "is_bus": "Bus or coach involved",
    "is_escooter": "E-scooter involved",
    "is_towing": "Towing / articulation",
}

# --- verified reference values (docs/hotspots_findings.md) -----------------
NAMED_HOTSPOTS = [
    {
        "area": "Central Westminster",
        "severe": 115,
        "total": 464,
        "detail": "Largest volume hotspot; 59 then 56 severe across halves.",
        "lat": 51.512,
        "lon": -0.145,
    },
    {
        "area": "Hackney",
        "severe": 47,
        "total": 198,
        "detail": "Night-time economy corridor; 28% weekend share.",
        "lat": 51.545,
        "lon": -0.075,
    },
    {
        "area": "Southwark",
        "severe": 44,
        "total": 158,
        "detail": "Arterial-plus-junction pattern; steady across halves.",
        "lat": 51.495,
        "lon": -0.095,
    },
    {
        "area": "City of London",
        "severe": 43,
        "total": 128,
        "detail": "Highest rate; morning peak at Aldgate.",
        "lat": 51.515,
        "lon": -0.088,
    },
    {
        "area": "Kensington & Chelsea",
        "severe": 29,
        "total": 102,
        "detail": "A3220 corridor; above-national severity.",
        "lat": 51.492,
        "lon": -0.178,
    },
    {
        "area": "Wandsworth",
        "severe": 28,
        "total": 117,
        "detail": "Most perfectly persistent pair (14 / 14 split).",
        "lat": 51.462,
        "lon": -0.195,
    },
    {
        "area": "Haringey",
        "severe": 26,
        "total": 115,
        "detail": "Persistent in count; unremarkable severity.",
        "lat": 51.585,
        "lon": -0.105,
    },
    {
        "area": "Hammersmith & Fulham",
        "severe": 16,
        "total": 56,
        "detail": "Single cell on the Hammersmith gyratory.",
        "lat": 51.490,
        "lon": -0.225,
    },
    {
        "area": "Liverpool city centre",
        "severe": 16,
        "total": 58,
        "detail": "Only non-London survivor; weekend/night economy.",
        "lat": 53.405,
        "lon": -2.985,
    },
]

DBSCAN_SUMMARY = {
    "clusters": 21,
    "top5_severe": 138,
    "ari": 0.67,
    "eps_m": 300,
    "min_samples": 10,
}

HOTSPOT_REMAP = {"E08000038": "Barnsley", "E08000039": "Sheffield"}


# ---------------------------------------------------------------------------
# Formatting / labels
# ---------------------------------------------------------------------------
def humanize_column(name: object) -> str:
    """Turn a snake_case field name into a readable label."""
    if name is None or (isinstance(name, float) and np.isnan(name)):
        return "Unknown"
    raw = str(name)
    if raw in LABEL_OVERRIDES:
        return LABEL_OVERRIDES[raw]
    words = []
    for word in raw.replace("-", " ").split("_"):
        if not word:
            continue
        words.append(_ACRONYMS.get(word.lower(), word.capitalize()))
    return " ".join(words) or "Unknown"


def humanize_decision(value: object) -> str:
    return _DECISION_ALIASES.get(str(value).strip().lower(), str(value).strip())


def humanize_table(value: object) -> str:
    return _TABLE_ALIASES.get(str(value).strip().lower(), str(value).strip().title())


def humanize_category(value: object) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "Unknown"
    raw = str(value).strip()
    if raw in CATEGORY_OVERRIDES:
        return CATEGORY_OVERRIDES[raw]
    return raw


def format_int(value: float | int | None) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "—"
    return f"{int(round(value)):,}"


def format_pct(value: float | None, digits: int = 1) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "—"
    return f"{value * 100:.{digits}f}%"


def format_bn(value: float | None) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "—"
    return f"{value:,.2f} bn"


# ---------------------------------------------------------------------------
# Markdown parsing
# ---------------------------------------------------------------------------
def _section(markdown: str, heading: str) -> str:
    marker = f"## {heading}"
    start = markdown.find(marker)
    if start < 0:
        return ""
    start += len(marker)
    rest = markdown[start:]
    match = re.search(r"\n##\s+", rest)
    return rest[: match.start()] if match else rest


def _md_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def parse_percent(value: object) -> float | None:
    if value is None:
        return None
    text = str(value).strip().replace("%", "").replace(",", "")
    if not text:
        return None
    try:
        return float(text) / 100.0
    except ValueError:
        return None


def parse_eda_decisions(markdown: str) -> pd.DataFrame:
    """Parse the 81-row decision log, including sparse rows."""
    section = _section(markdown, "Decisions Table")
    rows: list[dict[str, object]] = []
    for line in section.splitlines():
        if not re.match(r"^\|\s*\d{3}", line):
            continue
        cells = _md_cells(line)
        if len(cells) < 8:
            continue
        cells += [""] * (10 - len(cells))
        raw_pct = cells[5]
        pct = parse_percent(raw_pct)
        if pct is None:
            # A few rows record the percentage in the problem text instead.
            match = re.search(r"([\d.]+)\s*%", cells[3])
            if match:
                pct = float(match.group(1)) / 100.0
        rows.append(
            {
                "id": cells[0],
                "table": humanize_table(cells[1]),
                "column": cells[2],
                "problem": cells[3],
                "data_type": cells[4],
                "pct_missing_raw": raw_pct,
                "pct_missing": pct,
                "decision": humanize_decision(cells[6]),
                "reason": cells[7],
                "owner": cells[8],
            }
        )
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df["column_label"] = df["column"].map(humanize_column)
    df["missingness_group"] = df.apply(_missingness_group, axis=1)
    df["recommended_action"] = df["decision"].map(
        {
            "Drop": "Drop or replace with a derived feature",
            "Flag": "Flag / handle after the train-test split",
            "No Action": "Keep and fill explicitly",
        }
    )
    df["is_derived_flag"] = df["column"].isin(
        [
            "hit_object_in_carriageway",
            "hit_object_off_carriageway",
            "skidding_and_overturning",
        ]
    )
    return df


def _missingness_group(row: pd.Series) -> str:
    column = str(row["column"])
    decision = str(row["decision"])
    pct = row["pct_missing"]
    if column in {
        "hit_object_in_carriageway",
        "hit_object_off_carriageway",
        "skidding_and_overturning",
    }:
        return "Derived binary flags"
    if decision == "Drop" and (
        (pct is not None and pct >= 0.86)
        or "_historic" in column
        or pct == 1.0
        or column
        in {
            "age_of_vehicle",
            "speed_limit_label",
            "local_authority_district",
            "local_authority_district_label",
            "local_authority_highway_current_label",
        }
    ):
        return "Historic & 100%-null drops"
    if decision == "Flag" and pct is not None and pct > 0:
        return "Structural missingness flagged"
    return "Other logged decisions"


def dedupe_audit_rows(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Consolidate duplicate collision_year decisions, keeping the first."""
    if df.empty:
        return df, 0
    mask = df["column"].eq("collision_year")
    duplicates = int(mask.sum() - 1) if mask.any() else 0
    if duplicates <= 0:
        return df.copy(), 0
    keep = df.loc[~mask].copy()
    first = df.loc[mask].head(1)
    return pd.concat([first, keep], ignore_index=True), duplicates


def parse_eda_anomalies(markdown: str) -> pd.DataFrame:
    section = _section(markdown, "Imposible values")
    if not section:
        section = _section(markdown, "Impossible values")
    rows: list[dict[str, object]] = []
    for line in section.splitlines():
        if not re.match(r"^\|\s*\d{3}", line):
            continue
        cells = _md_cells(line)
        if len(cells) < 7:
            continue
        cells += [""] * (10 - len(cells))
        try:
            count = int(float(cells[5].replace(",", "")))
        except ValueError:
            count = 0
        rows.append(
            {
                "id": cells[0],
                "table": humanize_table(cells[1]),
                "column": cells[2],
                "finding": cells[3],
                "detail": cells[4],
                "count": count,
                "pct": parse_percent(cells[6]),
                "owner": cells[8] if len(cells) > 8 else "",
            }
        )
    return pd.DataFrame(rows)


def parse_rare_categories(markdown: str) -> pd.DataFrame:
    section = _section(markdown, "Rare Categories Summary")
    if not section:
        section = markdown
    rows: list[dict[str, object]] = []
    for line in section.splitlines():
        if not re.match(r"^\|\s*\d{3}", line):
            continue
        cells = _md_cells(line)
        if len(cells) < 4:
            continue
        table = humanize_table(cells[1])
        if table not in TABLE_ORDER:
            continue
        try:
            nrare = int(float(cells[3].replace(",", "")))
        except ValueError:
            continue
        rows.append(
            {
                "no": cells[0],
                "table": table,
                "column": cells[2],
                "n_rare": nrare,
                "owner": cells[5] if len(cells) > 5 else "",
            }
        )
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df["column_label"] = df["column"].map(humanize_column)
    df["tier"] = df["n_rare"].map(rare_tier)
    df["recommended_action"] = df["tier"].map(
        {
            "Ultra-high": "Drop, hash, or exclude",
            "Moderate": "Group rare levels into “Other”",
            "Clean": "No rare-category action",
        }
    )
    return df


def rare_tier(n_rare: int) -> str:
    if n_rare >= 100:
        return "Ultra-high"
    if n_rare > 0:
        return "Moderate"
    return "Clean"


# ---------------------------------------------------------------------------
# Aggregations
# ---------------------------------------------------------------------------
def ensure_datetime(df: pd.DataFrame, column: str = "date") -> pd.DataFrame:
    out = df.copy()
    if column in out.columns and not pd.api.types.is_datetime64_any_dtype(out[column]):
        out[column] = pd.to_datetime(out[column], errors="coerce")
    return out


def class_balance(collisions: pd.DataFrame) -> dict[str, float]:
    labels = collisions["collision_severity_label"].fillna("Unknown")
    counts = labels.value_counts()
    fatal = int(counts.get("Fatal", 0))
    serious = int(counts.get("Serious", 0))
    slight = int(counts.get("Slight", 0))
    total = int(len(collisions))
    severe = fatal + serious
    return {
        "total": total,
        "fatal": fatal,
        "serious": serious,
        "slight": slight,
        "severe": severe,
        "severe_rate": severe / total if total else 0.0,
        "fatal_rate": fatal / total if total else 0.0,
        "serious_rate": serious / total if total else 0.0,
        "slight_rate": slight / total if total else 0.0,
    }


def monthly_summary(collisions: pd.DataFrame) -> pd.DataFrame:
    df = ensure_datetime(collisions)
    df = df.dropna(subset=["date"]).copy()
    df["month"] = df["date"].dt.month
    out = (
        df.groupby("month", observed=True)
        .agg(collisions=("severe", "size"), severe=("severe", "sum"))
        .reindex(range(1, 13), fill_value=0)
        .reset_index()
    )
    out["severe_rate"] = out["severe"] / out["collisions"].replace(0, np.nan)
    out["month_label"] = [
        pd.Timestamp(2025, month, 1).strftime("%b") for month in out["month"]
    ]
    out["split"] = np.select(
        [out["month"] <= 8, out["month"] <= 10],
        ["Train", "Validation"],
        default="Test",
    )
    return out


def time_heatmap(collisions: pd.DataFrame) -> pd.DataFrame:
    df = collisions.copy()
    df["hour"] = pd.to_numeric(
        df["time"].astype(str).str.slice(0, 2), errors="coerce"
    )
    df = df.dropna(subset=["hour"])
    df["hour"] = df["hour"].astype(int)
    df["day"] = df["day_of_week_label"].fillna("Unknown")
    out = (
        df.groupby(["day", "hour"], observed=True)
        .agg(collisions=("severe", "size"), severe=("severe", "sum"))
        .reset_index()
    )
    out["severe_rate"] = out["severe"] / out["collisions"].replace(0, np.nan)
    days = [day for day in DAY_ORDER if day in set(out["day"])] + [
        day for day in out["day"].unique() if day not in DAY_ORDER
    ]
    out["day"] = pd.Categorical(out["day"], categories=days, ordered=True)
    return out.sort_values(["day", "hour"]).reset_index(drop=True)


def feature_rates(
    collisions: pd.DataFrame, feature: str, min_count: int = 0
) -> pd.DataFrame:
    spec = FEATURE_SPECS[feature]
    column = spec["column"]
    if column not in collisions.columns:
        return pd.DataFrame(columns=["category", "collisions", "severe", "severe_rate"])
    if spec["kind"] == "speed":
        raw = pd.to_numeric(collisions[column], errors="coerce")
        category = raw.map(lambda value: f"{int(value)} mph" if pd.notna(value) else "Unknown")
    else:
        category = collisions[column].map(humanize_category).fillna("Unknown")
    work = pd.DataFrame(
        {"category": category, "severe": collisions["severe"].astype(int)}
    )
    out = (
        work.groupby("category", observed=True)
        .agg(collisions=("severe", "size"), severe=("severe", "sum"))
        .reset_index()
    )
    out = out[out["collisions"] >= min_count].copy()
    out["severe_rate"] = out["severe"] / out["collisions"].replace(0, np.nan)
    return out.sort_values("severe_rate", ascending=False).reset_index(drop=True)


def _bool_series(series: pd.Series) -> pd.Series:
    return series.fillna(False).astype(bool)


def collision_vehicle_flags(vehicles: pd.DataFrame) -> pd.DataFrame:
    """Collision-level presence flags derived from the vehicle table."""
    vt = vehicles["vehicle_type_label"].fillna("").astype(str)
    flags = pd.DataFrame(
        {
            "collision_index": vehicles["collision_index"],
            "is_motorcycle": _bool_series(
                vt.str.contains("Motorcycle", case=False, regex=False)
                | vt.eq("Electric motorcycle")
            ),
            "is_cycle": _bool_series(vt.eq("Pedal cycle")),
            "is_hgv": _bool_series(vt.str.startswith("Goods")),
            "is_bus": _bool_series(
                vt.str.contains("Bus or coach", case=False, regex=False)
                | vt.str.contains("Minibus", case=False, regex=False)
            ),
            "is_escooter": _bool_series(
                pd.to_numeric(vehicles["escooter_flag"], errors="coerce").eq(1)
                | vt.eq("Personal powered transporter")
            ),
            "is_towing": _bool_series(
                ~vehicles["towing_and_articulation_label"]
                .fillna("No tow/articulation")
                .isin(["No tow/articulation"])
            ),
        }
    )
    return flags.groupby("collision_index", observed=True)[list(VEHICLE_FLAGS)].any()


def vehicle_flag_rates(
    collisions: pd.DataFrame, flags: pd.DataFrame
) -> pd.DataFrame:
    merged = collisions[["collision_index", "severe"]].merge(
        flags, left_on="collision_index", right_index=True, how="left"
    )
    baseline = float(merged["severe"].mean()) if len(merged) else 0.0
    rows = []
    for flag, label in VEHICLE_FLAGS.items():
        if flag not in merged.columns:
            continue
        mask = merged[flag].fillna(False).astype(bool)
        n = int(mask.sum())
        severe = int(merged.loc[mask, "severe"].sum())
        rate = severe / n if n else np.nan
        rows.append(
            {
                "flag": label,
                "collisions": n,
                "severe": severe,
                "severe_rate": rate,
                "lift": (rate / baseline) if baseline and pd.notna(rate) else np.nan,
                "baseline": baseline,
            }
        )
    return pd.DataFrame(rows).sort_values("severe_rate", ascending=False)


def casualty_summary(casualties: pd.DataFrame) -> dict[str, object]:
    severity_map = {1: "Fatal", 2: "Serious", 3: "Slight"}
    class_map = {1: "Driver / rider", 2: "Passenger", 3: "Pedestrian"}
    severity = casualties["casualty_severity"].map(severity_map).fillna("Unknown")
    cas_class = casualties["casualty_class"].map(class_map).fillna("Unknown")
    return {
        "total": int(len(casualties)),
        "fatal": int(severity.eq("Fatal").sum()),
        "serious": int(severity.eq("Serious").sum()),
        "slight": int(severity.eq("Slight").sum()),
        "driver_rider": int(cas_class.eq("Driver / rider").sum()),
        "passenger": int(cas_class.eq("Passenger").sum()),
        "pedestrian": int(cas_class.eq("Pedestrian").sum()),
        "distinct_types": int(casualties["casualty_type"].nunique(dropna=True)),
        "age_missing": float(casualties["age_of_casualty"].isna().mean()),
        "sex_missing": float(casualties["sex_of_casualty"].isna().mean()),
    }


def compute_exposure(
    collisions: pd.DataFrame, traffic: pd.DataFrame
) -> pd.DataFrame:
    """Merge severe collisions with DfT 2025 local-authority vehicle-km."""
    if traffic.empty:
        return pd.DataFrame()
    traffic = traffic.copy()
    if "year" in traffic.columns:
        traffic = traffic[traffic["year"] == 2025].copy()
    traffic = traffic.rename(
        columns={
            "local_authority_code": "hw",
            "local_authority_name": "authority",
            "all_motor_vehicles": "veh_km",
        }
    )
    needed = {"hw", "authority", "veh_km"}
    if not needed.issubset(traffic.columns):
        return pd.DataFrame()
    traffic = traffic[["hw", "authority", "veh_km"]].dropna(subset=["hw", "veh_km"])

    work = collisions.copy()
    work["hw"] = work["local_authority_highway"].astype(str)
    labels = (
        work.loc[work["local_authority_highway_label"].notna()]
        .groupby("hw", observed=True)["local_authority_highway_label"]
        .first()
    )
    agg = (
        work.groupby("hw", observed=True)
        .agg(crashes=("severe", "size"), severe=("severe", "sum"))
        .reset_index()
    )
    agg["hw_label"] = agg["hw"].map(labels)
    merged = agg.merge(traffic, on="hw", how="left")

    unmatched = merged[merged["authority"].isna()].copy()
    if not unmatched.empty:
        unmatched["lookup_name"] = unmatched["hw"].map(HOTSPOT_REMAP).fillna(
            unmatched["hw_label"]
        )
        by_name = traffic.set_index("authority")
        unmatched["hw_new"] = unmatched["lookup_name"].map(by_name["hw"])
        for column in ["veh_km"]:
            unmatched[column] = unmatched["lookup_name"].map(by_name[column])
        unmatched["authority"] = unmatched["lookup_name"]
        merged = pd.concat(
            [
                merged[merged["authority"].notna()],
                unmatched.drop(columns=["lookup_name", "hw_new"]),
            ],
            ignore_index=True,
        )

    merged = merged.dropna(subset=["veh_km"]).copy()
    merged["authority"] = merged["authority"].fillna(merged["hw_label"]).fillna(
        merged["hw"]
    )
    merged["bvkm"] = merged["veh_km"] / 1e9
    merged["severe_rate"] = merged["severe"] / merged["crashes"].replace(0, np.nan)
    merged["severe_per_bvkm"] = merged["severe"] / merged["bvkm"].replace(0, np.nan)
    merged["crashes_per_bvkm"] = merged["crashes"] / merged["bvkm"].replace(0, np.nan)
    merged["rank_raw"] = merged["severe"].rank(ascending=False, method="min").astype(int)
    merged["rank_adj"] = (
        merged["severe_per_bvkm"].rank(ascending=False, method="min").astype(int)
    )
    lo = chi2.ppf(0.025, 2 * merged["severe"].clip(lower=1)) / 2
    hi = chi2.ppf(0.975, 2 * (merged["severe"] + 1)) / 2
    merged["spb_lo"] = lo / merged["bvkm"]
    merged["spb_hi"] = hi / merged["bvkm"]
    return merged.sort_values("severe_per_bvkm", ascending=False).reset_index(drop=True)


def _spearman(x: pd.Series, y: pd.Series) -> float:
    """Spearman rho that tolerates pandas object dtypes and missing values."""
    left = pd.to_numeric(pd.Series(x), errors="coerce").to_numpy(dtype=float)
    right = pd.to_numeric(pd.Series(y), errors="coerce").to_numpy(dtype=float)
    mask = np.isfinite(left) & np.isfinite(right)
    if mask.sum() < 2:
        return float("nan")
    result = spearmanr(left[mask], right[mask])
    return float(result.statistic)


def exposure_summary(exposure: pd.DataFrame) -> dict[str, object]:
    if exposure.empty:
        return {
            "gb_average": 0.0,
            "rho": 0.0,
            "top_rate": [],
            "top_raw": [],
        }
    total_severe = float(exposure["severe"].sum())
    total_bn = float(exposure["bvkm"].sum())
    gb_average = total_severe / total_bn if total_bn else 0.0
    rho = _spearman(exposure["severe"], exposure["severe_per_bvkm"])
    elasticity = float("nan")
    mask = (exposure["severe"] > 0) & (exposure["bvkm"] > 0)
    if mask.sum() >= 2:
        elasticity = float(
            np.polyfit(
                np.log(exposure.loc[mask, "bvkm"].to_numpy(dtype=float)),
                np.log(exposure.loc[mask, "severe"].to_numpy(dtype=float)),
                1,
            )[0]
        )
    return {
        "gb_average": gb_average,
        "rho": rho,
        "elasticity": elasticity,
        "authorities": int(len(exposure)),
        "crashes": int(exposure["crashes"].sum()),
        "severe": int(exposure["severe"].sum()),
        "top_rate": exposure.nlargest(10, "severe_per_bvkm").to_dict("records"),
        "top_raw": exposure.nlargest(10, "severe").to_dict("records"),
    }


def compute_persistence(collisions: pd.DataFrame) -> dict[str, object]:
    """Reproduce the 0.01° half-year persistence screen."""
    df = ensure_datetime(collisions).dropna(subset=["latitude", "longitude", "date"]).copy()
    df["lat_bin"] = np.floor(df["latitude"] / 0.01) * 0.01
    df["lon_bin"] = np.floor(df["longitude"] / 0.01) * 0.01
    df["half"] = np.where(df["date"].dt.month <= 6, "H1", "H2")
    grouped = (
        df.groupby(["lat_bin", "lon_bin", "half"], observed=True)
        .agg(total=("severe", "size"), severe=("severe", "sum"))
        .reset_index()
    )
    pivoted = grouped.pivot(
        index=["lat_bin", "lon_bin"], columns="half", values=["total", "severe"]
    ).fillna(0)
    pivoted.columns = [f"{a}_{b}" for a, b in pivoted.columns]
    pivoted = pivoted.reset_index()
    for column in ["total_H1", "total_H2", "severe_H1", "severe_H2"]:
        if column not in pivoted.columns:
            pivoted[column] = 0
        pivoted[column] = pd.to_numeric(pivoted[column], errors="coerce").fillna(0)
    eligible = pivoted[
        (pivoted["total_H1"] >= 10) & (pivoted["total_H2"] >= 10)
    ].copy()
    q1 = eligible["severe_H1"].quantile(0.8)
    q2 = eligible["severe_H2"].quantile(0.8)
    eligible["top20"] = (eligible["severe_H1"] > q1) & (
        eligible["severe_H2"] > q2
    )
    eligible["rate_H1"] = eligible["severe_H1"] / eligible["total_H1"].replace(0, np.nan)
    eligible["rate_H2"] = eligible["severe_H2"] / eligible["total_H2"].replace(0, np.nan)
    la = (
        df.groupby(["lat_bin", "lon_bin"], observed=True)[
            "local_authority_ons_district_label"
        ]
        .agg(lambda series: series.dropna().iat[0] if series.notna().any() else "Unknown")
        .reset_index()
        .rename(columns={"local_authority_ons_district_label": "authority"})
    )
    eligible = eligible.merge(la, on=["lat_bin", "lon_bin"], how="left")
    rho = {
        "severe_count": _spearman(eligible["severe_H1"], eligible["severe_H2"]),
        "severe_rate": _spearman(eligible["rate_H1"], eligible["rate_H2"]),
        "total": _spearman(eligible["total_H1"], eligible["total_H2"]),
    }
    return {
        "cells": eligible,
        "eligible_count": int(len(eligible)),
        "top20_count": int(eligible["top20"].sum()),
        "rho": rho,
        "q1": float(q1),
        "q2": float(q2),
    }


# ---------------------------------------------------------------------------
# Filtering
# ---------------------------------------------------------------------------
def filter_collisions(
    collisions: pd.DataFrame,
    urban_rural: Iterable[str] | None = None,
    road_classes: Iterable[str] | None = None,
    severities: Iterable[str] | None = None,
) -> pd.DataFrame:
    out = collisions
    if urban_rural:
        values = list(urban_rural)
        out = out[out["urban_or_rural_area_label"].isin(values)]
    if road_classes:
        values = list(road_classes)
        out = out[out["first_road_class_label"].isin(values)]
    if severities:
        values = list(severities)
        out = out[out["collision_severity_label"].isin(values)]
    return out
