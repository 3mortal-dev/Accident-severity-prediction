"""Clean the STATS19 vehicles table (2025).

Team scope: replace fake nulls with NaN. Outliers and consistency checks belong to EDA.
Imputation belongs after the train/test split.

Usage (from the repo root):
    python src/03_cleaning/clean_vehicles.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW_FILE = ROOT / "data/raw/vehicles_raw_2025.csv"
GUIDE_FILE = ROOT / "data/raw/code_guide_2025.xlsx"
# GUIDE_SHEET = "2024_code_list"
OUT_FILE = ROOT / "data/processed/vehicles_clean.parquet"

KEY = ["collision_index", "vehicle_reference"]
ID_COLUMNS = KEY + ["collision_year", "collision_ref_no"]

# -1 means "data missing or out of range" (or "Undefined") wherever it appears.
# Extra codes that mean "the value is not known", decided per column from the 2025 guide.
EXTRA_MISSING_CODES = {
    "vehicle_type": [99],
    "towing_and_articulation": [9],
    "vehicle_manoeuvre_historic": [99],
    "vehicle_manoeuvre": [99],
    "vehicle_direction_from": [9],
    "vehicle_direction_to": [9],
    "vehicle_location_restricted_lane_historic": [99],
    "vehicle_location_restricted_lane": [99],
    "junction_location": [9],
    "skidding_and_overturning": [9, 0],
    "hit_object_in_carriageway": [99, 0],
    "vehicle_leaving_carriageway": [9],
    "hit_object_off_carriageway": [99, 0],
    "first_point_of_impact": [9],
    "vehicle_left_hand_drive": [9],
    "journey_purpose_of_driver_historic": [6],
    "journey_purpose_of_driver": [6],
    "sex_of_driver": [3],
}

# Sound like "unknown" but still carry information, so they stay as categories.
KEPT_ON_PURPOSE = {
    "vehicle_type": [97, 98],  # motorcycle, unknown cc / goods vehicle, unknown weight
    "journey_purpose_of_driver_historic": [15],  # "Other/Not known"
}
UNKNOWN_WORDS = "missing|unknown|not known|undefined"


def load_raw(path=RAW_FILE) -> pd.DataFrame:
    return pd.read_csv(path, dtype={"collision_index": str, "collision_ref_no": str},
                       low_memory=False)


def load_guide(path=GUIDE_FILE) -> pd.DataFrame:
    """Vehicle rows of the guide. Only empty cells are null: by default pandas
    also turns the guide's label "None" (code 0) into NaN."""
    guide = pd.read_excel(path, keep_default_na=False, na_values=[""])
    guide.columns = (
        guide.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("-", "_")
    )
    guide = guide.rename(columns={"field_name": "field", "code/format": "code"})
    return guide[guide["table"].astype(str).str.strip().str.lower() == "vehicle"]


def code_labels(guide: pd.DataFrame) -> dict:
    """{column: {code: label}} for coded columns (more than the lone -1 row)."""
    mappings = {}
    for field, rows in guide.dropna(subset=["code", "label"]).groupby("field", sort=False):
        pairs = {int(c): str(l).strip() for c, l in zip(rows["code"], rows["label"])}
        if set(pairs) != {-1}:
            mappings[field] = pairs
    return mappings


def codes_not_in_guide(df: pd.DataFrame, mappings: dict) -> dict:
    """Run on the raw table. -1 is always handled, even where its label is blank."""
    found = {}
    for col, pairs in mappings.items():
        extra = sorted(set(df[col].dropna().unique()) - set(pairs) - {-1})
        if extra:
            found[col] = [int(x) for x in extra]
    return found


def undecided_unknown_codes(df: pd.DataFrame, guide: pd.DataFrame) -> list:
    """Unknown-like codes present in the data with no decision yet."""
    found = []
    rows = guide[guide["label"].astype(str).str.contains(UNKNOWN_WORDS, case=False)]
    for field, code in zip(rows["field"], rows["code"]):
        if pd.isna(code) or int(code) == -1 or field not in df.columns:
            continue
        decided = EXTRA_MISSING_CODES.get(field, []) + KEPT_ON_PURPOSE.get(field, [])
        n = int((df[field] == int(code)).sum())
        if n and int(code) not in decided:
            found.append((field, int(code), n))
    return found


def replace_fake_nulls(df: pd.DataFrame):
    """Returns (new_df, report). The report feeds docs/cleaning_log.md."""
    out, report = df.copy(), []
    for col in df.columns:
        if col in ID_COLUMNS:
            continue
        numeric = pd.api.types.is_numeric_dtype(df[col])
        minus1 = df[col] == (-1 if numeric else "-1")
        extra_codes = EXTRA_MISSING_CODES.get(col, [])
        extra = df[col].isin(extra_codes) if extra_codes else pd.Series(False, index=df.index)
        mask = minus1 | extra
        if mask.any():
            out[col] = df[col].mask(mask, np.nan)
            if numeric:
                out[col] = out[col].astype("Int64")  # whole numbers that can hold NaN
        report.append({"column": col, "minus1": int(minus1.sum()),
                       "extra_codes": ", ".join(map(str, extra_codes)),
                       "extra": int(extra.sum()), "changed": int(mask.sum()),
                       "pct": round(mask.mean() * 100, 2)})
    report = pd.DataFrame(report)
    return out, report[report["changed"] > 0].reset_index(drop=True)


def add_labels(df: pd.DataFrame, mappings: dict) -> pd.DataFrame:
    """Add <column>_label next to each coded column. Missing code -> missing label."""
    pieces = []
    for col in df.columns:
        pieces.append(df[col])
        if col in mappings:
            pieces.append(df[col].map(mappings[col], na_action="ignore")
                          .astype("string").rename(f"{col}_label"))
    return pd.concat(pieces, axis=1)


def unlabelled_codes(df: pd.DataFrame, mappings: dict) -> dict:
    gaps = {}
    for col in mappings:
        gap = df.loc[df[col].notna() & df[f"{col}_label"].isna(), col]
        if len(gap):
            gaps[col] = {int(k): int(v) for k, v in gap.value_counts().items()}
    return gaps


def check_key(df: pd.DataFrame) -> None:
    if df[KEY].isna().any().any():
        raise ValueError(f"{KEY} contains nulls")
    if df.duplicated(KEY).any():
        raise ValueError(f"{KEY} is not unique")


def clean_vehicles(df: pd.DataFrame, guide: pd.DataFrame) -> pd.DataFrame:
    """Raw vehicles table -> cleaned table with labels. No rows are added or dropped."""
    mappings = code_labels(guide)
    if bad := codes_not_in_guide(df, mappings):
        raise ValueError(f"codes missing from the guide: {bad}")
    if todo := undecided_unknown_codes(df, guide):
        raise ValueError(f"unknown-like codes without a decision: {todo}")
    if df.duplicated().any():
        raise ValueError("exact duplicate rows found: agree a rule and log it")
    check_key(df)
    clean, _ = replace_fake_nulls(df)
    clean = add_labels(clean, mappings)
    if gaps := unlabelled_codes(clean, mappings):
        raise ValueError(f"codes without a label: {gaps}")
    assert len(clean) == len(df)
    return clean


def save_and_verify(df: pd.DataFrame, path=OUT_FILE) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)
    back = pd.read_parquet(path)
    pd.testing.assert_frame_equal(back, df, check_dtype=False)
    changed = [c for c in df.columns if str(back[c].dtype) != str(df[c].dtype)]
    if changed:
        raise ValueError(f"dtypes changed after reload: {changed}")


def main() -> None:
    raw = load_raw()
    clean = clean_vehicles(raw, load_guide())
    save_and_verify(clean)
    print(replace_fake_nulls(raw)[1].to_string(index=False))
    print(f"\nrows: {len(raw)} -> {len(clean)}")
    print(f"saved {OUT_FILE}  shape={clean.shape}")


if __name__ == "__main__":
    main()
