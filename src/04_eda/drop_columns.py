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

cadf = pd.read_csv(DECODED_CASUALTIES_FILE)
codf = pd.read_csv(DECODED_COLLISIONS_FILE)
vedf = pd.read_csv(DECODED_VEHICLES_FILE)
gdf = pd.read_excel(GUIDE_FILE)

# 1) Columns marked "Drop" in the EDA log, per table
DROP = {
    'casualty': [
        'age_of_casualty_label',
    ],
    'collisions': [
        'speed_limit_label',
        'local_authority_district_label', 
        'local_authority_district',
        'local_authority_highway_current_label',
        'carriageway_hazards_historic_label',
        'carriageway_hazards_historic',
        'special_conditions_at_site_label', 
        'special_conditions_at_site',
        'carriageway_hazards_label', 'carriageway_hazards',
        'pedestrian_crossing_physical_facilities_historic_label',
        'pedestrian_crossing_physical_facilities_historic',
        'first_road_number_label',
        'junction_detail_historic_label', 'junction_detail_historic',
        'junction_control_label',
        'junction_control',
        'second_road_number_label',
        'pedestrian_crossing_human_control_historic',
        'pedestrian_crossing_human_control_historic_label'
    ],
    'vehicles': [
        'age_of_driver_label', 
        'age_of_vehicle',
        'engine_capacity_cc_label', 
        'generic_make_model_label',
        'hit_object_in_carriageway_label',
        'hit_object_in_carriageway',
        'hit_object_off_carriageway_label',
        'hit_object_off_carriageway',
        'journey_purpose_of_driver_historic_label',
        'journey_purpose_of_driver_historic',
        'skidding_and_overturning_label',
        'skidding_and_overturning',
        'vehicle_manoeuvre_historic_label',
        'vehicle_manoeuvre_historic',
        'vehicle_location_restricted_lane_historic_label',
        'vehicle_location_restricted_lane_historic',
        'journey_purpose_of_driver_label',
        'journey_purpose_of_driver',
        'collision_year',
    ],
}

# 2) Your DataFrames and the files they are saved to (edit names and paths)
FRAMES = {'casualty': cadf, 'collisions': codf, 'vehicles': vedf}
PATHS = {
    'casualty':   DECODED_CASUALTIES_FILE,
    'collisions': DECODED_COLLISIONS_FILE,
    'vehicles':   DECODED_VEHICLES_FILE,
}

# 3) Drop, save in place (with a backup of the old file), and print a summary
# os.makedirs(PROJECT_ROOT / 'data' / 'decoded' / 'backup' , exist_ok=True)

print("\nVEHICLES COLUMNS:")
print(vedf.columns.tolist())
print("count", len(vedf.columns.tolist()))

print("\nREQUESTED DROP COLUMNS:")
print(DROP['vehicles'])

print("\nMATCHING COLUMNS:")
print(set(DROP['vehicles']) & set(vedf.columns))

for table, cols in DROP.items():
    df = FRAMES[table]
    missing = [c for c in cols if c not in df.columns]
    to_drop = [c for c in cols if c in df.columns]

    before = df.shape[1]
    df = df.drop(columns=to_drop)
    FRAMES[table] = df

    path = PATHS[table]
    # if os.path.exists(path):
    #     shutil.copy(path, os.path.join('backup', os.path.basename(path)))
    df.to_csv(path, index=False)          # use df.to_parquet(path) for parquet files
    print(f'table columns: {len(df.columns)} saved to: {path}')

    print(f"{table}: dropped {len(to_drop)} columns ({before} -> {df.shape[1]}), saved to {path}")
    if missing:
        print(f"  ⚠ not found (already dropped or misspelled): {missing}")

# Keep the original variable names pointing to the cleaned tables
cadf, codf, vedf = FRAMES['casualty'], FRAMES['collisions'], FRAMES['vehicles']

# cadf.to_csv(DECODED_CASUALTIES_FILE, index=False)
# print(f'VEHICLES table saved to: {DECODED_CASUALTIES_FILE}')

# codf.to_csv(DECODED_COLLISIONS_FILE, index=False)
# print(f'VEHICLES table saved to: {DECODED_COLLISIONS_FILE}')

# vedf.to_csv(DECODED_VEHICLES_FILE, index=False)
# print(f'VEHICLES table saved to: {DECODED_VEHICLES_FILE}')