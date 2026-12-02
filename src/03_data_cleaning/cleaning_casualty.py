# Standardizing Casualty table

# %%
# %run ../../src/01_data_decoding/decode_casualty.py

from pathlib import Path
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_FILE = PROJECT_ROOT / 'data' / 'processed' / 'casualty_processed.csv'
PROCESSED_FILE_OUTPUT = PROJECT_ROOT / 'data' / 'processed' / 'casualty_cleaned.parquet'
GUID_File = PROJECT_ROOT / 'data' / 'raw' / 'dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025.xlsx'

df = pd.read_csv(PROCESSED_FILE, index_col=0)
gdf = pd.read_excel(GUID_File, index_col=0)

# Sammary
### Abdelrahman Elmarsafawy
# - columns 'casualty_imd_decile', 'sex_of_casualty', 'age_of_casualty', 'age_band_of_casualty', 'pedestrian_location', 
# 'pedestrian_road_maintenance_worker', 'casualty_distance_banding'.
# -----------
### Abdelrahman
# - Columns 'enhanced_casualty_severity', 'car_passenger', 'bus_or_coach_passenger', 'casualty_type'.

# Abdelrahman Elmarsafawy
df['casualty_imd_decile'] = df['casualty_imd_decile'].replace({-1: np.nan})
df['sex_of_casualty'] = df['sex_of_casualty'].replace({-1: np.nan})
df['sex_of_casualty'] = df['sex_of_casualty'].replace({9: np.nan})
df['age_band_of_casualty'] = df['age_band_of_casualty'].replace({-1: np.nan})
df['age_of_casualty'] = df['age_of_casualty'].replace({-1: np.nan})
df['pedestrian_road_maintenance_worker'] = df['pedestrian_road_maintenance_worker'].replace({-1: np.nan})
df['pedestrian_road_maintenance_worker'] = df['pedestrian_road_maintenance_worker'].replace({2: np.nan})
df['pedestrian_location'] = df['pedestrian_location'].replace({-1: np.nan})
df['pedestrian_location'] = df['pedestrian_location'].replace({10: np.nan})
df['casualty_distance_banding'] = df['casualty_distance_banding'].replace({-1: np.nan})

# Abdelrhman7807
df['enhanced_casualty_severity'] = df['enhanced_casualty_severity'].replace({-1: np.nan})
df['car_passenger'] = df['car_passenger'].replace({-1: np.nan})
df['car_passenger'] = df['car_passenger'].replace({9: np.nan})
df['bus_or_coach_passenger'] = df['bus_or_coach_passenger'].replace({-1: np.nan})
df['bus_or_coach_passenger'] = df['bus_or_coach_passenger'].replace({9: np.nan})
df['casualty_type'] = df['casualty_type'].replace({-1: np.nan})
df['casualty_type'] = df['casualty_type'].replace({99: np.nan})

# from pandas.io.parquet import to_parquet
df.to_parquet(PROCESSED_FILE_OUTPUT, index=False)
print(f'Processed table saved to: {PROCESSED_FILE_OUTPUT}')