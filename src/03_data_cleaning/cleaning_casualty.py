# %% [markdown]
# Standardizing Casualty table

# %%
from pathlib import Path
import os
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(os.path.abspath('')).resolve().parents[1]
PROCESSED_FILE = PROJECT_ROOT / 'data' / 'processed' / 'casualty_processed.csv'

df = pd.read_csv(PROCESSED_FILE, index_col=0)

# %% [markdown]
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

# %%
df['age_of_casualty_label'].unique()

# %% [markdown]
# -----

# %%
df['casualty_imd_decile_label'].value_counts()

# %%
df['casualty_imd_decile_label'] = df['casualty_imd_decile_label'].replace({
    'Data missing or out of range': np.nan
})

# %%
df['casualty_imd_decile_label'].isna().sum()

# %% [markdown]
# --------

# %%
df['sex_of_casualty_label'].unique()

# %%
df['sex_of_casualty_label'] = df['sex_of_casualty_label'].replace({
    'Data missing or out of range': np.nan,
    'unknown (self reported)': np.nan
})

# %%
df['sex_of_casualty_label'].unique()

# %% [markdown]
# --------

# %%
df['age_band_of_casualty_label'].unique()

# %%
df['age_band_of_casualty_label'] = df['age_band_of_casualty_label'].replace({
    'Data missing or out of range': np.nan
})

# %%
df['age_band_of_casualty_label'].unique()

# %% [markdown]
# --------

# %%
df['pedestrian_location_label'].unique()

# %%
df['pedestrian_location_label'] = df['pedestrian_location_label'].replace({
    'Data missing or out of range': np.nan,
    'Unknown or other': np.nan
})

# %%
df['pedestrian_location_label'].unique()

# %% [markdown]
# --------

# %%
df['pedestrian_road_maintenance_worker_label'].unique()

# %%
df['pedestrian_road_maintenance_worker_label'] = df['pedestrian_road_maintenance_worker_label'].replace({
    'Data missing or out of range': np.nan,
    'Not Known': np.nan
})

# %%
df['pedestrian_road_maintenance_worker_label'].unique()

# %% [markdown]
# -----------

# %%
df['casualty_distance_banding_label'].unique()

# %%
df['casualty_distance_banding_label'] = df['casualty_distance_banding_label'].replace({
    'Data missing or out of range': np.nan,
    'Not Known': np.nan
})

# %%
df['casualty_distance_banding_label'].unique()

# %% [markdown]
# -----------

# %%
# show original columns
df_original_columns = [col for col in df.columns if not col.endswith('_label')]
df_original_columns

# %%
# show only the columns ending with '_label' (decoded columns)
df_label_columns = [col for col in df.columns if col.endswith('_label')]
df_label_columns

print(len(df_label_columns))
for col in df_label_columns:
    print(df[col].describe())
    print(df[col].unique())
    print("-"*20)

# %%
df.to_csv(PROCESSED_FILE, index=False)


