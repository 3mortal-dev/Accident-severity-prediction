"""Clean the STATS19 collisions table (2025).

Steps (policy: docs/cleaning_policy.md):
  1. drop exact duplicate rows
  2. replace fake nulls (MISSING_CODES) with np.nan in the CODE columns
  3. rebuild the <column>_label columns from the data guide (so labels are NaN too)
  4. parse date + time into one datetime column
  5. create the `severe` target (1 = fatal or serious, 0 = slight)
  6. check collision_index (unique, no nulls) and the row counts
  7. save to parquet and reload to verify

Usage (from repo root):
    python src/03_cleaning/clean_collisions.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

KEY = "collision_index"
TABLE_NAME_IN_GUIDE = "collision"

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

RAW_FILE = RAW_DIR / "collisions_raw_2025.csv"
GUIDE_FILE = RAW_DIR / "code_guide_2025.xlsx"
OUT_FILE = PROCESSED_DIR / "collisions_clean.parquet"

# column -> codes that mean "we don't know the value" (decided per column from the 2025 guide).
# Taken from notebooks/03_cleaning/clean_collisions.ipynb. Add a column here, not a new cell.
MISSING_CODES = {
    "collision_severity": [-1],
    "enhanced_severity_collision": [-1],
    "local_authority_district": [-1],
    "first_road_class": [-1],
    "second_road_class": [-1, 9],
    "junction_detail_historic": [-1],
    "junction_detail": [-1, 99],
    "junction_control": [-1, 9],
    "pedestrian_crossing_physical_facilities_historic": [-1, 9],
    "pedestrian_crossing": [-1, 99],
    "light_conditions": [-1],
    "road_surface_conditions": [-1, 9],
    "special_conditions_at_site": [-1, 9],
    "carriageway_hazards_historic": [-1, 9],
    "carriageway_hazards": [-1, 99],
    "urban_or_rural_area": [-1, 3],  # 3 = unallocated.
    "trunk_road_flag": [-1],
    "second_road_number": [-1],
    "pedestrian_crossing_human_control_historic": [-1, 9],
    "weather_conditions": [9],
    "road_type": [9],
    "lsoa_of_accident_location": ["-1"]
}


# --------------------------------------------------------------------------- guide / labels
def load_guide(path) -> pd.DataFrame:
    gdf = pd.read_excel(path)
    gdf.columns = (gdf.columns.str.strip().str.lower()
                   .str.replace(" ", "_").str.replace("-", "_"))
    return gdf


def add_label_columns(df: pd.DataFrame, gdf: pd.DataFrame, table_name: str) -> pd.DataFrame:
    """Add <field>_label for every coded field found in the guide."""
    strip_quotes = r"^['\"]+|['\"]+$"
    guide = gdf[gdf["table"].astype("string").str.strip().eq(table_name)].copy()
    guide["field_name"] = guide["field_name"].astype("string").str.strip()
    guide["code/format"] = (guide["code/format"].astype("string").str.strip()
                            .str.replace(strip_quotes, "", regex=True))
    guide["label"] = (guide["label"].astype("string").str.strip()
                      .str.replace(strip_quotes, "", regex=True))
    guide = guide[guide["field_name"].ne("") & guide["code/format"].ne("") & guide["label"].ne("")]

    for field in guide["field_name"].dropna().unique():
        if field not in df.columns:
            continue
        g = guide[guide["field_name"] == field]
        mapping = dict(zip(
            g["code/format"].astype("string").str.strip().str.replace(r"\.0$", "", regex=True),
            g["label"].astype("string"),
        ))
        keys = df[field].astype("string").str.strip().str.replace(r"\.0$", "", regex=True)
        df[f"{field}_label"] = keys.map(mapping)  # NaN code -> NaN label
    return df


# --------------------------------------------------------------------------- cleaning steps
def replace_missing_codes(df: pd.DataFrame, missing_codes: dict = MISSING_CODES):
    """Set fake nulls to NaN. Returns (df, report) where report feeds docs/cleaning_log.md."""
    rows = []
    n = len(df)
    for col, codes in missing_codes.items():
        if col not in df.columns:
            rows.append({"column": col, "codes": codes, "values_changed": None,
                         "pct_of_rows": None, "note": "column not in table"})
            continue
        changed = int(df[col].isin(codes).sum())
        df[col] = df[col].replace(codes, np.nan)  # assign the result; never use inplace=True here
        rows.append({"column": col, "codes": codes, "values_changed": changed,
                     "pct_of_rows": round(changed / n * 100, 2), "note": ""})
    return df, pd.DataFrame(rows)


def leftover_minus_one(df: pd.DataFrame, handled=MISSING_CODES) -> pd.Series:
    """-1 still present in columns NOT in MISSING_CODES: investigate and add them."""
    num = df.select_dtypes("number")
    num = num[[c for c in num.columns if c not in handled and not c.endswith("_label")]]
    counts = (num == -1).sum()
    return counts[counts > 0]


def parse_datetime(df: pd.DataFrame) -> pd.DataFrame:
    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y", errors="coerce")
    df["datetime"] = df["date"] + pd.to_timedelta(df["time"] + ":00", errors="coerce")
    return df


def add_severe(df: pd.DataFrame) -> pd.DataFrame:
    """1 = fatal or serious, 0 = slight, NaN if severity is missing."""
    sev = df["collision_severity"]
    df["severe"] = sev.isin([1, 2]).astype("Int64").where(sev.notna())
    return df


def check_key(df: pd.DataFrame, key: str = KEY) -> None:
    if df[key].isna().any():
        raise ValueError(f"{key} has {int(df[key].isna().sum())} null values")
    if not df[key].is_unique:
        raise ValueError(f"{key} has {int(df[key].duplicated().sum())} duplicated values")


# --------------------------------------------------------------------------- main function
def clean_collisions(df: pd.DataFrame, guide: pd.DataFrame = None):
    """Clean a raw collisions DataFrame (collision_index as a normal column).

    Returns (clean_df, report, stats). Pass the data guide to rebuild the label columns.
    """
    df = df.copy()
    stats = {"raw_rows": len(df)}

    stats["exact_duplicates_dropped"] = int(df.duplicated().sum())
    df = df.drop_duplicates()

    df, report = replace_missing_codes(df)
    stats["leftover_minus_one_columns"] = leftover_minus_one(df).to_dict()

    if guide is not None:
        df = add_label_columns(df, guide, TABLE_NAME_IN_GUIDE)
        # The guide leaves code 0 blank for these fields; 0 means "none".
        # Avoid "None": pandas reads it back from CSV as NaN.
        none_labels = {
            "carriageway_hazards": "No hazard",
            "special_conditions_at_site": "No special condition",
        }
        for col, label in none_labels.items():
            df.loc[df[col].eq(0) & df[f"{col}_label"].isna(), f"{col}_label"] = label

    df = parse_datetime(df)
    stats["date_failures"] = int(df["date"].isna().sum())
    stats["datetime_failures"] = int(df["datetime"].isna().sum())
    stats["dates_outside_2025"] = int((df["date"].dt.year != 2025).sum())

    df = add_severe(df)
    stats["severe_share"] = round(float(df["severe"].mean()), 4)
    stats["severe_missing"] = int(df["severe"].isna().sum())

    check_key(df)
    df = df.reset_index(drop=True)
    stats["final_rows"] = len(df)
    return df, report, stats


def save_and_verify(df: pd.DataFrame, path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)
    back = pd.read_parquet(path)
    if back.shape != df.shape:
        raise ValueError(f"reload shape {back.shape} != saved shape {df.shape}")
    if str(back["datetime"].dtype) != str(df["datetime"].dtype):
        raise ValueError("datetime dtype changed after reload")


def main(raw=RAW_FILE, guide_path=GUIDE_FILE, out=OUT_FILE):
    df = pd.read_csv(raw, low_memory=False)  # collision_index stays a normal column
    guide = load_guide(guide_path) if Path(guide_path).exists() else None
    if guide is None:
        print(f"WARNING: guide not found at {guide_path}: label columns not rebuilt")

    clean, report, stats = clean_collisions(df, guide)
    save_and_verify(clean, out)

    print(report.to_string(index=False))
    print()
    for k, v in stats.items():
        print(f"{k}: {v}")
    print(f"\nsaved {out}  shape={clean.shape}")


if __name__ == "__main__":
    main()
