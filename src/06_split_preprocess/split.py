import numpy as np
import pandas as pd

DEFAULT_TRAIN_END = "2025-08-31 23:59:59"
DEFAULT_VAL_END = "2025-10-31 23:59:59"


def time_series_cv_split(X, window_months=10, val_months=2, step_months=2,
                         datetime_col="datetime"):
    """
    Rolling (sliding-window) time-series cross-validation.

    Each fold uses a `window_months`-long window. The first
    (window_months - val_months) months are for training and the last
    `val_months` months are for validation, then the window slides forward
    by `step_months`.

    With window_months=10, val_months=2, step_months=2:
        Fold 1: months 1-8 train, months 9-10 validate
        Fold 2: months 3-10 train, months 11-12 validate
        Fold 3: months 5-12 train, months 13-14 validate
        ...
        Fold 10: months 21-28 train, months 29-30 validate

    Yields
    ------
    train_idx : np.ndarray
        Integer row positions for training.
    val_idx : np.ndarray
        Integer row positions for validation.
    """
    if datetime_col not in X.columns:
        raise ValueError(
            f"Column '{datetime_col}' not found in X. "
            f"Available columns: {list(X.columns)}"
        )

    if val_months >= window_months:
        raise ValueError(
            f"val_months ({val_months}) must be less than window_months "
            f"({window_months})."
        )

    dt = pd.to_datetime(X[datetime_col], errors="coerce")

    # Group rows by calendar month so a whole month stays in one fold
    month_starts = dt.dt.to_period("M").dt.start_time
    unique_months = np.sort(month_starts.unique())
    n_months = len(unique_months)

    train_months = window_months - val_months
    if n_months < window_months:
        raise ValueError(
            f"Data spans {n_months} distinct months, but one fold needs at least "
            f"{window_months} ({train_months} train + {val_months} val)."
        )

    n_folds = (n_months - window_months) // step_months + 1

    # Map each row to its position (0-based) in the sorted unique months
    month_to_pos = {m: i for i, m in enumerate(unique_months)}
    row_month_pos = month_starts.map(month_to_pos).to_numpy()

    for fold in range(n_folds):
        window_start_pos = fold * step_months
        window_end_pos = window_start_pos + window_months - 1      # inclusive
        train_end_pos = window_end_pos - val_months                # inclusive
        val_start_pos = train_end_pos + 1

        train_mask = (row_month_pos >= window_start_pos) & (row_month_pos <= train_end_pos)
        val_mask = (row_month_pos >= val_start_pos) & (row_month_pos <= window_end_pos)

        train_idx = np.flatnonzero(train_mask)
        val_idx = np.flatnonzero(val_mask)

        # Sanity checks: no empty sets, no overlap, no temporal leakage
        assert len(train_idx) > 0, f"Fold {fold + 1}: empty training set"
        assert len(val_idx) > 0, f"Fold {fold + 1}: empty validation set"
        assert not np.intersect1d(train_idx, val_idx).size, f"Fold {fold + 1}: train/val overlap"
        assert dt[train_mask].max() < dt[val_mask].min(), \
            f"Fold {fold + 1}: training data leaks into validation period"

        yield train_idx, val_idx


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


def blocked_month_cv(X, val_months=2, datetime_col="datetime"):
    """5 folds over the first 10 months: each fold validates on a different
    2-month block and trains on the other 8 months."""
    dt = pd.to_datetime(X[datetime_col], errors="coerce")
    months = dt.dt.to_period("M")
    unique = sorted(months.unique())
    if len(unique) != 10:
        raise ValueError(f"Expected 10 months, got {len(unique)}. "
                         "Filter out the test months first.")
    for i in range(0, len(unique), val_months):
        val_mask = months.isin(unique[i:i + val_months])
        yield np.flatnonzero(~val_mask), np.flatnonzero(val_mask)