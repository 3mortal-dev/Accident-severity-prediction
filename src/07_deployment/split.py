import pandas as pd

DEFAULT_TRAIN_END = "2025-08-31 23:59:59"
DEFAULT_VAL_END = "2025-10-31 23:59:59"


def split_by_date( X, y, train_end=DEFAULT_TRAIN_END, val_end=DEFAULT_VAL_END,):

    dt = pd.to_datetime(X["datetime"], errors="coerce")

    train_end = pd.Timestamp(train_end)
    val_end = pd.Timestamp(val_end)

    # Cuting filters based on the datetime column
    train_filter = dt <= train_end
    val_filter = (dt > train_end) & (dt <= val_end)
    test_filter = dt > val_end

    X_feat = X.drop(columns=["datetime"])

    splits = (
        (
            X_feat.loc[train_filter].reset_index(drop=True),
            y.loc[train_filter].reset_index(drop=True),
        ),
        (
            X_feat.loc[val_filter].reset_index(drop=True),
            y.loc[val_filter].reset_index(drop=True),
        ),
        (
            X_feat.loc[test_filter].reset_index(drop=True),
            y.loc[test_filter].reset_index(drop=True),
        ),
    )

    # Make sure there's no overlapping
    assert dt.loc[train_filter].max() < dt.loc[val_filter].min()
    assert dt.loc[val_filter].max() < dt.loc[test_filter].min()

    return splits
