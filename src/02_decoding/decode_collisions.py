from pathlib import Path
import pandas as pd
import runpy

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DIR = PROJECT_ROOT / 'data' / 'processed'
RAW_DIR = PROJECT_ROOT / 'data' / 'raw'
DECODED_DIR = PROJECT_ROOT / 'data' / 'decoded'
DECODED_DIR.mkdir(parents=True, exist_ok=True)

COLLISIONS_CLEANED_FILE = PROCESSED_DIR / 'collisions_clean.parquet'

if not COLLISIONS_CLEANED_FILE.exists():
    print("Cleaned casualties file not found. Running cleaning script...")
    runpy.run_path(
        str(PROJECT_ROOT / "src" / "03_cleaning" / "clean_collisions.py"),
        run_name="__main__"
    )
else:
    print("Cleaned casualties file already exists. Skipping cleaning.")

GUIDE_FILE = RAW_DIR / 'code_guide_2025.xlsx'
DECODED_FILE = DECODED_DIR / 'collisions_decoded.csv'

# Load raw tables from disk, downloading them only when absent.
df = pd.read_parquet(COLLISIONS_CLEANED_FILE)
gdf = pd.read_excel(GUIDE_FILE)

def add_label_columns(df, gdf, table_name):

    table_guide = gdf[
        gdf['table'].astype('string').str.strip().eq(table_name)
    ].copy()

    table_guide['field_name'] = table_guide['field_name'].astype('string').str.strip()
    table_guide['code/format'] = (
        table_guide['code/format']
        .astype('string')
        .str.strip()
        .str.replace(r"^['\"]+|['\"]+$", '', regex=True)
    )
    table_guide['label'] = (
        table_guide['label']
        .astype('string')
        .str.strip()
        .str.replace(r"^['\"]+|['\"]+$", '', regex=True)
    )

    table_guide = table_guide[
        table_guide['field_name'].ne('')
        & table_guide['code/format'].ne('')
        & table_guide['label'].ne('')
    ].copy()

    for field in table_guide['field_name'].dropna().unique():

        if field not in df.columns:
            continue

        guide = table_guide[
            table_guide['field_name'] == field
        ].copy()

        if guide.empty:
            continue

        mapping = dict(zip(
            guide['code/format'].astype('string').str.strip().str.replace(r'\.0$', '', regex=True),
            guide['label'].astype('string')
        ))

        if not mapping:
            continue

        keys = df[field].astype('string').str.strip().str.replace(r'\.0$', '', regex=True)
        df[f'{field}_label'] = keys.map(mapping)

    return df

df = add_label_columns(df, gdf, 'collision')

# The guide leaves code 0 blank for these two fields; 0 means "none", not missing.
# Avoid the label "None": pandas reads it back from CSV as NaN by default.
NONE_LABELS = {
    "carriageway_hazards": "No hazard",
    "special_conditions_at_site": "No special condition",
}
for col, label in NONE_LABELS.items():
    df.loc[df[col].eq(0) & df[f"{col}_label"].isna(), f"{col}_label"] = label

# df => is the main data set.
# gdf => is the guide data set.
# 'collision' is the table name.

df.to_csv(DECODED_FILE, index=False)
print(f'Number of new columns added: {len(df.columns) - len(pd.read_parquet(COLLISIONS_CLEANED_FILE).columns)}')
print(f'Original number of columns: {len(pd.read_parquet(COLLISIONS_CLEANED_FILE).columns)}')
print(f'Decoded table saved to: {DECODED_FILE}')
