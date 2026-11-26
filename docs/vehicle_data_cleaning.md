# Data Cleaning: UK Road Casualty Statistics 2025 (Vehicle table)

**Goal:** clean the **last 16 columns** of the vehicle dataset.

**Files used**

| File | Role |
|---|---|
| `dft-road-casualty-statistics-vehicle-2025__1_.csv` | **Main dataset (no guide).** This is the one we clean. |
| `dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025__1_.xlsx` | Official guide: tells us what each code means. |
| `vehicle_decoded.csv` | Same data + a `_label` column next to every code (used only to *understand* the numbers). |

**Plan**

1. Setup and load the data
2. Understand what the numbers mean (using the two guides)
3. First look at the raw data
4. Find the hidden missing values (`-1`)
5. Replace `-1` with `NaN`
6. Clean text columns
7. Check numeric columns (outliers)
8. Consistency checks between columns
9. Fix data types
10. Missing values summary
11. Save the cleaned data
12. Before vs after summary

> Run the cells from top to bottom (**Shift + Enter**). Read the text above each cell first.

## Step 1: Setup and load the data

We import the libraries and write the file names in one place. If your files are in another folder, change the names below.

```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# File names (change them if your files have different names or are in another folder)
MAIN_FILE  = "dft-road-casualty-statistics-vehicle-2025 (1).csv"
GUIDE_XLSX = "dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025 (1).xlsx"
GUIDE_DATA = "vehicle_decoded.csv"
```

Now we load the **main dataset** and keep only the **last 16 columns**.
We keep `full` (all columns) only to check things later; we work on `raw`.

```python
full = pd.read_csv(MAIN_FILE, low_memory=False)

last_16 = list(full.columns[-16:])   # names of the last 16 columns
raw = full[last_16].copy()           # raw = the original data, we will NOT change it

print("Full dataset shape:", full.shape)
print("Our working data  :", raw.shape)
print("The 16 columns:")
for name in last_16:
    print(" -", name)
```

**Output:**

```text
Full dataset shape: (183948, 32)
Our working data  : (183948, 16)
The 16 columns:
 - hit_object_off_carriageway
 - first_point_of_impact
 - vehicle_left_hand_drive
 - journey_purpose_of_driver_historic
 - journey_purpose_of_driver
 - sex_of_driver
 - age_of_driver
 - age_band_of_driver
 - engine_capacity_cc
 - propulsion_code
 - age_of_vehicle
 - generic_make_model
 - driver_imd_decile
 - lsoa_of_driver
 - escooter_flag
 - driver_distance_banding
```

```python
raw.head()
```

**Output:**

```text
   hit_object_off_carriageway  first_point_of_impact  vehicle_left_hand_drive  \
0                           0                      2                        1   
1                           0                      1                        1   
2                           0                      4                        1   
3                           0                      1                        1   
4                           0                      2                        1   

   journey_purpose_of_driver_historic  journey_purpose_of_driver  \
0                                  -1                          6   
1                                  -1                          6   
2                                  -1                          9   
3                                  -1                          6   
4                                  -1                          6   

   sex_of_driver  age_of_driver  age_band_of_driver  engine_capacity_cc  \
0              1             16                   4                  50   
1              1             18                   4                  50   
2              1             18                   4                  50   
3              1             16                   4                  50   
4              2             29                   6                  -1   

   propulsion_code  age_of_vehicle       generic_make_model  \
0                1              -1  MAKE AND MODEL REDACTED   
1                1              -1  MAKE AND MODEL REDACTED   
2                1              -1  MAKE AND MODEL REDACTED   
3                1              -1  MAKE AND MODEL REDACTED   
4                3              -1              AUDI E-TRON   

   driver_imd_decile lsoa_of_driver  escooter_flag  driver_distance_banding  
0                 10      E01020560              0                        1  
1                  2      E01013994              0                        1  
2                  4      E01035077              0                        1  
3                  7      E01012987              0                        1  
4                 10      E01019251              0                        1
```

## Step 2: Understand what the numbers mean (using the guides)

The data is full of numbers like `1`, `2`, `-1`, `99`. Before cleaning we must know what they mean.

### 2.1 Which codes mean "missing" or "unknown"?
The official guide (Excel) has a table with every code and its label. We search it for labels like *missing*, *unknown*, *not known*, *undefined*.

```python
guide = pd.read_excel(GUIDE_XLSX, sheet_name="2024_code_list")

# Keep only the vehicle table and only our 16 columns
guide = guide[(guide["table"] == "vehicle") & (guide["field name"].isin(last_16))]

# Find the codes whose label sounds like "missing / unknown"
words = "missing|unknown|not known|undefined"
missing_labels = guide[guide["label"].str.contains(words, case=False, na=False)]

missing_labels[["field name", "code/format", "label"]]
```

**Output:**

```text
                              field name code/format  \
1600          hit_object_off_carriageway          99   
1601          hit_object_off_carriageway          -1   
1607               first_point_of_impact           9   
1608               first_point_of_impact          -1   
1611             vehicle_left_hand_drive           9   
1612             vehicle_left_hand_drive          -1   
1618  journey_purpose_of_driver_historic           6   
1619  journey_purpose_of_driver_historic          15   
1620  journey_purpose_of_driver_historic          -1   
1623           journey_purpose_of_driver           6   
1627           journey_purpose_of_driver          -1   
1630                       sex_of_driver           3   
1631                       sex_of_driver          -1   
1633                       age_of_driver          -1   
1645                  age_band_of_driver          -1   
1647                  engine_capacity_cc          -1   
1660                     propulsion_code          -1   
1663                  generic_make_model          -1   
1674                   driver_imd_decile          -1   

                             label  
1600       unknown (self reported)  
1601  Data missing or out of range  
1607       unknown (self reported)  
1608  Data missing or out of range  
1611                       Unknown  
1612  Data missing or out of range  
1618                     Not known  
1619               Other/Not known  
1620  Data missing or out of range  
1623    Not known or not requested  
1627  Data missing or out of range  
1630                     Not known  
1631  Data missing or out of range  
1633  Data missing or out of range  
1645  Data missing or out of range  
1647  Data missing or out of range  
1660                     Undefined  
1663  Data missing or out of range  
1674  Data missing or out of range
```

**What we learn:** `-1` means *Data missing or out of range* (or *Undefined*) in most columns. Some columns also have their own "unknown" code:
`99` (hit object), `9` (first point of impact, left-hand drive), `3` (sex), `6` (journey purpose).

> **Our decision:** we convert **only `-1`** to `NaN`. The other "unknown" codes (`99`, `9`, `3`, `6`) and the text `MAKE AND MODEL REDACTED` are real values written in the official data, so we **keep them as they are** and do not convert or fill them.

### 2.2 Meaning + count of every code
`vehicle_decoded.csv` has the same rows as our main file, plus a `_label` column. First we check that the rows really match.

Now a small helper function: for any column it shows **code, meaning, and how many rows** have it.

```python
guide_data = pd.read_csv(GUIDE_DATA, low_memory=False)
def show_codes(col):
    table = guide_data.groupby([col, col + "_label"], dropna=False).size().reset_index(name="rows")
    return table

# These are the columns whose values are codes (categories)
code_cols = ["hit_object_off_carriageway", "first_point_of_impact", "vehicle_left_hand_drive",
             "journey_purpose_of_driver_historic", "journey_purpose_of_driver", "sex_of_driver",
             "age_band_of_driver", "propulsion_code", "driver_imd_decile",
             "escooter_flag", "driver_distance_banding"]

for col in code_cols[:4]:
    print("-----", col, "-----")
    display(show_codes(col))
```

**Output:**

```text
----- hit_object_off_carriageway -----
```

**Output:**

```text
    hit_object_off_carriageway hit_object_off_carriageway_label    rows
0                           -1     Data missing or out of range    3067
1                            0                              NaN  157281
2                            1      Road sign or traffic signal     953
3                            2                        Lamp post     744
4                            3    Telegraph or electricity pole     380
5                            4                             Tree    2057
6                            5          Bus stop or bus shelter      78
7                            6            Central crash barrier     471
8                            7       Near/Offside crash barrier     523
9                            8               Submerged in water      12
10                           9                    Entered ditch     988
11                          10           Other permanent object    1680
12                          11                    Wall or fence    2244
13                          99          unknown (self reported)   13470
```

**Output:**

```text
----- first_point_of_impact -----
```

**Output:**

```text
   first_point_of_impact   first_point_of_impact_label   rows
0                     -1  Data missing or out of range   3764
1                      0                Did not impact   7754
2                      1                         Front  90893
3                      2                          Back  27699
4                      3                       Offside  24962
5                      4                      Nearside  21894
6                      9       unknown (self reported)   6982
```

**Output:**

```text
----- vehicle_left_hand_drive -----
```

**Output:**

```text
   vehicle_left_hand_drive vehicle_left_hand_drive_label    rows
0                       -1  Data missing or out of range     196
1                        1                            No  162921
2                        2                           Yes    2690
3                        9                       Unknown   18141
```

**Output:**

```text
----- journey_purpose_of_driver_historic -----
```

**Output:**

```text
   journey_purpose_of_driver_historic  \
0                                  -1   
1                                   1   
2                                   2   
3                                   3   
4                                   4   
5                                   5   
6                                   6   

  journey_purpose_of_driver_historic_label    rows  
0             Data missing or out of range  161056  
1                  Journey as part of work    3059  
2                   Commuting to/from work    2114  
3              Taking pupil to/from school     215  
4              Pupil riding to/from school     122  
5                                    Other    7205  
6                                Not known   10177
```

```python
for col in code_cols[4:8]:
    print("-----", col, "-----")
    display(show_codes(col))
```

**Output:**

```text
----- journey_purpose_of_driver -----
```

**Output:**

```text
   journey_purpose_of_driver             journey_purpose_of_driver_label  \
0                         -1                Data missing or out of range   
1                          1                     Journey as part of work   
2                          2                   Commuting to or from work   
3                          6                  Not known or not requested   
4                          7            Education and educational escort   
5                          8  Emergency vehicle (blue light) on response   
6                          9                Personal business or leisure   

    rows  
0   4395  
1  22931  
2  19036  
3  92618  
4   2042  
5    649  
6  42277
```

**Output:**

```text
----- sex_of_driver -----
```

**Output:**

```text
   sex_of_driver           sex_of_driver_label    rows
0             -1  Data missing or out of range    4307
1              1                          Male  112413
2              2                        Female   47045
3              3                     Not known   20183
```

**Output:**

```text
----- age_band_of_driver -----
```

**Output:**

```text
    age_band_of_driver      age_band_of_driver_label   rows
0                   -1  Data missing or out of range  28262
1                    1                         0 - 5     45
2                    2                        6 - 10    380
3                    3                       11 - 15   1923
4                    4                       16 - 20  12821
5                    5                       21 - 25  16436
6                    6                       26 - 35  34424
7                    7                       36 - 45  30241
8                    8                       46 - 55  23920
9                    9                       56 - 65  19622
10                  10                       66 - 75   9036
11                  11                       Over 75   6838
```

**Output:**

```text
----- propulsion_code -----
```

**Output:**

```text
    propulsion_code propulsion_code_label   rows
0                -1             Undefined  38869
1                 1                Petrol  74024
2                 2             Heavy oil  50184
3                 3              Electric   6060
4                 5                   Gas     64
5                 6      Petrol/Gas (LPG)      5
6                 7           Gas/Bi-fuel     74
7                 8       Hybrid electric  14193
8                 9            Gas Diesel      1
9                10   New fuel technology      1
10               12       Electric diesel    473
```

```python
for col in code_cols[8:]:
    print("-----", col, "-----")
    display(show_codes(col))
```

**Output:**

```text
----- driver_imd_decile -----
```

**Output:**

```text
    driver_imd_decile       driver_imd_decile_label   rows
0                  -1  Data missing or out of range  41539
1                   1             Most deprived 10%  15577
2                   2          More deprived 10-20%  16550
3                   3          More deprived 20-30%  16512
4                   4          More deprived 30-40%  15687
5                   5          More deprived 40-50%  15166
6                   6          Less deprived 40-50%  14725
7                   7          Less deprived 30-40%  13535
8                   8          Less deprived 20-30%  12677
9                   9          Less deprived 10-20%  11766
10                 10            Least deprived 10%  10214
```

**Output:**

```text
----- escooter_flag -----
```

**Output:**

```text
   escooter_flag           escooter_flag_label    rows
0              0  Vehicle was not an e-scooter  182562
1              1      Vehicle was an e-scooter    1386
```

**Output:**

```text
----- driver_distance_banding -----
```

**Output:**

```text
   driver_distance_banding                      driver_distance_banding_label  \
0                       -1                                                NaN   
1                        1  Collision occurred within 5km of drivers home ...   
2                        2  Collision occurred between 5.001 and 10km of d...   
3                        3  Collision occurred between 10.001 and 20km of ...   
4                        4  Collision occurred between 20.001 and 100km of...   
5                        5  Collision occurred over 100km of drivers home ...   

    rows  
0  41539  
1  74581  
2  23530  
3  18959  
4  19827  
5   5512
```

**Notes from these tables**

- `-1` always means missing / undefined.
- In `hit_object_off_carriageway` the code `0` has **no label** in the guide, but it is the biggest group. It most likely means "no object hit", so we keep it as a valid value.
- In `driver_distance_banding` the code `-1` also has no label, but it is clearly the missing code (same as the other columns).
- The other 5 columns are **not** codes: `age_of_driver` and `engine_capacity_cc` are real numbers, `age_of_vehicle` is a number (all `-1`, see later), and `generic_make_model` and `lsoa_of_driver` are text.

## Step 3: First look at the raw data

```python
raw.info()
```

**Output:**

```text
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 183948 entries, 0 to 183947
Data columns (total 16 columns):
 #   Column                              Non-Null Count   Dtype 
---  ------                              --------------   ----- 
 0   hit_object_off_carriageway          183948 non-null  int64 
 1   first_point_of_impact               183948 non-null  int64 
 2   vehicle_left_hand_drive             183948 non-null  int64 
 3   journey_purpose_of_driver_historic  183948 non-null  int64 
 4   journey_purpose_of_driver           183948 non-null  int64 
 5   sex_of_driver                       183948 non-null  int64 
 6   age_of_driver                       183948 non-null  int64 
 7   age_band_of_driver                  183948 non-null  int64 
 8   engine_capacity_cc                  183948 non-null  int64 
 9   propulsion_code                     183948 non-null  int64 
 10  age_of_vehicle                      183948 non-null  int64 
 11  generic_make_model                  183948 non-null  object
 12  driver_imd_decile                   183948 non-null  int64 
 13  lsoa_of_driver                      183948 non-null  object
 14  escooter_flag                       183948 non-null  int64 
 15  driver_distance_banding             183948 non-null  int64 
dtypes: int64(14), object(2)
memory usage: 22.5+ MB
```

```python
# Summary statistics of the numeric columns
raw.describe().T
```

**Output:**

```text
                                       count         mean          std  min  \
hit_object_off_carriageway          183948.0     7.608786    25.751043 -1.0   
first_point_of_impact               183948.0     1.999625     1.821694 -1.0   
vehicle_left_hand_drive             183948.0     1.801455     2.385012 -1.0   
journey_purpose_of_driver_historic  183948.0    -0.301982     1.959347 -1.0   
journey_purpose_of_driver           183948.0     5.503159     2.791040 -1.0   
sex_of_driver                       183948.0     1.428366     0.777689 -1.0   
age_of_driver                       183948.0    35.135652    22.143411 -1.0   
age_band_of_driver                  183948.0     5.781759     3.367810 -1.0   
engine_capacity_cc                  183948.0  1346.953927  1567.964267 -1.0   
propulsion_code                     183948.0     1.488518     2.263751 -1.0   
age_of_vehicle                      183948.0    -1.000000     0.000000 -1.0   
driver_imd_decile                   183948.0     3.739084     3.543280 -1.0   
escooter_flag                       183948.0     0.007535     0.086475  0.0   
driver_distance_banding             183948.0     1.325630     1.669418 -1.0   

                                      25%     50%     75%      max  
hit_object_off_carriageway            0.0     0.0     0.0     99.0  
first_point_of_impact                 1.0     1.0     3.0      9.0  
vehicle_left_hand_drive               1.0     1.0     1.0      9.0  
journey_purpose_of_driver_historic   -1.0    -1.0    -1.0      6.0  
journey_purpose_of_driver             2.0     6.0     6.0      9.0  
sex_of_driver                         1.0     1.0     2.0      3.0  
age_of_driver                        21.0    35.0    51.0    105.0  
age_band_of_driver                    5.0     6.0     8.0     11.0  
engine_capacity_cc                  124.0  1364.0  1896.0  48000.0  
propulsion_code                       1.0     1.0     2.0     12.0  
age_of_vehicle                       -1.0    -1.0    -1.0     -1.0  
driver_imd_decile                     1.0     4.0     7.0     10.0  
escooter_flag                         0.0     0.0     0.0      1.0  
driver_distance_banding               1.0     1.0     2.0      5.0
```

```python
print("Real empty values (NaN):", raw.isna().sum().sum())
```

**Output:**

```text
Real empty values (NaN): 0
```

**Important:** the result is `0`, but this does **not** mean the data is clean. The dataset never uses empty cells; it writes `-1` instead. Pandas does not know this means "missing", so we must find it and convert it ourselves.

### Duplicated rows

```python
print("Duplicated rows in our 16 columns :", raw.duplicated().sum())
print("Duplicated rows in the FULL dataset:", full.duplicated().sum())
```

**Output:**

```text
Duplicated rows in our 16 columns : 16897
Duplicated rows in the FULL dataset: 0
```

Our 16 columns show many duplicates, but the full dataset has **none**. The reason: our 16 columns do not include the accident ID (`collision_index`), so two different vehicles can look the same. **So we do NOT delete duplicates.**

## Step 4: Find the hidden missing values

From Step 2 we know that `-1` is the missing code. We count how many `-1` each column has.

```python
# Columns that use -1 as a missing value
missing_codes = {
    col: [-1, "-1"]
    for col in raw.columns
}

rows = []

for col, codes in missing_codes.items():
    count = raw[col].isin(codes).sum()

    if count > 0:
        rows.append([col, count, round(count / len(raw) * 100, 1)])

hidden_missing = pd.DataFrame(rows,columns=["column", "missing rows", "% of rows"])

hidden_missing.sort_values("% of rows", ascending=False)
```

**Output:**

```text
                                column  missing rows  % of rows
10                      age_of_vehicle        183948      100.0
3   journey_purpose_of_driver_historic        161056       87.6
13                      lsoa_of_driver         47012       25.6
8                   engine_capacity_cc         44869       24.4
12                   driver_imd_decile         41539       22.6
14             driver_distance_banding         41539       22.6
9                      propulsion_code         38869       21.1
11                  generic_make_model         37531       20.4
6                        age_of_driver         28262       15.4
7                   age_band_of_driver         28262       15.4
4            journey_purpose_of_driver          4395        2.4
5                        sex_of_driver          4307        2.3
1                first_point_of_impact          3764        2.0
0           hit_object_off_carriageway          3067        1.7
2              vehicle_left_hand_drive           196        0.1
```

## Step 5: Replace the missing values with NaN

We make a copy called `clean` and replace every `-1` from Step 4 with `NaN` (the real "empty" value in pandas).

```python
clean = raw.copy()

for col, codes in missing_codes.items():
    clean[col] = clean[col].replace(codes, np.nan)

print("Real empty values (NaN) now:", clean.isna().sum().sum())
```

**Output:**

```text
Real empty values (NaN) now: 668616
```

```python
# Check: after the replace, do any of the "missing" values still exist?
still_there = 0
for col, codes in missing_codes.items():
    still_there += clean[col].isin(codes).sum()
print("Missing codes left in the data:", still_there)
```

**Output:**

```text
Missing codes left in the data: 0
```

## Step 6: Clean the text columns

Two text columns: `generic_make_model` (car model) and `lsoa_of_driver` (area code).

For text we check: extra spaces, upper/lower case, and the correct format.

```python
# Remove extra spaces and make letters uppercase (so "Ford Focus" and "FORD FOCUS" are the same)
clean["generic_make_model"] = clean["generic_make_model"].str.strip().str.upper()
clean["lsoa_of_driver"]     = clean["lsoa_of_driver"].str.strip()

print("Different car models:", clean["generic_make_model"].nunique())
clean["generic_make_model"].value_counts().head(10)
```

**Output:**

```text
Different car models: 776
```

**Output:**

```text
generic_make_model
FORD FIESTA                4654
MAKE AND MODEL REDACTED    3676
VAUXHALL CORSA             3655
VOLKSWAGEN GOLF            3572
FORD FOCUS                 3149
VOLKSWAGEN POLO            2500
VAUXHALL ASTRA             2461
NISSAN QASHQAI             2142
TOYOTA YARIS               2077
BMW 3 SERIES               1997
Name: count, dtype: int64
```

Now the LSOA code. A correct code starts with `E01` or `W01` followed by 6 digits (England and Wales). We check that every value we kept has this shape.

```python
pattern = r"^[EW]01[0-9]{6}$"

has_value = clean["lsoa_of_driver"].notna()
good_format = clean["lsoa_of_driver"].str.match(pattern, na=False)

print("LSOA values with a wrong format:", (has_value & ~good_format).sum())
```

**Output:**

```text
LSOA values with a wrong format: 0
```

No wrong formats, so nothing else to fix here.

## Step 7: Check the numeric columns (outliers)

An **outlier** is a value that is possible on paper but looks wrong. We look at the two real-number columns.

### 7.1 `age_of_driver`

```python
clean["age_of_driver"].describe()
```

**Output:**

```text
count    155686.000000
mean         41.695432
std          17.299351
min           1.000000
25%          28.000000
50%          39.000000
75%          54.000000
max         105.000000
Name: age_of_driver, dtype: float64
```

```python
young = guide_data[(guide_data["age_of_driver"] >= 0) & (guide_data["age_of_driver"] < 16)]
print("Drivers younger than 16:", len(young))
young["vehicle_type_label"].value_counts().head(5)
```

**Output:**

```text
Drivers younger than 16: 2348
```

**Output:**

```text
vehicle_type_label
Pedal cycle                     1812
Personal powered transporter     316
Electric motorcycle               47
Motorcycle 125cc and under        36
Car                               34
Name: count, dtype: int64
```

```python
print("Oldest driver:", clean["age_of_driver"].max())
print("Drivers older than 105:", (clean["age_of_driver"] > 105).sum())
```

**Output:**

```text
Oldest driver: 105.0
Drivers older than 105: 0
```

### 7.2 `engine_capacity_cc`

```python
clean["engine_capacity_cc"].describe()
```

**Output:**

```text
count    139079.000000
mean       1781.824359
std        1573.647929
min           1.000000
25%        1200.000000
50%        1560.000000
75%        1984.000000
max       48000.000000
Name: engine_capacity_cc, dtype: float64
```

```python
print("Smallest values:")
print(clean["engine_capacity_cc"].sort_values().head(8).to_list())
print("Biggest values:")
print(clean["engine_capacity_cc"].sort_values().tail(8).to_list())
```

**Output:**

```text
Smallest values:
[1.0, 8.0, 12.0, 48.0, 48.0, 48.0, 48.0, 48.0]
Biggest values:
[nan, nan, nan, nan, nan, nan, nan, nan]
```

- Values like `49` are normal (a 49cc moped).
- Values `1`, `8`, `12` are too small to be a real engine.
- `48000` is far too big. Let us see what vehicles have big engines:

```python
big = guide_data[guide_data["engine_capacity_cc"] > 8000]
big["vehicle_type_label"].value_counts().head(5)
```

**Output:**

```text
vehicle_type_label
Goods 7.5 tonnes mgw and over           1732
Bus or coach (17 or more pass seats)     347
Goods over 3.5t. and under 7.5t           61
Other vehicle                             37
Van / Goods 3.5 tonnes mgw or under       31
Name: count, dtype: int64
```

Big engines belong to heavy goods vehicles, so they are normal. Only `48000` is an outlier (the next biggest is about 13,000).

**Decision:** we do **not** change these values. Only `-1` is converted to `NaN`, so unusual engine sizes (like `1`, `8`, `12`, or `48000`) are kept as they are. We only note that they look suspicious (4 rows: 3 below 20cc and 1 above 20,000cc).

```python
suspicious_engine = (clean["engine_capacity_cc"] < 20) | (clean["engine_capacity_cc"] > 20000)
print("Rows with a suspicious engine size (not changed):", suspicious_engine.sum())
```

**Output:**

```text
Rows with a suspicious engine size (not changed): 4
```

## Step 8: Consistency checks between columns

We check that columns agree with each other.

### 8.1 Driver age vs age band
Each age band should contain only the ages of its range.

```python
clean.groupby("age_band_of_driver")["age_of_driver"].agg(["min", "max", "count"])
```

**Output:**

```text
                     min    max  count
age_band_of_driver                    
1.0                  1.0    5.0     45
2.0                  6.0   10.0    380
3.0                 11.0   15.0   1923
4.0                 16.0   20.0  12821
5.0                 21.0   25.0  16436
6.0                 26.0   35.0  34424
7.0                 36.0   45.0  30241
8.0                 46.0   55.0  23920
9.0                 56.0   65.0  19622
10.0                66.0   75.0   9036
11.0                76.0  105.0   6838
```

Each band matches its range (for example band 4 = ages 16 to 20), so these two columns agree.

### 8.2 IMD decile vs distance banding
Both come from the driver's home postcode, so they should be missing for the same rows.

```python
same_missing = (clean["driver_imd_decile"].isna() == clean["driver_distance_banding"].isna()).all()
print("Missing in the same rows:", same_missing)
```

**Output:**

```text
Missing in the same rows: True
```

### 8.3 IMD decile vs LSOA code

```python
imd_but_no_lsoa = clean["driver_imd_decile"].notna() & clean["lsoa_of_driver"].isna()
lsoa_but_no_imd = clean["lsoa_of_driver"].notna() & clean["driver_imd_decile"].isna()

print("Has IMD but no LSOA:", imd_but_no_lsoa.sum())
print("Has LSOA but no IMD:", lsoa_but_no_imd.sum())
```

**Output:**

```text
Has IMD but no LSOA: 5473
Has LSOA but no IMD: 0
```

Some drivers have an IMD value but no LSOA. This is probably because LSOA codes only exist for England and Wales. We **keep** the rows as they are, we do not try to invent an LSOA.

### 8.4 E-scooters vs fuel type
E-scooters should be electric (`propulsion_code` = 3).

```python
pd.crosstab(clean["escooter_flag"], clean["propulsion_code"], dropna=False)
```

**Output:**

```text
propulsion_code   1.0    2.0   3.0   5.0   6.0   7.0    8.0   9.0   10.0  \
escooter_flag                                                              
0                74024  50184  6060    64     5    74  14193     1     1   
1                    0      0     0     0     0     0      0     0     0   

propulsion_code  12.0   NaN   
escooter_flag                 
0                 473  37483  
1                   0   1386
```

## Step 9: Fix the data types

After replacing values with `NaN`, the number columns became decimals (`1.0`, `2.0`). We change them back to whole numbers. We use the type `Int64` (capital **I**), a whole-number type that can hold `NaN`.

```python
number_cols = [c for c in clean.columns if c not in ["generic_make_model", "lsoa_of_driver"]]

clean[number_cols] = clean[number_cols].astype("Int64")

clean.dtypes
```

**Output:**

```text
hit_object_off_carriageway             Int64
first_point_of_impact                  Int64
vehicle_left_hand_drive                Int64
journey_purpose_of_driver_historic     Int64
journey_purpose_of_driver              Int64
sex_of_driver                          Int64
age_of_driver                          Int64
age_band_of_driver                     Int64
engine_capacity_cc                     Int64
propulsion_code                        Int64
age_of_vehicle                         Int64
generic_make_model                    object
driver_imd_decile                      Int64
lsoa_of_driver                        object
escooter_flag                          Int64
driver_distance_banding                Int64
dtype: object
```

## Step 10: Missing values summary

Now we see how much is missing in each column after cleaning.

```python
missing_pct = (clean.isna().mean() * 100).round(1).sort_values(ascending=False)
missing_pct
```

**Output:**

```text
age_of_vehicle                        100.0
journey_purpose_of_driver_historic     87.6
lsoa_of_driver                         25.6
engine_capacity_cc                     24.4
driver_imd_decile                      22.6
driver_distance_banding                22.6
propulsion_code                        21.1
generic_make_model                     20.4
age_band_of_driver                     15.4
age_of_driver                          15.4
journey_purpose_of_driver               2.4
sex_of_driver                           2.3
first_point_of_impact                   2.0
hit_object_off_carriageway              1.7
vehicle_left_hand_drive                 0.1
escooter_flag                           0.0
dtype: float64
```

## Step 11: Save the cleaned data

This file keeps **all 16 columns** and keeps the missing values as `NaN` (we did not invent any data).

```python
clean.to_csv("vehicle_cleaned_full.csv", index=False)
print("Saved: vehicle_cleaned_full.csv", clean.shape)
```

**Output:**

```text
Saved: vehicle_cleaned_full.csv (183948, 16)
```

## Step 12: Before vs after summary

```python
summary = pd.DataFrame({
    "hidden missing before (rows)": [raw[c].isin(missing_codes.get(c, [])).sum() for c in last_16],
    "NaN after cleaning (rows)": clean.isna().sum().values,
}, index=last_16)

summary["NaN %"] = (summary["NaN after cleaning (rows)"] / len(clean) * 100).round(1)
summary
```

**Output:**

```text
                                    hidden missing before (rows)  \
hit_object_off_carriageway                                  3067   
first_point_of_impact                                       3764   
vehicle_left_hand_drive                                      196   
journey_purpose_of_driver_historic                        161056   
journey_purpose_of_driver                                   4395   
sex_of_driver                                               4307   
age_of_driver                                              28262   
age_band_of_driver                                         28262   
engine_capacity_cc                                         44869   
propulsion_code                                            38869   
age_of_vehicle                                            183948   
generic_make_model                                         37531   
driver_imd_decile                                          41539   
lsoa_of_driver                                             47012   
escooter_flag                                                  0   
driver_distance_banding                                    41539   

                                    NaN after cleaning (rows)  NaN %  
hit_object_off_carriageway                               3067    1.7  
first_point_of_impact                                    3764    2.0  
vehicle_left_hand_drive                                   196    0.1  
journey_purpose_of_driver_historic                     161056   87.6  
journey_purpose_of_driver                                4395    2.4  
sex_of_driver                                            4307    2.3  
age_of_driver                                           28262   15.4  
age_band_of_driver                                      28262   15.4  
engine_capacity_cc                                      44869   24.4  
propulsion_code                                         38869   21.1  
age_of_vehicle                                         183948  100.0  
generic_make_model                                      37531   20.4  
driver_imd_decile                                       41539   22.6  
lsoa_of_driver                                          47012   25.6  
escooter_flag                                               0    0.0  
driver_distance_banding                                 41539   22.6
```

### Summary of what we did

1. Used the guides to learn what each code means.
2. Found the hidden missing values: **only `-1`** (in every column) and replaced it with `NaN`.
3. Kept the other "unknown" codes (`99`, `9`, `3`, `6`) and the text `MAKE AND MODEL REDACTED` as they are (no conversion, no filling).
4. Cleaned the text columns (spaces, uppercase, LSOA format check).
5. Checked outliers (age and engine size) without changing any value. Young drivers are kept because most are cyclists.
6. Checked consistency: age vs age band, IMD vs distance band, IMD vs LSOA, e-scooters vs fuel type.
7. Did **not** delete duplicates, because the 16 columns have no ID so they are not real duplicates.
8. Fixed the data types (`Int64`).
9. Saved one file: `vehicle_cleaned_full.csv` (all 16 columns, only `-1` replaced with `NaN`).

**Final results:** 183,948 rows. The full version keeps all 16 columns.
