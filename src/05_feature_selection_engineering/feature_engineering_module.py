import numpy as np
import pandas as pd

PEDAL_CYCLE_CODES = {1}
MOTORCYCLE_CODES = {2, 3, 4, 5, 23, 97}
HGV_CODES = {20, 21, 98}
BUS_COACH_CODES = {10, 11}

ALWAYS_DROP = {

    # IDs & constant year
    "collision_index",
    "collision_ref_no",
    "collision_year",

    # Target & its relatives (all derived from collision severity -> leakage)
    "severe",
    "collision_severity",
    "enhanced_severity_collision",
    "collision_injury_based",
    "collision_adjusted_severity_serious",
    "collision_adjusted_severity_slight",

    # Post-crash leakage
    "number_of_casualties",
    "did_police_officer_attend_scene_of_accident",
    
    # Raw datetime strings
    "date",
    "time",

    # Historic duplicates
    "junction_detail_historic",
    "pedestrian_crossing_human_control_historic",
    "pedestrian_crossing_physical_facilities_historic",
    "carriageway_hazards_historic",

    # Redundant and just duplicates for the latitude, longitude
    "location_easting_osgr",
    "location_northing_osgr",
    "first_road_number",
    "second_road_number",
    "local_authority_district",
    "local_authority_ons_district",
    "local_authority_highway",

    # It's not like a flag (it's a value from 1-99 representing police department, E.G. Manchester, London)
    "police_force",

    # The guide says those are smt special for England and Wales
    "lsoa_of_accident_location",
}


# -------------------------------------------------------------------------
# Top 10 features for accident severity prediction
# Selected based on domain knowledge of what predicts severe (fatal/serious)
# vs slight collisions:
#   1. speed_limit          - higher speed = more severe outcomes
#   2. light_conditions     - darkness increases severity
#   3. road_surface_conditions - wet/icy surfaces increase severity
#   4. weather_conditions   - rain/fog/snow reduce visibility & braking
#   5. junction_detail      - junctions are high-conflict locations
#   6. veh_has_hgv          - heavy goods vehicles increase severity
#   7. veh_has_motorcycle   - motorcyclists have no protection
#   8. urban_or_rural_area  - rural roads often have higher severity
#   9. is_rush_hour         - congestion affects crash types
#  10. is_night             - night driving = fatigue + reduced visibility
# -------------------------------------------------------------------------
TOP_10_FEATURES = [
    "speed_limit",
    "light_conditions",
    "road_surface_conditions",
    "weather_conditions",
    "junction_detail",
    "veh_has_hgv",
    "veh_has_motorcycle",
    "urban_or_rural_area",
    "is_rush_hour",
    "is_night",
]


def select_top_features(X, feature_list=None):
    """
    Return X with only the top feature columns.

    Parameters
    ----------
    X : pd.DataFrame
        Full feature matrix.
    feature_list : list of str, optional
        Column names to keep. Defaults to TOP_10_FEATURES.

    Returns
    -------
    X_subset : pd.DataFrame
        X with only the requested feature columns.
    """
    if feature_list is None:
        feature_list = TOP_10_FEATURES

    # Only keep columns that actually exist in X
    existing = [c for c in feature_list if c in X.columns]
    missing = [c for c in feature_list if c not in X.columns]
    if missing:
        print(f"Warning: these top features are missing from X: {missing}")

    return X[existing].copy()


def unmatched_drop_names(df):
    """Drop names that do not match any column in df (catches stale/typo names)."""
    return sorted(ALWAYS_DROP - set(df.columns))


def add_collision_features(df):
    out = df.copy()

    dt = pd.to_datetime(out["datetime"], errors="coerce")
    out["hour"] = dt.dt.hour

    # Gemini's recommendation (we will check it in modeling at first)
    # out["hour_sin"] = np.sin(2 * np.pi * out["hour"] / 24.0)
    # out["hour_cos"] = np.cos(2 * np.pi * out["hour"] / 24.0)

    # 1=Sunday, 7=Saturday
    out["is_weekend"] = out["day_of_week"].isin([1, 7])
    out["is_rush_hour"] = out["hour"].isin([7, 8, 9, 16, 17, 18]) & ~out["is_weekend"]
    out["is_night"] = out["hour"].isin([22, 23, 0, 1, 2, 3, 4, 5])

    # 1=Daylight; 4, 5, 6, 7=Darkness variants
    out["is_dark"] = out["light_conditions"].isin([4, 5, 6, 7])
    out["is_dark_no_lights"] = out["light_conditions"].isin([5, 6])
    out["is_high_speed"] = out["speed_limit"] >= 60

    # carriageway_hazards may not exist in all decoded datasets
    if "carriageway_hazards" in out.columns:
        out["has_carriageway_hazard"] = out["carriageway_hazards"].notna()
    else:
        out["has_carriageway_hazard"] = False

    return out


def aggregate_vehicle_features(vehicles):
    v = vehicles.copy()

    v["_is_cycle"] = v["vehicle_type"].isin(PEDAL_CYCLE_CODES).fillna(False)
    v["_is_moto"] = v["vehicle_type"].isin(MOTORCYCLE_CODES).fillna(False)
    v["_is_hgv"] = v["vehicle_type"].isin(HGV_CODES).fillna(False)
    v["_is_bus"] = v["vehicle_type"].isin(BUS_COACH_CODES).fillna(False)
    v["_is_escooter"] = (v["escooter_flag"] == 1).fillna(False)
    v["_is_towing"] = v["towing_and_articulation"].isin([1, 2, 3, 4, 5]).fillna(False)

    return v.groupby("collision_index", as_index=False).agg(
        veh_count=("vehicle_reference", "count"),
        veh_has_cycle=("_is_cycle", "any"),
        veh_has_motorcycle=("_is_moto", "any"),
        veh_has_hgv=("_is_hgv", "any"),
        veh_has_bus=("_is_bus", "any"),
        veh_has_escooter=("_is_escooter", "any"),
        veh_has_towing=("_is_towing", "any"),
        # veh_min_driver_age=("age_of_driver", "min"),
        # veh_max_driver_age=("age_of_driver", "max"),
        # veh_mean_vehicle_age=("age_of_vehicle", "mean"),
        # veh_max_engine_cc=("engine_capacity_cc", "max"),
        # veh_min_driver_imd=("driver_imd_decile", "min"),
    )


def build_modeling_table(collisions, vehicles=None, keep_datetime_for_split=True):
    df = add_collision_features(collisions)

    if vehicles is not None:
        df = df.merge(aggregate_vehicle_features(vehicles), on="collision_index", how="left")

    df = df[df["severe"].notna()].copy()
    y = df["severe"].astype("int8")

    label_cols = {c for c in df.columns if c.endswith("_label")}
    drop_cols = (ALWAYS_DROP | label_cols) & set(df.columns)

    # veh_count is an exact copy of number_of_vehicles; keep one of them.
    if {"number_of_vehicles", "veh_count"} <= set(df.columns):
        drop_cols.add("veh_count")

    if not keep_datetime_for_split and "datetime" in df.columns:
        drop_cols.add("datetime")

    X = df.drop(columns=sorted(drop_cols))
    return X, y
