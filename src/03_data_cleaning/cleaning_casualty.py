# Standardizing Casualty table

# %%
# %run ../../src/01_data_decoding/decode_casualty.py

from pathlib import Path
import os
import pandas as pd
import numpy as np
from pandas.io.parquet import to_parquet
import pyarrow

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_FILE = PROJECT_ROOT / 'data' / 'processed' / 'casualty_processed.csv'
PROCESSED_FILE_OUTPUT = PROJECT_ROOT / 'data' / 'processed' / 'casualty_cleaned.parquet'
GUID_File = PROJECT_ROOT / 'data' / 'raw' / 'dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025.xlsx'

df = pd.read_csv(PROCESSED_FILE, index_col=0)
gdf = pd.read_excel(GUID_File, index_col=0)

# # Sammary
# ### Abdelrahman Elmarsafawy
# - column 'casualty_imd_decile_label' replaced all 'Data missing or out of range' to nan.
# - column 'sex_of_casualty_label' replaced all 'Data missing or out of range' and 'unknown (self reported)' to nan.
# - column 'age_band_of_casualty_label' replaced all 'Data missing or out of range' to nan.
# - column 'pedestrian_location_label' replaced all 'Data missing or out of range' and 'Unknown or other' to nan.
# - column 'pedestrian_road_maintenance_worker_label' replaced all 'Data missing or out of range' and 'Not Known' to nan.
# - column 'casualty_distance_banding_label' replaced all 'Data missing or out of range' to nan.
# -----------
# ### Abdelrahman
# - Column 'age_of_casualty_label' replaced all 'Data missing or out of range' to nan.
# - column 'enhanced_casualty_severity_label' replaced all 'Data missing or out of range' to nan.
# - column 'car_passenger_label' replaced all 'Data missing or out of range' and 'unknown (self reported)' to nan.
# - column 'bus_or_coach_passenger_label' replaced all 'Data missing or out of range' and 'unknown (self reported)' to nan.
# - column 'casualty_type_label' replaced all 'Data missing or out of range' and 'Unknown vehicle type (self rep only)' to nan.


df['casualty_imd_decile'] = df['casualty_imd_decile'].replace({-1: np.nan})
df['sex_of_casualty'] = df['sex_of_casualty'].replace({-1: np.nan})
# df['sex_of_casualty'] = df['sex_of_casualty'].replace({9: np.nan})
df['age_band_of_casualty'] = df['age_band_of_casualty'].replace({-1: np.nan})
df['age_of_casualty'] = df['age_of_casualty'].replace({-1: np.nan})
df['pedestrian_road_maintenance_worker'] = df['pedestrian_road_maintenance_worker'].replace({-1: np.nan})
df['pedestrian_road_maintenance_worker'] = df['pedestrian_road_maintenance_worker'].replace({2: np.nan})
df['pedestrian_location'] = df['pedestrian_location'].replace({-1: np.nan})
df['pedestrian_location'] = df['pedestrian_location'].replace({10: np.nan})
df['casualty_distance_banding'] = df['casualty_distance_banding'].replace({-1: np.nan})


# from pandas.io.parquet import to_parquet
df.to_parquet(PROCESSED_FILE_OUTPUT, index=False)
print(f'Processed table saved to: {PROCESSED_FILE_OUTPUT}')