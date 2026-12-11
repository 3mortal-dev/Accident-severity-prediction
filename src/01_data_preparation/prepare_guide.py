from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / 'data' / 'raw'
RAW_DIR.mkdir(parents=True, exist_ok=True)

GUIDE_FILE = RAW_DIR / 'code_guide_2025.xlsx'

guide_url = 'https://raw.githubusercontent.com/3mortal-dev/Accident-severity-prediction-dataset/main/dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025.xlsx'

for destination, source_url in [(GUIDE_FILE, guide_url)]:
    if not destination.exists():
        print(f'Downloading {destination.name}...')
        urlretrieve(source_url, destination)
    else:
        print(f'Using cached raw file: {destination}')

# Load raw tables from disk, downloading them only when absent.
gdf = pd.read_excel(GUIDE_FILE, dtype=str, keep_default_na=False)

# Standardize column names
gdf.columns = gdf.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('-', '_')

gdf.loc[
    (gdf['field_name'] == "casualty_type") &
    (gdf['code/format'] == "23") &
    (gdf['note'] == "introduced in 2024 specification"),
    'code/format'
] = "33"

gdf.to_excel(GUIDE_FILE, index=False)
