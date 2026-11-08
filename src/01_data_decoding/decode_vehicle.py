# %% [markdown]
# # Jana Mahmoud
# Merging "dft-road-casualty-statistics-vehicle-2025" with Guide table lables.

# %%
from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / 'data' / 'raw'
PROCESSED_DIR = PROJECT_ROOT / 'data' / 'processed'
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

VEHICLE_FILE = RAW_DIR / 'dft-road-casualty-statistics-vehicle-2025.csv'
GUIDE_FILE = RAW_DIR / 'dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025.xlsx'
PROCESSED_FILE = PROCESSED_DIR / 'vehicle_processed.csv'

vehicle_url = 'https://raw.githubusercontent.com/3mortal-dev/Accident-severity-prediction-dataset/main/dft-road-casualty-statistics-vehicle-2025.csv'
guide_url = 'https://raw.githubusercontent.com/3mortal-dev/Accident-severity-prediction-dataset/main/dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025.xlsx'

for destination, source_url in ((VEHICLE_FILE, vehicle_url), (GUIDE_FILE, guide_url)):
    if not destination.exists():
        print(f'Downloading {destination.name}...')
        urlretrieve(source_url, destination)
    else:
        print(f'Using cached raw file: {destination}')

# Load raw tables from disk, downloading them only when absent.
df = pd.read_csv(VEHICLE_FILE, dtype=str, keep_default_na=False)
gdf = pd.read_excel(GUIDE_FILE, dtype=str, keep_default_na=False)

# Standardize column names
df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('-', '_')
gdf.columns = gdf.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('-', '_')


# %%
def add_label_columns(df, gdf, table_name):

    table_guide = gdf[gdf['table'] == table_name]

    for field in table_guide['field_name'].unique():

        if field not in df.columns:
            continue

        guide = table_guide[
            table_guide['field_name'] == field
        ].copy()

        # Remove empty mappings
        guide = guide.dropna(subset=['code/format', 'label'])

        if guide.empty:
            continue

        # Build mapping dictionary
        mapping = dict(zip(
            guide['code/format'].astype('string').str.strip().str.replace(r'\.0$', '', regex=True),
            guide['label']
        ))

        # Normalize codes before mapping so integer and text representations match.
        keys = df[field].astype('string').str.strip().str.replace(r'\.0$', '', regex=True)
        df[f'{field}_label'] = keys.map(mapping)

    return df

df = add_label_columns(df, gdf, 'vehicle')
# df => is the main data set.
# gdf => is the guide data set.
# 'vehicle' is the table name.

df.to_csv(PROCESSED_FILE, index=False)
print(f'Processed table saved to: {PROCESSED_FILE}')

# %%
