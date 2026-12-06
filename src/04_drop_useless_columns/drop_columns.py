import os, shutil
import pandas as pd

from pathlib import Path
import os
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DECODED_CASUALTIES_FILE = PROJECT_ROOT / 'data' / 'decoded' / 'casualties_decoded.csv'
DECODED_COLLISIONS_FILE = PROJECT_ROOT / 'data' / 'decoded' / 'collisions_decoded.csv'
DECODED_VEHICLES_FILE = PROJECT_ROOT / 'data' / 'decoded' / 'vehicles_decoded.csv'
GUIDE_FILE = PROJECT_ROOT / 'data' / 'raw' / 'code_guide_2025.xlsx'

cadf = pd.read_csv(DECODED_CASUALTIES_FILE, index_col=0)
codf = pd.read_csv(DECODED_COLLISIONS_FILE, index_col=0)
vedf = pd.read_csv(DECODED_VEHICLES_FILE, index_col=0)
gdf = pd.read_excel(GUIDE_FILE, index_col=0)

# 1) Columns marked "Drop" in the EDA log, per table
DROP = {
    'casualty': [
        'age_of_casualty_label',
    ],
    'collisions': [
        'speed_limit_label',
        'local_authority_district_label', 'local_authority_district',
        'local_authority_highway_current_label',
        'carriageway_hazards_historic_label', 'carriageway_hazards_historic',
        'special_conditions_at_site_label', 'special_conditions_at_site',
        'carriageway_hazards_label', 'carriageway_hazards',
        'pedestrian_crossing_physical_facilities_historic_label',
        'pedestrian_crossing_physical_facilities_historic',
        'junction_detail_historic_label', 'junction_detail_historic',
    ],
    'vehicles': [
        'age_of_driver_label', 'age_of_vehicle',
        'engine_capacity_cc_label', 'generic_make_model_label',
        'hit_object_in_carriageway_label',
        'hit_object_off_carriageway_label',
        'skidding_and_overturning_label',
        'hit_object_in_carriageway'
    ],
}

# 2) Your DataFrames and the files they are saved to (edit names and paths)
FRAMES = {'casualty': cadf, 'collisions': codf, 'vehicles': vedf}
PATHS = {
    'casualty':   'casualty.csv',
    'collisions': 'collisions.csv',
    'vehicles':   'vehicles.csv',
}

# 3) Drop, save in place (with a backup of the old file), and print a summary
os.makedirs('backup', exist_ok=True)

for table, cols in DROP.items():
    df = FRAMES[table]
    missing = [c for c in cols if c not in df.columns]
    to_drop = [c for c in cols if c in df.columns]

    before = df.shape[1]
    df = df.drop(columns=to_drop)
    FRAMES[table] = df

    path = PATHS[table]
    if os.path.exists(path):
        shutil.copy(path, os.path.join('backup', os.path.basename(path)))
    df.to_csv(path, index=False)          # use df.to_parquet(path) for parquet files

    print(f"{table}: dropped {len(to_drop)} columns ({before} -> {df.shape[1]}), saved to {path}")
    if missing:
        print(f"  ⚠ not found (already dropped or misspelled): {missing}")

# Keep the original variable names pointing to the cleaned tables
cadf, codf, vedf = FRAMES['casualty'], FRAMES['collisions'], FRAMES['vehicles']

cadf.to_csv(DECODED_CASUALTIES_FILE, index=False)
print(f'VEHICLES table saved to: {DECODED_CASUALTIES_FILE}')

codf.to_csv(DECODED_COLLISIONS_FILE, index=False)
print(f'VEHICLES table saved to: {DECODED_COLLISIONS_FILE}')

vedf.to_csv(DECODED_VEHICLES_FILE, index=False)
print(f'VEHICLES table saved to: {DECODED_VEHICLES_FILE}')