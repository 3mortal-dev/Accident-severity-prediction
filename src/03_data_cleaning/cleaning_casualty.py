# Standardizing Casualty table

# %%
# %run ../../src/01_data_decoding/decode_casualty.py

# %%
from pathlib import Path
import os
import pandas as pd
import numpy as np
from pandas.io.parquet import to_parquet

PROJECT_ROOT = Path(os.path.abspath('')).resolve().parents[1]
PROCESSED_FILE = PROJECT_ROOT / 'data' / 'processed' / 'casualty_processed.csv'
PROCESSED_FILE_OUTPUT = PROJECT_ROOT / 'data' / 'processed' / 'casualty_cleaned.parquet '
GUID_File = PROJECT_ROOT / 'data' / 'raw' / 'dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025.xlsx'

df = pd.read_csv(PROCESSED_FILE, index_col=0)
gdf = pd.read_excel(GUID_File, index_col=0)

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

# %% [markdown]
# ---------------
# ### casualty_imd_decile
# 

# %%
# print(df['casualty_imd_decile'].unique())

print(gdf[gdf['field name'] == 'casualty_imd_decile'])

# %%
# df[df['casualty_imd_decile'] == -1].count()
count = (df['casualty_imd_decile'] == -1).sum()
percentage = (count / len(df)) * 100

print(f"Count: {count}")
print(f"Percentage: {percentage:.2f}%")

# %%
# df['casualty_imd_decile'].unique()
gdf[gdf['field name'] == 'casualty_imd_decile']

df['casualty_imd_decile'] = df['casualty_imd_decile'].replace({
    -1: np.nan
})


# %% [markdown]
# ---------------
# ### sex_of_casualty
# 

# %%
print(df['sex_of_casualty'].unique())

print(gdf[gdf['field name'] == 'sex_of_casualty'])

# %%
count = (df['sex_of_casualty'] == 9).sum()
percentage = (count / len(df)) * 100

print(f"Count: {count}")
print(f"Percentage: {percentage:.2f}%")

# %%
df['sex_of_casualty'] = df['sex_of_casualty'].replace({-1: np.nan})

# df['sex_of_casualty'] = df['sex_of_casualty'].replace({9: np.nan})


# %%
print(df['sex_of_casualty'].unique())

# %% [markdown]
# ---------------
# ### age_band_of_casualty
# 

# %%
# print(df['age_band_of_casualty'].unique())

print(gdf[gdf['field name'] == 'age_band_of_casualty'])

# %%
count = (df['age_band_of_casualty'] == 9).sum()
percentage = (count / len(df)) * 100

print(f"Count: {count}")
print(f"Percentage: {percentage:.2f}%")

# %%
df['age_band_of_casualty'] = df['age_band_of_casualty'].replace({-1: np.nan})


# %%
print(df['age_band_of_casualty'].unique())

# %% [markdown]
# -------------------
# ### pedestrian_road_maintenance_worker

# %%
print(df['pedestrian_road_maintenance_worker'].unique())

print(gdf[gdf['field name'] == 'pedestrian_road_maintenance_worker'])

# %%
count = (df['pedestrian_road_maintenance_worker'] == 2).sum()
percentage = (count / len(df)) * 100

print(f"Count: {count}")
print(f"Percentage: {percentage:.2f}%")

# %%
df['pedestrian_road_maintenance_worker'] = df['pedestrian_road_maintenance_worker'].replace({-1: np.nan})
df['pedestrian_road_maintenance_worker'] = df['pedestrian_road_maintenance_worker'].replace({2: np.nan})


# %%
print(gdf[gdf['field name'] == 'pedestrian_road_maintenance_worker'])

# %%
print(df['pedestrian_road_maintenance_worker'].unique())

# %% [markdown]
# ------------------
# ### pedestrian_location
# 

# %%
print(df['pedestrian_location'].unique())

print(gdf[gdf['field name'] == 'pedestrian_location'])

# %%
count = (df['pedestrian_location'] == 10).sum()
percentage = (count / len(df)) * 100

print(f"Count: {count}")
print(f"Percentage: {percentage:.2f}%")

# %%
df['pedestrian_location'] = df['pedestrian_location'].replace({-1: np.nan})

df['pedestrian_location'] = df['pedestrian_location'].replace({10: np.nan})


# %%
print(df['pedestrian_location'].unique())

# %% [markdown]
# ------------------
# ### casualty_distance_banding
# 

# %%
print(df['casualty_distance_banding'].unique())

print(gdf[gdf['field name'] == 'casualty_distance_banding'])

# %%
count = (df['casualty_distance_banding'] == -1).sum()
percentage = (count / len(df)) * 100

print(f"Count: {count}")
print(f"Percentage: {percentage:.2f}%")

# %%
df['casualty_distance_banding'] = df['casualty_distance_banding'].replace({-1: np.nan})

# %%
print(df['casualty_distance_banding'].unique())

# %% [markdown]
# ------------------
# ### casualty_injury_based

# %% [markdown]
# ------------------
# ### escooter_flag

# %%
print(df['escooter_flag'].unique())

print(gdf[gdf['field name'] == 'escooter_flag'])

# %% [markdown]
# ------------------
# ### orphan casualty records
# 

# %%
PROCESSED_FILE = PROJECT_ROOT / 'data' / 'processed' / 'collision_processed.csv'
cdf = pd.read_csv(PROCESSED_FILE, index_col=0)

# %%
orphans = cdf[
    ~cdf['collision_ref_no'].isin(df['collision_ref_no'])
]
orphans

# %% [markdown]
# ------------
# ### Output parquet file

# %%
# %pip install pyarrow

# %%
import pyarrow
print(pyarrow.__version__)

# %%
# from pandas.io.parquet import to_parquet
df.to_parquet(PROCESSED_FILE_OUTPUT, index=False)

# %% [markdown]
# ------------
# ### Checking for dublicate rows

# %%
df.duplicated().sum()

# %% [markdown]
# ------------------
# ### Lables columns for above columns AND Draft
# 

# %%
df.columns

# %%
PROCESSED_FILE = PROJECT_ROOT / 'data' / 'processed' / 'collision_processed.csv'
cdf = pd.read_csv(PROCESSED_FILE, index_col=0)

cdf.columns

# %%
df.index.name

# %%
df.index.to_frame(index=False).assign(
    casualty_reference=df['casualty_reference'].values
).duplicated(
    subset=['collision_index', 'casualty_reference']
).sum()

# %%
import pyarrow
print(pyarrow.__version__)

# %%
columns = df.columns.tolist()

pairs = [
    (col, f"{col}_label")
    for col in columns
    if not col.endswith('_label') and f"{col}_label" in columns
]

# len(pairs)
pairs

# %%
paired_columns = {col for pair in pairs for col in pair}

unpaired_columns = [
    col for col in columns
    if col not in paired_columns
]

unpaired_columns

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


