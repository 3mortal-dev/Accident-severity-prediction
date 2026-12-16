import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, OrdinalEncoder, StandardScaler

NUMERIC_COLS = [
    "latitude",
    "longitude",
    "speed_limit",
    "hour",
    "veh_count",
    "number_of_vehicles",
]

BOOL_COLS = [
    "is_weekend",
    "is_rush_hour",
    "is_night",
    "is_dark",
    "is_dark_no_lights",
    "is_high_speed",
    "has_carriageway_hazard",
    "veh_has_cycle",
    "veh_has_motorcycle",
    "veh_has_hgv",
    "veh_has_bus",
    "veh_has_escooter",
    "veh_has_towing",
]

CATEGORICAL_COLS = [
    "day_of_week",
    "first_road_class",
    "second_road_class",
    "road_type",
    "junction_detail",
    "junction_control",
    "pedestrian_crossing",
    "light_conditions",
    "weather_conditions",
    "road_surface_conditions",
    "special_conditions_at_site",
    "carriageway_hazards",
    "urban_or_rural_area",
    "trunk_road_flag",
    "local_authority_highway_current",
]


def _to_float_array(df):
    """Convert nullable dtypes (Int64/boolean) to standard float64"""
    return df.astype("float64").to_numpy()


def _normalise_category_value(value):
    """Render a category code consistently as a string.

    Numeric columns with missing values are read by pandas as floats, so a
    code like 3 can become 3.0.  Normalising integral numbers to "3" keeps
    training categories aligned with the integer codes sent by the Streamlit
    app.
    """
    if pd.isna(value):
        return np.nan

    if isinstance(value, (bool, np.bool_)):
        return str(bool(value))

    if isinstance(value, (int, np.integer)):
        return str(int(value))

    if isinstance(value, (float, np.floating)):
        number = float(value)
        if pd.isna(number):
            return np.nan
        return str(int(number)) if number.is_integer() else str(number)

    text = str(value).strip()
    try:
        number = float(text)
    except ValueError:
        return text
    if pd.isna(number):
        return np.nan
    return str(int(number)) if number.is_integer() else str(number)


def _to_str_array(df):
    """Convert coded categories to strings"""
    out = df.astype("object").copy()
    for col in out.columns:
        out[col] = out[col].map(_normalise_category_value)
    return out.to_numpy()


def _resolve_columns(X):
    num = [c for c in NUMERIC_COLS if c in X.columns]
    bol = [c for c in BOOL_COLS if c in X.columns]
    cat = [c for c in CATEGORICAL_COLS if c in X.columns]

    # Fail loudly instead of silently dropping columns (the old behaviour hid
    # target-leakage columns such as collision_adjusted_severity_*).
    known = set(num) | set(bol) | set(cat)
    unknown = [c for c in X.columns if c not in known]
    if unknown:
        raise ValueError(
            "Unhandled feature columns (add them to NUMERIC_COLS, BOOL_COLS or "
            f"CATEGORICAL_COLS, or drop them in ALWAYS_DROP): {unknown}"
        )
    return num, bol, cat


def linear_preprocessor(X):
    """Preprocessor for Logistic Regression / linear models"""
    num, bol, cat = _resolve_columns(X)

    num_pipe = Pipeline([
        ("to_float", FunctionTransformer(_to_float_array, feature_names_out="one-to-one")),
        ("impute", SimpleImputer(strategy="median", add_indicator=True)),
        ("scale", StandardScaler()),
    ])

    bool_pipe = Pipeline([
        ("to_float", FunctionTransformer(_to_float_array, feature_names_out="one-to-one")),
        ("impute", SimpleImputer(strategy="most_frequent")),
    ])

    cat_pipe = Pipeline([
        ("to_str", FunctionTransformer(_to_str_array, feature_names_out="one-to-one")),
        ("impute", SimpleImputer(strategy="constant", fill_value="missing")),
        ("ohe", OneHotEncoder(handle_unknown="ignore", min_frequency=0.01, sparse_output=False)),
    ])

    return ColumnTransformer(
        transformers=[
            ("num", num_pipe, num),
            ("bool", bool_pipe, bol),
            ("cat", cat_pipe, cat),
        ],
        remainder="drop",
    )


def tree_preprocessor(X: pd.DataFrame) -> ColumnTransformer:
    """Preprocessor for LightGBM / XGBoost / Random Forest"""
    num, bol, cat = _resolve_columns(X)

    num_bool_pipe = Pipeline([
        ("to_float", FunctionTransformer(_to_float_array, feature_names_out="one-to-one")),
    ])

    cat_pipe = Pipeline([
        ("to_str", FunctionTransformer(_to_str_array, feature_names_out="one-to-one")),
        (
            "ord",
            OrdinalEncoder(
                handle_unknown="use_encoded_value",
                unknown_value=-1,
                encoded_missing_value=-1,
            ),
        ),
    ])

    return ColumnTransformer(
        transformers=[
            ("num_bool", num_bool_pipe, num + bol),
            ("cat", cat_pipe, cat),
        ],
        remainder="drop",
    )

# We might add a pipeline for testing the GNB classification model (but not for now)
