# %% [markdown]
# # Jana Mahmoud
# Merging "vehicles_raw_2025.csv" with the code guide labels.

# %%
from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / 'data' / 'raw'
RAW_DIR.mkdir(parents=True, exist_ok=True)

VEHICLES_FILE = RAW_DIR / 'vehicles_raw_2025.csv'

vehicle_url = 'https://raw.githubusercontent.com/3mortal-dev/Accident-severity-prediction-dataset/main/dft-road-casualty-statistics-vehicle-2025.csv'

for destination, source_url in [(VEHICLES_FILE, vehicle_url)]:
    if not destination.exists():
        print(f'Downloading {destination.name}...')
        urlretrieve(source_url, destination)
    else:
        print(f'Using cached raw file: {destination}')

# Load raw tables from disk, downloading them only when absent.
df = pd.read_csv(VEHICLES_FILE, dtype=str, keep_default_na=False)

# Standardize column names
df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('-', '_')

df.to_csv(VEHICLES_FILE, index=False)