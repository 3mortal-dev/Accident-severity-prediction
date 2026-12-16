
"""
04 — XGBoost

XGBoost accident severity classification using the best hyperparameters
found by Optuna Trial 24.

Data source: decoded CSVs in data/decoded/
Features: all 31 features used during optimization.
Validation: blocked-month cross-validation.
"""

from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd

from xgboost import XGBClassifier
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

ROOT = next(
    p for p in [Path.cwd(), *Path.cwd().parents]
    if (p / "src").exists()
)

import sys

sys.path.append(str(ROOT / "src" / "06_split_preprocess"))

from split import blocked_month_cv, DEFAULT_VAL_END
from preprocess import tree_preprocessor


# ============================================================
# 1. Best hyperparameters — Optuna Trial 24
# ============================================================

BEST_PARAMS = {
    "n_estimators": 1500,
    "learning_rate": 0.0681777414325349,
    "max_depth": 4,
    "min_child_weight": 1.3692036296497538,
    "gamma": 1.8832623484897808,
    "subsample": 0.8989999730882073,
    "colsample_bytree": 0.9138147914319442,
    "reg_alpha": 1.337150765176497e-07,
    "reg_lambda": 4.5920905755585855,
    "scale_pos_weight": 0.6704643674999685,
}

BEST_PR_AUC = 0.4412397212003604
BEST_TRIAL = 24


# ============================================================
# 2. Columns to drop
# ============================================================

COLLISIONS_DROP = [
    "collision_index",
    "collision_ref_no",
    "collision_year",

    # Target and leakage
    "severe",
    "collision_severity",
    "enhanced_severity_collision",
    "collision_injury_based",
    "collision_adjusted_severity_serious",
    "collision_adjusted_severity_slight",

    # Post-crash information
    "number_of_casualties",
    "did_police_officer_attend_scene_of_accident",

    # Replaced by datetime
    "date",
    "time",

    # Historic / duplicate columns
    "pedestrian_crossing_human_control_historic",

    # Redundant geographic / road number columns
    "location_easting_osgr",
    "location_northing_osgr",
    "first_road_number",
    "second_road_number",
    "local_authority_ons_district",
    "local_authority_highway",
    "local_authority_district",

    "police_force",
    "lsoa_of_accident_location",
]


# ============================================================
# 3. Feature columns
# ============================================================

FEATURE_COLUMNS = [
    "longitude",
    "latitude",
    "number_of_vehicles",
    "day_of_week",
    "local_authority_highway_current",
    "first_road_class",
    "road_type",
    "speed_limit",
    "junction_detail",
    "second_road_class",
    "pedestrian_crossing",
    "light_conditions",
    "weather_conditions",
    "road_surface_conditions",
    "urban_or_rural_area",
    "trunk_road_flag",
    "hour",
    "is_weekend",
    "is_rush_hour",
    "is_night",
    "is_dark",
    "is_dark_no_lights",
    "is_high_speed",
    "has_carriageway_hazard",
    "veh_count",
    "veh_has_cycle",
    "veh_has_motorcycle",
    "veh_has_hgv",
    "veh_has_bus",
    "veh_has_escooter",
    "veh_has_towing",
]


# ============================================================
# 4. Build X and y
# ============================================================


def build_pipeline(X_train: pd.DataFrame) -> Pipeline:
    """Create the XGBoost pipeline used by CV and deployment."""
    model = XGBClassifier(
        **BEST_PARAMS,
        objective="binary:logistic",
        eval_metric="aucpr",
        tree_method="hist",
        device="cpu",
        n_jobs=-1,
        random_state=42,
    )

    return Pipeline([
        ("preprocess", tree_preprocessor(X_train)),
        ("model", model),
    ])


def get_label_columns(df):
    """Return decoded label columns."""
    return [c for c in df.columns if c.endswith("_label")]


def build_X_y_from_decoded(collisions_df, vehicles_df):

    coll = collisions_df.copy()
    veh = vehicles_df.copy()

    # Drop unwanted collision columns.
    drop_cols = COLLISIONS_DROP + get_label_columns(coll)

    drop_cols = [
        c for c in drop_cols
        if c in coll.columns
        and c not in ("collision_index", "severe")
    ]

    coll = coll.drop(columns=drop_cols)

    # Check required columns.
    required = ["datetime", "severe", "collision_index"]

    missing = [c for c in required if c not in coll.columns]

    if missing:
        raise ValueError(
            f"Missing required collision columns: {missing}"
        )

    # --------------------------------------------------------
    # Time features
    # --------------------------------------------------------

    dt = pd.to_datetime(coll["datetime"], errors="coerce")

    coll["hour"] = dt.dt.hour

    coll["is_weekend"] = coll["day_of_week"].isin([1, 7])

    coll["is_rush_hour"] = (
        coll["hour"].isin([7, 8, 9, 16, 17, 18])
        & ~coll["is_weekend"]
    )

    coll["is_night"] = coll["hour"].isin(
        [22, 23, 0, 1, 2, 3, 4, 5]
    )

    coll["is_dark"] = coll["light_conditions"].isin([4, 5, 6, 7])

    coll["is_dark_no_lights"] = coll["light_conditions"].isin([5, 6])

    coll["is_high_speed"] = coll["speed_limit"] >= 60

    if "carriageway_hazards" in coll.columns:
        coll["has_carriageway_hazard"] = (
            coll["carriageway_hazards"].notna()
        )
    else:
        coll["has_carriageway_hazard"] = False

    # --------------------------------------------------------
    # Vehicle aggregate features
    # --------------------------------------------------------

    required_vehicle_cols = [
        "collision_index",
        "vehicle_reference",
        "vehicle_type",
        "escooter_flag",
        "towing_and_articulation",
    ]

    missing_vehicle = [
        c for c in required_vehicle_cols if c not in veh.columns
    ]

    if missing_vehicle:
        raise ValueError(
            f"Missing required vehicle columns: {missing_vehicle}"
        )

    v = veh.copy()

    v["_is_cycle"] = v["vehicle_type"].isin([1])
    v["_is_moto"] = v["vehicle_type"].isin([2, 3, 4, 5, 23, 97])
    v["_is_hgv"] = v["vehicle_type"].isin([20, 21, 98])
    v["_is_bus"] = v["vehicle_type"].isin([10, 11])
    v["_is_escooter"] = v["escooter_flag"].eq(1)
    v["_is_towing"] = v["towing_and_articulation"].isin(
        [1, 2, 3, 4, 5]
    )

    veh_agg = v.groupby("collision_index", as_index=False).agg(
        veh_count=("vehicle_reference", "count"),
        veh_has_cycle=("_is_cycle", "any"),
        veh_has_motorcycle=("_is_moto", "any"),
        veh_has_hgv=("_is_hgv", "any"),
        veh_has_bus=("_is_bus", "any"),
        veh_has_escooter=("_is_escooter", "any"),
        veh_has_towing=("_is_towing", "any"),
    )

    coll = coll.merge(
        veh_agg,
        on="collision_index",
        how="left",
    )

    # Fill missing vehicle aggregates.
    vehicle_features = [
        "veh_count",
        "veh_has_cycle",
        "veh_has_motorcycle",
        "veh_has_hgv",
        "veh_has_bus",
        "veh_has_escooter",
        "veh_has_towing",
    ]

    coll[vehicle_features] = coll[vehicle_features].fillna(0)

    # Remove identifier after merging.
    coll = coll.drop(columns=["collision_index"])

    # Remove rows with missing target.
    coll = coll[coll["severe"].notna()].copy()

    y = coll["severe"].astype("int8")

    # Remove target from features.
    X = coll.drop(columns=["severe"])

    X = X.reset_index(drop=True)
    y = y.reset_index(drop=True)

    return X, y


# ============================================================
# 5. Main
# ============================================================

def main():

    ARTIFACTS_DIR = ROOT / "artifacts"
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    # --------------------------------------------------------
    # Load decoded data
    # --------------------------------------------------------

    print("Loading decoded datasets...")

    collisions = pd.read_csv(
        ROOT / "data/decoded/collisions_decoded.csv",
        low_memory=False,
    )

    vehicles = pd.read_csv(
        ROOT / "data/decoded/vehicles_decoded.csv",
        low_memory=False,
    )

    X, y = build_X_y_from_decoded(collisions, vehicles)

    # --------------------------------------------------------
    # Select the same 31 features used in Optuna
    # --------------------------------------------------------

    missing_features = [
        c for c in FEATURE_COLUMNS if c not in X.columns
    ]

    if missing_features:
        raise ValueError(
            f"Missing features: {missing_features}"
        )

    X = X[["datetime"] + FEATURE_COLUMNS].copy()

    print(f"\nUsing {len(FEATURE_COLUMNS)} features:")

    for i, feature in enumerate(FEATURE_COLUMNS, 1):
        print(f"{i}. {feature}")

    # Save feature names.
    with open(
        ARTIFACTS_DIR / "all_features.json",
        "w",
        encoding="utf-8",
    ) as f:
        json.dump(FEATURE_COLUMNS, f, indent=4)

    # --------------------------------------------------------
    # Save best hyperparameters
    # --------------------------------------------------------

    params_info = {
        "best_trial": BEST_TRIAL,
        "best_mean_pr_auc": BEST_PR_AUC,
        "best_params": BEST_PARAMS,
    }

    params_path = ARTIFACTS_DIR / "best_xgboost_params.json"

    with open(params_path, "w", encoding="utf-8") as f:
        json.dump(params_info, f, indent=4)

    print(f"\nSaved hyperparameters to: {params_path}")

    # --------------------------------------------------------
    # Blocked-month CV
    # --------------------------------------------------------

    cv_mask = (
        pd.to_datetime(X["datetime"], errors="coerce")
        <= pd.Timestamp(DEFAULT_VAL_END)
    )

    X_cv = X.loc[cv_mask].reset_index(drop=True)
    y_cv = y.loc[cv_mask].reset_index(drop=True)

    folds = list(blocked_month_cv(X_cv, val_months=2))

    print(f"\nNumber of CV folds: {len(folds)}")
    print(f"Training/CV rows: {len(X_cv)}")

    # --------------------------------------------------------
    # Train using the fixed best hyperparameters
    # --------------------------------------------------------

    records = []
    oof_probs = np.full(len(X_cv), np.nan, dtype=float)

    print("\nUsing Optuna Trial 24 parameters:")

    for name, value in BEST_PARAMS.items():
        print(f"{name}: {value}")

    for fold, (train_idx, val_idx) in enumerate(folds, 1):

        X_tr_full = X_cv.iloc[train_idx]
        y_tr = y_cv.iloc[train_idx]

        X_val_full = X_cv.iloc[val_idx]
        y_val = y_cv.iloc[val_idx]

        # Remove datetime before preprocessing.
        X_tr = X_tr_full.drop(columns=["datetime"])
        X_val = X_val_full.drop(columns=["datetime"])

        pipeline = build_pipeline(X_tr)

        # Train.
        pipeline.fit(X_tr, y_tr)

        # Predict probabilities.
        val_probs = pipeline.predict_proba(X_val)[:, 1]
        oof_probs[val_idx] = val_probs

        # Ranking metrics.
        pr_auc = average_precision_score(y_val, val_probs)
        roc_auc = roc_auc_score(y_val, val_probs)

        # Select threshold maximizing F2.
        prec, rec, thresholds = precision_recall_curve(
            y_val,
            val_probs,
        )

        if len(thresholds) > 0:
            p = prec[:-1]
            r = rec[:-1]

            f2_scores = (
                5 * p * r
                / np.clip(4 * p + r, 1e-9, None)
            )

            best_threshold = float(
                thresholds[np.argmax(f2_scores)]
            )
        else:
            best_threshold = 0.5

        val_preds = (val_probs >= best_threshold).astype(int)

        # Store results.
        records.append({
            "fold": fold,
            "model": "XGBoost",
            "pr_auc": pr_auc,
            "roc_auc": roc_auc,
            "best_thresh": best_threshold,
            "precision": precision_score(
                y_val, val_preds, zero_division=0
            ),
            "recall": recall_score(
                y_val, val_preds, zero_division=0
            ),
            "f1": f1_score(
                y_val, val_preds, zero_division=0
            ),
            "accuracy": accuracy_score(y_val, val_preds),
            "n_train": len(X_tr),
            "n_val": len(X_val),
        })

        print(
            f"[Fold {fold}] "
            f"PR-AUC: {pr_auc:.4f} | "
            f"ROC-AUC: {roc_auc:.4f} | "
            f"F1: {records[-1]['f1']:.4f} | "
            f"Threshold: {best_threshold:.4f}"
        )

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    df = pd.DataFrame(records)

    print("\n" + "=" * 60)
    print("SUMMARY — XGBoost")
    print("=" * 60)

    print(df.round(4).to_string(index=False))

    print(f"\nMean PR-AUC: {df['pr_auc'].mean():.4f}")
    print(f"Mean ROC-AUC: {df['roc_auc'].mean():.4f}")
    print(f"Mean F1: {df['f1'].mean():.4f}")

    # Save fold results.
    results_path = ARTIFACTS_DIR / "xgboost_cv_results.csv"
    df.to_csv(results_path, index=False)

    # Save mean metrics.
    summary = {
        "mean_pr_auc": float(df["pr_auc"].mean()),
        "mean_roc_auc": float(df["roc_auc"].mean()),
        "mean_f1": float(df["f1"].mean()),
        "mean_precision": float(df["precision"].mean()),
        "mean_recall": float(df["recall"].mean()),
        "mean_accuracy": float(df["accuracy"].mean()),
    }

    summary_path = ARTIFACTS_DIR / "xgboost_cv_summary.json"

    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=4)

    print(f"\nSaved CV results to: {results_path}")
    print(f"Saved CV summary to: {summary_path}")

    # --------------------------------------------------------
    # Fit final pipeline and save deployment artifact
    # --------------------------------------------------------

    oof_valid = ~np.isnan(oof_probs)
    if oof_valid.any():
        prec, rec, thresholds = precision_recall_curve(
            y_cv.to_numpy()[oof_valid],
            oof_probs[oof_valid],
        )
        if len(thresholds) > 0:
            p = prec[:-1]
            r = rec[:-1]
            f2_scores = 5 * p * r / np.clip(4 * p + r, 1e-9, None)
            deploy_threshold = float(thresholds[np.argmax(f2_scores)])
        else:
            deploy_threshold = 0.5
    else:
        deploy_threshold = float(df["best_thresh"].mean())

    print(f"\nFitting final pipeline on {len(X_cv)} Jan–Oct rows...")
    X_fit = X_cv.drop(columns=["datetime"])
    final_pipeline = build_pipeline(X_fit)
    final_pipeline.fit(X_fit, y_cv)

    test_mask = ~cv_mask
    X_test_full = X.loc[test_mask].reset_index(drop=True)
    y_test = y.loc[test_mask].reset_index(drop=True)

    if len(X_test_full) > 0:
        X_test = X_test_full.drop(columns=["datetime"])
        test_probs = final_pipeline.predict_proba(X_test)[:, 1]
        test_preds = (test_probs >= deploy_threshold).astype(int)
        majority_accuracy = float((y_test == 0).mean())
        test_metrics = {
            "model": "XGBoost (Optuna Trial 24)",
            "threshold": deploy_threshold,
            "test_pr_auc": float(average_precision_score(y_test, test_probs)),
            "test_roc_auc": float(roc_auc_score(y_test, test_probs)),
            "test_precision": float(precision_score(y_test, test_preds, zero_division=0)),
            "test_recall": float(recall_score(y_test, test_preds, zero_division=0)),
            "test_f1": float(f1_score(y_test, test_preds, zero_division=0)),
            "test_accuracy": float(accuracy_score(y_test, test_preds)),
            "majority_accuracy": majority_accuracy,
        }
        print(
            f"Held-out Nov–Dec test | PR-AUC: {test_metrics['test_pr_auc']:.4f} | "
            f"ROC-AUC: {test_metrics['test_roc_auc']:.4f} | "
            f"Recall: {test_metrics['test_recall']:.4f} | "
            f"Precision: {test_metrics['test_precision']:.4f} | "
            f"Threshold: {deploy_threshold:.4f}"
        )
    else:
        test_probs = np.array([], dtype=float)
        test_metrics = {
            "model": "XGBoost (Optuna Trial 24)",
            "threshold": deploy_threshold,
        }

    artifact = {
        "model_name": "XGBoost (Optuna Trial 24)",
        "pipeline": final_pipeline,
        "feature_columns": FEATURE_COLUMNS,
        "threshold": deploy_threshold,
        "cv_metrics": summary,
        "test_metrics": test_metrics,
        "test_targets": y_test.to_numpy(),
        "test_probabilities": test_probs,
    }

    deployment_paths = [
        ROOT / "models" / "xgboost_severity_pipeline.joblib",
        ROOT / "src" / "07_deployment" / "artifacts" / "xgboost_model.joblib",
    ]
    for path in deployment_paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(artifact, path)
        print(f"Saved deployment artifact to: {path}")


if __name__ == "__main__":
    main()
