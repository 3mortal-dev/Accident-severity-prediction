"""
models_for_kaggle — Self-contained model scripts for Kaggle hyperparameter tuning.

Each file trains and evaluates one model using blocked-month
cross-validation (5 folds over first 10 months, validating on a
different 2-month block each fold).

All files load data from decoded CSVs in data/decoded/ (NOT parquet):
    data/decoded/collisions_decoded.csv
    data/decoded/vehicles_decoded.csv

Every file explicitly drops columns from the decoded datasets before building
X and y (IDs, target leakage, post-crash columns, raw strings, historic
duplicates, redundant geography, and all *_label copies). The dropped column
list is visible at the top of each file as COLLISIONS_DROP.

The comparison baselines (01-03 and 05) select the TOP_10_FEATURES defined in
src/05_feature_selection_engineering/feature_engineering_module.py:

    1. speed_limit            6. veh_has_hgv
    2. light_conditions       7. veh_has_motorcycle
    3. road_surface_conditions  8. urban_or_rural_area
    4. weather_conditions     9. is_rush_hour
    5. junction_detail        10. is_night

04_xgboost.py is the final model: it uses the Optuna Trial 24 hyperparameters
and all 31 selected report-time features (artifacts/all_features.json), selects
the threshold by F2 on out-of-fold predictions, refits on Jan-Oct, evaluates
Nov-Dec once, and exports the deployment artifact.

Files:
    01_dummy_baseline.py    - No-skill benchmark (always predicts class prior)
    02_logistic_regression.py - Linear model for baseline comparison
    03_random_forest.py     - Ensemble of decision trees
    04_xgboost.py           - Final Optuna-tuned gradient boosting model
    05_lightgbm.py          - Fast gradient boosting alternative

Run any file separately:
    python src/models_for_kaggle/04_xgboost.py
"""
