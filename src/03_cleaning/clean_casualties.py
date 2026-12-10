# Clean the casualties table (2025)

# %%
# %run ../../src/01_decoding/decode_casualties.py

from importlib.resources import path
from pathlib import Path
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_FILE = PROJECT_ROOT / 'data' / 'raw' / 'casualties_raw_2025.csv'
OUT_FILE = PROJECT_ROOT / 'data' / 'processed' / 'casualties_clean.parquet'
GUIDE_FILE = PROJECT_ROOT / 'data' / 'raw' / 'code_guide_2025.xlsx'

df = pd.read_csv(RAW_FILE)
gdf = pd.read_excel(GUIDE_FILE, index_col=0)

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
df['lsoa_of_casualty'] = df['lsoa_of_casualty'].replace({"-1": np.nan})


# Abdelrhman7807
df['enhanced_casualty_severity'] = df['enhanced_casualty_severity'].replace({-1: np.nan})
df['car_passenger'] = df['car_passenger'].replace({-1: np.nan})
df['car_passenger'] = df['car_passenger'].replace({9: np.nan})
df['bus_or_coach_passenger'] = df['bus_or_coach_passenger'].replace({-1: np.nan})
df['bus_or_coach_passenger'] = df['bus_or_coach_passenger'].replace({9: np.nan})
df['casualty_type'] = df['casualty_type'].replace({-1: np.nan})
df['casualty_type'] = df['casualty_type'].replace({99: np.nan})
df['pedestrian_movement'] = df['pedestrian_movement'].replace({9: np.nan, -1: np.nan})

# from pandas.io.parquet import to_parquet
OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
df.to_parquet(OUT_FILE, index=False)
print(f'Clean table saved to: {OUT_FILE}')
