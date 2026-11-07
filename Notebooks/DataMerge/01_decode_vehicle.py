"""Create a "decoded" copy of a DfT road-safety table.

For every column that has a code list in the data guide, the decoded table keeps
the original column untouched and adds a `<column>_label` column right after it
holding the human-readable label. Columns without a code list (ids, ages, ...)
are left as-is. Missing values are NOT dropped or imputed: codes such as -1 are
kept as-is and simply get their label ("Data missing or out of range").

Usage:
    python decode_table.py                       # vehicle table, default paths
    python decode_table.py --table vehicle \
        --data data/dft-road-casualty-statistics-vehicle-2025.csv \
        --guide data/dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025.xlsx \
        --out data/decoded/vehicle_decoded.csv
"""
import argparse
from pathlib import Path

import pandas as pd

DEFAULT_TABLE = "vehicle"
DEFAULT_DATA = "data/dft-road-casualty-statistics-vehicle-2025.csv"
DEFAULT_GUIDE = "data/dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025.xlsx"
DEFAULT_OUT = "data/decoded/vehicle_decoded.csv"
GUIDE_SHEET = 0  # first sheet = current code list


def load_lookups(guide_path, table, sheet=GUIDE_SHEET):
    """Return {column: {code(str): label}} for one table from the guide."""
    # keep_default_na=False: otherwise pandas turns the label "None" into NaN
    guide = pd.read_excel(guide_path, sheet_name=sheet, dtype=str, keep_default_na=False)
    guide = guide[guide["table"] == table]
    # keep rows that have a code; a few codes have a blank label in the guide itself
    guide = guide[guide["code/format"].str.strip() != ""]
    lookups = {}
    for field, rows in guide.groupby("field name"):
        lookups[field] = {
            code.strip(): (label if label.strip() != "" else None)
            for code, label in zip(rows["code/format"], rows["label"])
        }
    return lookups


def decode_table(df, lookups, suffix="_label"):
    """Add `<col>_label` after each column that has a lookup. Originals untouched."""
    out = pd.DataFrame(index=df.index)
    for col in df.columns:
        out[col] = df[col]
        if col in lookups:
            # compare as stripped strings so 1 / "1" / 1.0 style differences don't matter
            keys = df[col].astype("string").str.strip()
            keys = keys.str.replace(r"\.0$", "", regex=True)
            out[col + suffix] = keys.map(lookups[col])
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--table", default=DEFAULT_TABLE)
    p.add_argument("--data", default=DEFAULT_DATA)
    p.add_argument("--guide", default=DEFAULT_GUIDE)
    p.add_argument("--out", default=DEFAULT_OUT)
    a = p.parse_args()

    # read everything as text so nothing is altered (no NaN conversion, no int->float)
    df = pd.read_csv(a.data, dtype=str, keep_default_na=False)
    lookups = load_lookups(a.guide, a.table)
    decoded = decode_table(df, lookups)

    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    decoded.to_csv(a.out, index=False)
    n_new = decoded.shape[1] - df.shape[1]
    print(f"Decoded {a.table}: {df.shape[0]:,} rows, {df.shape[1]} -> {decoded.shape[1]} cols (+{n_new} label cols)")
    print(f"Saved to {a.out}")


if __name__ == "__main__":
    main()
