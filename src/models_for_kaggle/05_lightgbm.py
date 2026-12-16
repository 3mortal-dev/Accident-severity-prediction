"""
05 — LightGBM

Gradient boosting with decision trees, optimized for speed and memory. Similar
to XGBoost but often faster to train and uses less memory. Good alternative
when XGBoost is too slow.

Data source: decoded CSVs in data/decoded/ (NOT parquet).
Columns are explicitly dropped from the decoded datasets below.

Run it separately:
    python src/models_for_kaggle/05_lightgbm.py
"""

from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "src").exists())
sys.path.append(str(ROOT / "src" / "06_split_preprocess"))
sys.path.append(str(ROOT / "src" / "05_feature_selection_engineering"))

from split import blocked_month_cv, DEFAULT_VAL_END
from preprocess import tree_preprocessor
from feature_engineering_module import select_top_features

from lightgbm import LGBMClassifier
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    average_precision_score,
    roc_auc_score,
    precision_score,
    recall_score,
    f1_score,
    accuracy_score,
    precision_recall_curve,
)


# -------------------------------------------------------------------------
# Explicitly dropped columns from the decoded collisions CSV
# -------------------------------------------------------------------------
COLLISIONS_DROP = [
    # IDs and constants
    "collision_index",
    "collision_ref_no",
    "collision_year",

    # Target and leakage (derived from collision severity)
    "severe",
    "collision_severity",
    "enhanced_severity_collision",
    "collision_injury_based",
    "collision_adjusted_severity_serious",
    "collision_adjusted_severity_slight",

    # Post-crash leakage (known only after the crash happened)
    "number_of_casualties",
    "did_police_officer_attend_scene_of_accident",

    # Raw datetime strings (replaced by the parsed 'datetime' column)
    "date",
    "time",

    # Historic / duplicate variants
    "pedestrian_crossing_human_control_historic",

    # Redundant geographic / road number columns
    "location_easting_osgr",
    "location_northing_osgr",
    "first_road_number",
    "second_road_number",
    "local_authority_ons_district",
    "local_authority_highway",
    "local_authority_district",

    # Not a predictive flag (police department code 1-99)
    "police_force",

    # Special to England and Wales only
    "lsoa_of_accident_location",

    # All *_label columns (decoded text copies of coded fields)
    # These are added below dynamically.
]


def get_label_columns(df):
    """Return all columns ending with '_label' (decoded text copies)."""
    return [c for c in df.columns if c.endswith("_label")]


def build_X_y_from_decoded(collisions_df, vehicles_df):
    """
    Load decoded CSVs, explicitly drop unwanted columns, and return X, y.

    Returns
    -------
    X : pd.DataFrame
        Feature matrix with datetime kept for time-based splitting.
    y : pd.Series
        Binary target (1 = severe, 0 = slight).
    """
    coll = collisions_df.copy()
    veh = vehicles_df.copy()

    # Identify target before dropping
    y = coll["severe"].copy().astype("int8")

    # Build the full drop list: static drops + dynamic _label columns
    drop_cols = COLLISIONS_DROP + get_label_columns(coll)
    # Only drop columns that actually exist (avoid KeyError)
    # Keep collision_index for vehicle merge, keep 'severe' for notna() filter
    drop_cols = [c for c in drop_cols if c in coll.columns and c not in ("collision_index", "severe")]

    # Drop unwanted columns from collisions
    coll = coll.drop(columns=drop_cols)

    # Keep datetime for splitting
    if "datetime" not in coll.columns:
        raise ValueError("'datetime' column missing from decoded collisions after drops")

    # Add simple time features
    dt = pd.to_datetime(coll["datetime"], errors="coerce")
    coll["hour"] = dt.dt.hour
    coll["is_weekend"] = coll["day_of_week"].isin([1, 7])
    coll["is_rush_hour"] = coll["hour"].isin([7, 8, 9, 16, 17, 18]) & ~coll["is_weekend"]
    coll["is_night"] = coll["hour"].isin([22, 23, 0, 1, 2, 3, 4, 5])
    coll["is_dark"] = coll["light_conditions"].isin([4, 5, 6, 7])
    coll["is_dark_no_lights"] = coll["light_conditions"].isin([5, 6])
    coll["is_high_speed"] = coll["speed_limit"] >= 60
    if "carriageway_hazards" in coll.columns:
        coll["has_carriageway_hazard"] = coll["carriageway_hazards"].notna()
    else:
        coll["has_carriageway_hazard"] = False

    # Merge vehicle aggregate features
    v = veh.copy()
    v["_is_cycle"] = v["vehicle_type"].isin({1}).fillna(False)
    v["_is_moto"] = v["vehicle_type"].isin({2, 3, 4, 5, 23, 97}).fillna(False)
    v["_is_hgv"] = v["vehicle_type"].isin({20, 21, 98}).fillna(False)
    v["_is_bus"] = v["vehicle_type"].isin({10, 11}).fillna(False)
    v["_is_escooter"] = (v["escooter_flag"] == 1).fillna(False)
    v["_is_towing"] = v["towing_and_articulation"].isin([1, 2, 3, 4, 5]).fillna(False)

    veh_agg = v.groupby("collision_index", as_index=False).agg(
        veh_count=("vehicle_reference", "count"),
        veh_has_cycle=("_is_cycle", "any"),
        veh_has_motorcycle=("_is_moto", "any"),
        veh_has_hgv=("_is_hgv", "any"),
        veh_has_bus=("_is_bus", "any"),
        veh_has_escooter=("_is_escooter", "any"),
        veh_has_towing=("_is_towing", "any"),
    )

    coll = coll.merge(veh_agg, on="collision_index", how="left")

    # collision_index is no longer needed after the merge
    if "collision_index" in coll.columns:
        coll = coll.drop(columns=["collision_index"])

    # Keep rows where target is not missing
    coll = coll[coll["severe"].notna()].copy()
    y = coll["severe"].astype("int8")
    coll = coll.drop(columns=["severe"])

    X = coll.reset_index(drop=True)
    y = y.reset_index(drop=True)

    return X, y


def main():
    # ---------------------------------------------------------
    # 1. Load decoded data (CSV, not parquet)
    # ---------------------------------------------------------
    collisions = pd.read_csv(ROOT / "data/decoded/collisions_decoded.csv")
    vehicles = pd.read_csv(ROOT / "data/decoded/vehicles_decoded.csv")

    X, y = build_X_y_from_decoded(collisions, vehicles)

    # Keep datetime for CV split, then select top 10 features
    datetime_col = X["datetime"].copy()
    X = select_top_features(X)
    X["datetime"] = datetime_col  # add back for blocked_month_cv
    print(f"Features after selection: {len(X.columns)} columns (including datetime)")

    # ---------------------------------------------------------
    # 2. Set up cross-validation
    # ---------------------------------------------------------
    # Use only the first 10 months (Jan-Oct); leave Nov-Dec out of CV
    cv_mask = pd.to_datetime(X["datetime"], errors="coerce") <= pd.Timestamp(DEFAULT_VAL_END)
    X_cv = X.loc[cv_mask].reset_index(drop=True)
    y_cv = y.loc[cv_mask].reset_index(drop=True)

    # Blocked-month CV: 5 folds over the first 10 months, each validating
    # on a different 2-month block and training on the other 8 months
    folds = list(blocked_month_cv(X_cv, val_months=2))

    records = []

    # ---------------------------------------------------------
    # 3. Model hyperparameters (easy English explanations)
    # ---------------------------------------------------------
    # n_estimators: how many boosting rounds (trees) to build. More = usually
    #   better accuracy but slower and more risk of overfitting. Default = 100.
    n_estimators = 400

    # learning_rate: how much each tree contributes to the final prediction.
    #   Smaller = slower learning but often better accuracy (needs more trees).
    #   Larger = faster learning but may overfit. Default = 0.1.
    learning_rate = 0.05

    # num_leaves: maximum number of leaves in each tree. More leaves = more
    #   complex trees but higher overfitting risk. Default = 31.
    num_leaves = 31

    # min_child_samples: minimum number of data points needed in a leaf.
    #   Higher = simpler trees, less overfitting. Default = 20.
    min_child_samples = 50

    # subsample: fraction of training rows used for each tree. Less than 1.0
    #   (e.g., 0.8) introduces randomness that reduces overfitting. Default = 1.0.
    subsample = 0.8

    # colsample_bytree: fraction of features used for each tree. Less than 1.0
    #   reduces overfitting and speeds up training. Default = 1.0.
    colsample_bytree = 0.8

    # class_weight: how to handle imbalanced classes.
    #   None: treat all classes equally.
    #   "balanced": automatically adjust weights so the rare severe class counts more.
    class_weight = "balanced"   # try "balanced" if the model misses too many severe crashes

    # n_jobs: how many CPU cores to use. -1 = use all available cores.
    n_jobs = -1

    # random_state: seed for reproducibility. Same number = same results every run.
    random_state = 42

    # verbose: how much training progress to print. -1 = silent, 0+ = print info.
    verbose = -1

    for fold, (train_idx, val_idx) in enumerate(folds, 1):
        X_tr_full = X_cv.iloc[train_idx]
        y_tr = y_cv.iloc[train_idx]
        X_val_full = X_cv.iloc[val_idx]
        y_val = y_cv.iloc[val_idx]

        # Drop datetime before preprocessing
        X_tr = X_tr_full.drop(columns=["datetime"])
        X_val = X_val_full.drop(columns=["datetime"])

        # -------------------------------------------------
        # 4. Build the LightGBM pipeline
        # -------------------------------------------------
        model = LGBMClassifier(
            n_estimators=n_estimators,
            learning_rate=learning_rate,
            num_leaves=num_leaves,
            min_child_samples=min_child_samples,
            subsample=subsample,
            colsample_bytree=colsample_bytree,
            class_weight=class_weight,
            n_jobs=n_jobs,
            random_state=random_state,
            verbose=verbose,
        )

        pipeline = Pipeline([
            ("preprocess", tree_preprocessor(X_tr)),
            ("model", model),
        ])

        # -------------------------------------------------
        # 5. Train and validate
        # -------------------------------------------------
        pipeline.fit(X_tr, y_tr)
        val_probs = pipeline.predict_proba(X_val)[:, 1]

        # Choose threshold that maximizes F2 on this validation fold
        prec, rec, thresh = precision_recall_curve(y_val, val_probs)
        if len(thresh) > 0:
            p, r = prec[:-1], rec[:-1]
            f2s = 5 * p * r / np.clip(4 * p + r, 1e-9, None)
            best_t = float(thresh[int(np.argmax(f2s))])
            # f1s = 2 * prec[:-1] * rec[:-1] / np.clip(prec[:-1] + rec[:-1], 1e-9, None)
            # best_t = float(thresh[int(np.argmax(f1s))])
        else:
            best_t = 0.5

        val_preds = (val_probs >= best_t).astype(int)

        records.append({
            "fold": fold,
            "model": "LightGBM",
            "pr_auc": average_precision_score(y_val, val_probs),
            "roc_auc": roc_auc_score(y_val, val_probs),
            "best_thresh": best_t,
            "precision": precision_score(y_val, val_preds, zero_division=0),
            "recall": recall_score(y_val, val_preds),
            "f1": f1_score(y_val, val_preds),
            "accuracy": accuracy_score(y_val, val_preds),
            "n_train": len(X_tr),
            "n_val": len(X_val),
        })

        print(
            f"[Fold {fold}] PR-AUC: {records[-1]['pr_auc']:.4f} | "
            f"ROC-AUC: {records[-1]['roc_auc']:.4f} | "
            f"F1: {records[-1]['f1']:.4f} | "
            f"Threshold: {best_t:.4f}"
        )

    # ---------------------------------------------------------
    # 6. Summary
    # ---------------------------------------------------------
    df = pd.DataFrame(records)
    print("\n" + "=" * 60)
    print("SUMMARY — LightGBM")
    print("=" * 60)
    print(df.round(4).to_string(index=False))
    print(f"\nMean PR-AUC: {df['pr_auc'].mean():.4f}")
    print(f"Mean ROC-AUC: {df['roc_auc'].mean():.4f}")
    print(f"Mean F1: {df['f1'].mean():.4f}")


if __name__ == "__main__":
    main()
