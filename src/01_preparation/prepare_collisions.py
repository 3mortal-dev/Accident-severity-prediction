# -*- coding: utf-8 -*-
"""Decode the collisions table (2025).

Adds <column>_label columns from the code guide.
"""

from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / 'data' / 'raw'
RAW_DIR.mkdir(parents=True, exist_ok=True)

COLLISIONS_FILE = RAW_DIR / 'collisions_raw_2025.csv'

collision_url = 'https://raw.githubusercontent.com/3mortal-dev/Accident-severity-prediction-dataset/main/dft-road-casualty-statistics-collision-2025.csv'

for destination, source_url in [(COLLISIONS_FILE, collision_url)]:
    if not destination.exists():
        print(f'Downloading {destination.name}...')
        urlretrieve(source_url, destination)
    else:
        print(f'Using cached raw file: {destination}')

# Load raw tables from disk, downloading them only when absent.
df = pd.read_csv(COLLISIONS_FILE)

# Standardize column names
df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('-', '_')

df.to_csv(COLLISIONS_FILE, index=False)