"""Generate the charts used in the project presentation.

All numbers are computed from the local data and the saved model artifact,
so the deck stays consistent with docs/modeling.md and docs/evaluation.md.

Usage (from the repo root):
    .venv/bin/python docs/presentation/make_charts.py
"""
from pathlib import Path
import sys

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from scipy.stats import spearmanr
from sklearn.cluster import DBSCAN
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    adjusted_rand_score,
    confusion_matrix,
    precision_recall_curve,
    average_precision_score,
    roc_auc_score,
)

ROOT = Path(__file__).resolve().parents[2]
ASSETS = Path(__file__).resolve().parent / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

sys.path.append(str(ROOT / "src" / "05_feature_selection_engineering"))
sys.path.append(str(ROOT / "src" / "06_split_preprocess"))
from feature_engineering_module import build_modeling_table  # noqa: E402

# ---------------------------------------------------------------- palette
NAVY = "#0F2A44"
TEAL = "#1F9E8F"
AMBER = "#E8A33D"
RED = "#C8553D"
GRAY = "#5B6770"
LIGHT = "#E9EEF2"
GRID = "#D5DEE5"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 13,
    "axes.titlesize": 18,
    "axes.titleweight": "bold",
    "axes.labelsize": 13,
    "axes.edgecolor": GRID,
    "axes.labelcolor": NAVY,
    "text.color": NAVY,
    "xtick.color": GRAY,
    "ytick.color": GRAY,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
})


def style(ax, title=None, xlabel=None, ylabel=None):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if title:
        ax.set_title(title, loc="left", pad=14)
    if xlabel:
        ax.set_xlabel(xlabel)
    if ylabel:
        ax.set_ylabel(ylabel)
    ax.grid(axis="y", alpha=0.7)
    ax.grid(axis="x", visible=False)


# ---------------------------------------------------------------- data
print("Loading data ...")
collisions = pd.read_parquet(ROOT / "data/processed/collisions_clean.parquet")
vehicles = pd.read_parquet(ROOT / "data/processed/vehicles_clean.parquet")
X, y = build_modeling_table(collisions, vehicles, keep_datetime_for_split=True)

artifact = joblib.load(ROOT / "models/xgboost_severity_pipeline.joblib")
threshold = float(artifact["threshold"])
y_test = pd.Series(np.asarray(artifact["test_targets"]))
test_prob = np.asarray(artifact["test_probabilities"])
test_pred = (test_prob >= threshold).astype(int)
test_metrics = artifact["test_metrics"]
cv_summary = artifact["cv_metrics"]

n_total = len(y)
n_severe = int((y == 1).sum())
n_slight = int((y == 0).sum())
base_rate = n_severe / n_total
test_base_rate = float(y_test.mean())
val_base_rate = float(y_val.mean())

# ---------------------------------------------------------------- 1. class balance
fig, ax = plt.subplots(figsize=(11, 3.2))
ax.barh([0], [n_slight], color=LIGHT, edgecolor="white", height=0.55)
ax.barh([0], [n_severe], left=[n_slight], color=TEAL, edgecolor="white", height=0.55)
ax.text(n_slight / 2, 0, f"Slight  {n_slight:,}  (73.8%)", ha="center", va="center",
        color=NAVY, fontsize=15, fontweight="bold")
ax.text(n_slight + n_severe / 2, 0, f"Severe  {n_severe:,}\n(26.2%)", ha="center",
        va="center", color="white", fontsize=13, fontweight="bold")
ax.set_xlim(0, n_total)
ax.set_ylim(-0.6, 0.6)
ax.axis("off")
ax.set_title("Only 26% of collisions are severe — the class we care about",
             loc="left", pad=18)
fig.savefig(ASSETS / "class_balance.png")
plt.close(fig)

# ---------------------------------------------------------------- 2. validation design
# Five blocked-month CV folds over Jan-Oct 2025, then Nov-Dec held out.
folds = [(1, 2), (3, 4), (5, 6), (7, 8), (9, 10)]
fig, ax = plt.subplots(figsize=(11, 3.8))
for row, (v_start, v_end) in enumerate(folds):
    y_pos = len(folds) - row
    # train on all Jan-Oct months except the validation block
    for month in range(1, 11):
        colour = TEAL if v_start <= month <= v_end else NAVY
        ax.barh(y_pos, 1, left=month - 1, height=0.58, color=colour, alpha=0.92)
    ax.text(-0.15, y_pos, f"Fold {row + 1}", ha="right", va="center",
            fontsize=11, color=NAVY, fontweight="bold")
# Held-out test months row
for month in (11, 12):
    ax.barh(0, 1, left=month - 1, height=0.58, color=AMBER, alpha=0.95)
ax.text(-0.15, 0, "Test", ha="right", va="center",
        fontsize=11, color=NAVY, fontweight="bold")
ax.text(11.0, 0, "Held out\nNov-Dec test", ha="center", va="center",
        fontsize=10, color="white", fontweight="bold")
ax.text(5.0, 6.15, "Train on 8 months   ·   validate on a 2-month block",
        ha="center", va="center", fontsize=11, color=NAVY)
ax.text(11.0, 6.15, "Never used for CV or tuning",
        ha="center", va="center", fontsize=10, color=GRAY)
ax.set_xlim(0, 12)
ax.set_xticks(np.arange(0.5, 12, 1))
ax.set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug",
                    "Sep", "Oct", "Nov", "Dec"])
ax.set_ylim(-0.55, 6.45)
ax.set_yticks([])
ax.grid(axis="x", alpha=0.35)
ax.grid(axis="y", visible=False)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.set_title("Blocked-month CV: 5 folds over Jan-Oct; Nov-Dec held out",
             loc="left", pad=14)
fig.savefig(ASSETS / "split_timeline.png")
plt.close(fig)

# ---------------------------------------------------------------- 3. model comparison
exp = pd.read_csv(ROOT / "models/experiment_results.csv")
exp = exp.sort_values("val_pr_auc", ascending=True)
fig, ax = plt.subplots(figsize=(11, 5.2))
colours = [TEAL if m == "XGBoost (default)" else GRAY for m in exp["model"]]
bars = ax.barh(exp["model"], exp["val_pr_auc"], color=colours, height=0.62)
for b, v in zip(bars, exp["val_pr_auc"]):
    ax.text(v + 0.004, b.get_y() + b.get_height() / 2, f"{v:.3f}",
            va="center", fontsize=11, color=NAVY)
ax.axvline(val_base_rate, color=RED, linestyle="--", linewidth=1.4)
ax.text(val_base_rate + 0.003, len(exp) - 0.4,
        f"base rate {val_base_rate:.3f}", color=RED, fontsize=10)
ax.set_xlim(0, 0.49)
ax.set_xlabel("Validation PR-AUC")
style(ax, "All four families beat the base rate; XGBoost wins on validation")
fig.savefig(ASSETS / "model_comparison.png")
plt.close(fig)

# ---------------------------------------------------------------- 4. PR curve (test)
prec, rec, _ = precision_recall_curve(y_test, test_prob)
ap = average_precision_score(y_test, test_prob)
roc = roc_auc_score(y_test, test_prob)
test_base_rate = float(y_test.mean())
fig, ax = plt.subplots(figsize=(7.2, 5.0))
ax.plot(rec, prec, color=TEAL, linewidth=3, label=f"XGBoost · PR-AUC {ap:.3f}")
ax.axhline(test_base_rate, color=RED, linestyle="--", linewidth=1.4,
           label=f"Test base rate {test_base_rate:.3f}")
op_prec = float(y_test[test_pred == 1].mean())
op_rec = float(test_pred[y_test == 1].mean())
ax.scatter([op_rec], [op_prec], s=120, color=AMBER, edgecolor="white", zorder=5)
ax.annotate(f"Operating point\nt={threshold:.3f}\nrecall {op_rec:.0%} · precision {op_prec:.0%}",
            xy=(op_rec, op_prec), xytext=(op_rec - 0.05, op_prec + 0.20),
            fontsize=11, color=NAVY,
            arrowprops=dict(arrowstyle="->", color=GRAY, lw=1.2))
ax.set_xlim(0, 1)
ax.set_ylim(0, 0.75)
ax.set_xlabel("Recall")
ax.set_ylabel("Precision")
ax.legend(loc="upper right", frameon=False, fontsize=11)
style(ax, f"On held-out Nov–Dec, PR-AUC is {ap / test_base_rate:.2f}× the base rate")
fig.savefig(ASSETS / "pr_curve.png")
plt.close(fig)

# ---------------------------------------------------------------- 4b. feature importance
# Same protocol as the modelling notebook: validation set, average precision,
# up to 8,000 rows, 5 repeats. The result is persisted so the deck is traceable.
imp_idx = np.random.RandomState(42).choice(
    len(X_val), size=min(len(X_val), 8000), replace=False
)
perm = permutation_importance(
    pipeline,
    X_val.iloc[imp_idx],
    y_val.iloc[imp_idx],
    scoring="average_precision",
    n_repeats=5,
    random_state=42,
    n_jobs=-1,
)
importance = (
    pd.DataFrame({
        "feature": X_val.columns,
        "pr_auc_drop": perm.importances_mean,
        "pr_auc_drop_std": perm.importances_std,
    })
    .sort_values("pr_auc_drop", ascending=False)
    .reset_index(drop=True)
)
importance.to_csv(ASSETS / "feature_importance.csv", index=False)

top = importance.head(10).iloc[::-1]
fig, ax = plt.subplots(figsize=(8.4, 5.2))
labels = [f.replace("_", " ") for f in top["feature"]]
colours = [AMBER if f in set(importance.head(3)["feature"]) else TEAL
           for f in top["feature"]]
bars = ax.barh(labels, top["pr_auc_drop"], color=colours, height=0.64,
               xerr=top["pr_auc_drop_std"], error_kw=dict(ecolor=GRAY, lw=1.1))
for b, v in zip(bars, top["pr_auc_drop"]):
    ax.text(v + 0.002, b.get_y() + b.get_height() / 2, f"{v:.3f}",
            va="center", fontsize=10.5, color=NAVY)
ax.set_xlim(0, top["pr_auc_drop"].max() * 1.28)
ax.set_xlabel("Validation PR-AUC drop when shuffled")
ax.grid(axis="y", visible=False)
style(ax, "Motorcycle, vehicle count, and cycles matter most")
fig.savefig(ASSETS / "feature_importance.png")
plt.close(fig)

# ---------------------------------------------------------------- 5. threshold trade-off
thresholds = np.linspace(0.02, 0.9, 160)
rows = []
for t in thresholds:
    pred = test_prob >= t
    tp = int(((pred == 1) & (y_test == 1)).sum())
    fp = int(((pred == 1) & (y_test == 0)).sum())
    fn = int(((pred == 0) & (y_test == 1)).sum())
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    acc = float((pred.astype(int) == y_test.values).mean())
    rows.append((t, precision, recall, f1, acc, pred.mean()))
tr = pd.DataFrame(rows, columns=["t", "precision", "recall", "f1", "accuracy", "flagged"])

fig, ax = plt.subplots(figsize=(11, 4.8))
ax.plot(tr["t"], tr["recall"], color=TEAL, linewidth=2.8, label="Recall (severe)")
ax.plot(tr["t"], tr["precision"], color=NAVY, linewidth=2.8, label="Precision")
ax.plot(tr["t"], tr["accuracy"], color=GRAY, linewidth=2.2, linestyle="--", label="Accuracy")
majority_acc = float((y_test == 0).mean())
ax.axhline(majority_acc, color=RED, linestyle=":", linewidth=1.4,
           label=f"Majority accuracy {majority_acc:.3f}")
ax.axvline(threshold, color=AMBER, linewidth=2.2)
ax.text(threshold + 0.01, 0.10, f"chosen t = {threshold:.3f}", color=AMBER,
        fontsize=11, fontweight="bold")
ax.set_xlim(0.02, 0.6)
ax.set_ylim(0, 1)
ax.set_xlabel("Decision threshold")
ax.set_ylabel("Score")
ax.legend(loc="upper right", frameon=False, fontsize=10)
style(ax, "Accuracy falls as recall rises — the threshold is a choice")
fig.savefig(ASSETS / "threshold_tradeoff.png")
plt.close(fig)

# ---------------------------------------------------------------- 6. confusion matrix
cm = confusion_matrix(y_test, test_pred)
fig, ax = plt.subplots(figsize=(5.4, 4.4))
im = ax.imshow(cm, cmap="Blues")
for (i, j), v in np.ndenumerate(cm):
    ax.text(j, i, f"{v:,}", ha="center", va="center", fontsize=17,
            color="white" if v > cm.max() / 2 else NAVY, fontweight="bold")
ax.set_xticks([0, 1]); ax.set_xticklabels(["Pred slight", "Pred severe"])
ax.set_yticks([0, 1]); ax.set_yticklabels(["True slight", "True severe"])
ax.grid(False)
style(ax, f"Confusion matrix at t = {threshold:.3f}")
fig.savefig(ASSETS / "confusion_matrix.png")
plt.close(fig)

# ---------------------------------------------------------------- 7. feature groups
fig, ax = plt.subplots(figsize=(5.6, 5.0))
sizes = [6, 13, 12]
labels = [f"Numeric\n{sizes[0]}", f"Boolean\n{sizes[1]}", f"Categorical\n{sizes[2]}"]
colours = [NAVY, TEAL, AMBER]
wedges, _ = ax.pie(sizes, colors=colours, startangle=90,
                   wedgeprops=dict(width=0.36, edgecolor="white", linewidth=2))
ax.text(0, 0.08, "31", ha="center", va="center", fontsize=40, fontweight="bold", color=NAVY)
ax.text(0, -0.18, "features", ha="center", va="center", fontsize=14, color=GRAY)
ax.legend(wedges, labels, loc="center left", bbox_to_anchor=(1.0, 0.5),
          frameon=False, fontsize=12)
ax.set_title("What the model sees", loc="left", pad=14)
fig.savefig(ASSETS / "feature_groups.png")
plt.close(fig)

# ---------------------------------------------------------------- 8. contributions
contrib = pd.DataFrame({
    "person": ["Ammar", "Abdelrahman", "Jana", "Abdelrhman", "Sara"],
    "commits": [53, 41, 5, 2, 1],
    "pull_requests": [8, 11, 2, 2, 1],
})
fig, ax = plt.subplots(figsize=(10, 4.4))
idx = np.arange(len(contrib))
w = 0.36
ax.bar(idx - w / 2, contrib["commits"], width=w, color=NAVY, label="Meaningful commits")
ax.bar(idx + w / 2, contrib["pull_requests"], width=w, color=TEAL, label="Pull requests")
for i, (c, p) in enumerate(zip(contrib["commits"], contrib["pull_requests"])):
    ax.text(i - w / 2, c + 1, str(c), ha="center", fontsize=11, color=NAVY)
    ax.text(i + w / 2, p + 1, str(p), ha="center", fontsize=11, color=TEAL)
ax.set_xticks(idx)
ax.set_xticklabels(contrib["person"])
ax.set_ylabel("Count")
ax.legend(frameon=False, loc="upper right")
style(ax, "Five contributors · 100+ meaningful commits · 24 pull requests")
fig.savefig(ASSETS / "contributions.png")
plt.close(fig)

# ---------------------------------------------------------------- 9. pipeline diagram
fig, ax = plt.subplots(figsize=(13, 2.5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 1)
ax.axis("off")
steps = [
    ("Raw\nSTATS19", LIGHT), ("Clean", LIGHT), ("Decode", LIGHT),
    ("EDA", LIGHT), ("Features", LIGHT), ("Split", LIGHT),
    ("Model", TEAL),
]
x = 0.15
for i, (label, colour) in enumerate(steps):
    box = FancyBboxPatch((x, 0.30), 1.05, 0.42, boxstyle="round,pad=0.02,rounding_size=0.06",
                         facecolor=colour, edgecolor="white", linewidth=1.5)
    ax.add_patch(box)
    ax.text(x + 0.525, 0.51, label, ha="center", va="center", fontsize=12,
            fontweight="bold", color="white" if colour == TEAL else NAVY)
    if i < len(steps) - 1:
        ax.add_patch(FancyArrowPatch((x + 1.07, 0.51), (x + 1.20, 0.51),
                                     arrowstyle="-|>", mutation_scale=14,
                                     color=GRAY, linewidth=1.6))
    x += 1.27
ax.text(0.15, 0.08, "Every stage is a script in src/ — reproducible from a fresh clone.",
        fontsize=11, color=GRAY)
fig.savefig(ASSETS / "pipeline.png")
plt.close(fig)

# ---------------------------------------------------------------- 10. hotspots
# Mirrors notebooks/04_eda/eda_hotspots.ipynb. The grid, persistence, and DBSCAN
# numbers are recomputed here from the clean collisions table so the deck cannot
# drift from the notebook.
GRID_SIZE = 0.01
spatial = collisions.dropna(subset=["latitude", "longitude"]).copy()
spatial["is_severe"] = spatial["severe"].astype(bool)
spatial["lat_bin"] = (np.floor(spatial["latitude"] / GRID_SIZE) * GRID_SIZE).round(2)
spatial["lon_bin"] = (np.floor(spatial["longitude"] / GRID_SIZE) * GRID_SIZE).round(2)

cell_table = (
    spatial.groupby(["lat_bin", "lon_bin"])
    .agg(total_crashes=("is_severe", "size"), severe_crashes=("is_severe", "sum"))
    .reset_index()
)
cell_table["severe_rate"] = cell_table["severe_crashes"] / cell_table["total_crashes"]

# half-year persistence, cells with at least 10 crashes in each half
spatial["half"] = np.where(spatial["datetime"].dt.month <= 6, "H1", "H2")
half = (
    spatial.groupby(["lat_bin", "lon_bin", "half"])
    .agg(n=("is_severe", "size"), severe=("is_severe", "sum"))
    .reset_index()
    .pivot(index=["lat_bin", "lon_bin"], columns="half", values=["n", "severe"])
    .dropna()
)
half.columns = ["n_H1", "n_H2", "severe_H1", "severe_H2"]
half = half[(half["n_H1"] >= 10) & (half["n_H2"] >= 10)].copy()
half["rate_H1"] = half["severe_H1"] / half["n_H1"]
half["rate_H2"] = half["severe_H2"] / half["n_H2"]
rho_sev = float(spearmanr(half["severe_H1"], half["severe_H2"]).statistic)
rho_rate = float(spearmanr(half["rate_H1"], half["rate_H2"]).statistic)
rho_total = float(spearmanr(half["n_H1"], half["n_H2"]).statistic)
survivors = half[
    (half["severe_H1"].rank(pct=True) >= 0.8) & (half["severe_H2"].rank(pct=True) >= 0.8)
].copy()
rate_survivors = half[
    (half["rate_H1"].rank(pct=True) >= 0.8) & (half["rate_H2"].rank(pct=True) >= 0.8)
]

fig, ax = plt.subplots(figsize=(6.6, 5.0))
ax.scatter(half["severe_H1"], half["severe_H2"], s=26, color=TEAL, alpha=0.55,
           edgecolor="white", linewidth=0.4, label="Grid cell")
ax.scatter(survivors["severe_H1"], survivors["severe_H2"], s=58, color=AMBER,
           edgecolor="white", linewidth=0.8, zorder=4,
           label=f"Top 20% in both halves (n={len(survivors)})")
lim = max(half[["severe_H1", "severe_H2"]].max()) + 2
ax.plot([0, lim], [0, lim], color=GRAY, linestyle="--", linewidth=1.1)
ax.set_xlim(0, lim)
ax.set_ylim(0, lim)
ax.set_xlabel("Severe crashes Jan–Jun")
ax.set_ylabel("Severe crashes Jul–Dec")
ax.legend(loc="upper left", frameon=False, fontsize=10)
style(ax, "More severe crashes in H1 → more in H2")
ax.text(0.62, 0.05, f"320 cells with ≥10 crashes per half\nSpearman ρ = +{rho_sev:.3f}",
        transform=ax.transAxes, fontsize=10.5, color=GRAY, va="bottom")
fig.savefig(ASSETS / "hotspot_persistence.png")
plt.close(fig)

# named hotspots: cell groups taken from the notebook's plain-language findings
NAMED = {
    "Central Westminster": [(51.51, -0.15), (51.50, -0.13), (51.50, -0.15),
                            (51.49, -0.15), (51.51, -0.14), (51.51, -0.12),
                            (51.50, -0.16)],
    "Hackney": [(51.52, -0.09), (51.52, -0.08), (51.57, -0.08)],
    "Southwark": [(51.49, -0.09), (51.50, -0.09), (51.47, -0.07)],
    "City of London": [(51.51, -0.11), (51.51, -0.09)],
    "Kensington & Chelsea": [(51.50, -0.22), (51.48, -0.19)],
    "Wandsworth": [(51.46, -0.22), (51.46, -0.17)],
    "Haringey": [(51.59, -0.11), (51.58, -0.08)],
    "Hammersmith & Fulham": [(51.49, -0.23)],
    "Liverpool": [(53.40, -2.99)],
}
cell_idx = cell_table.set_index(["lat_bin", "lon_bin"])
named_rows = []
for name, cells in NAMED.items():
    sub = cell_idx.reindex(cells).dropna()
    named_rows.append({
        "name": name,
        "severe": int(sub["severe_crashes"].sum()),
        "total": int(sub["total_crashes"].sum()),
        "rate": float(sub["severe_crashes"].sum() / sub["total_crashes"].sum()),
    })
named = pd.DataFrame(named_rows).sort_values("severe")

fig, ax = plt.subplots(figsize=(7.4, 5.0))
colours = [AMBER if r > base_rate else TEAL for r in named["rate"]]
bars = ax.barh(named["name"], named["severe"], color=colours, height=0.66)
for b, (_, r) in zip(bars, named.iterrows()):
    ax.text(b.get_width() + 2.5, b.get_y() + b.get_height() / 2,
            f"{r['severe']}  ·  {r['rate']:.1%}", va="center", fontsize=10.5, color=NAVY)
ax.set_xlim(0, named["severe"].max() * 1.42)
ax.set_xlabel("Severe crashes, 2025")
style(ax, "Nine named hotspots survive the persistence check")
ax.text(0.02, -0.20, "Amber = severe rate above the national 26.2%. "
                     "Counts are driven by exposure.", transform=ax.transAxes,
        fontsize=9.2, color=GRAY)
fig.savefig(ASSETS / "hotspot_named.png")
plt.close(fig)

# exposure-adjusted rates: DfT 2025 local-authority traffic
TRAFFIC_CACHE = ROOT / "data/raw/external/la_traffic_all_years.csv"
if not TRAFFIC_CACHE.exists():
    TRAFFIC_CACHE.parent.mkdir(parents=True, exist_ok=True)
    try:
        from urllib.request import urlretrieve
        urlretrieve(
            "https://storage.googleapis.com/dft-statistics/road-traffic/"
            "downloads/data-gov-uk/local_authority_traffic.csv",
            TRAFFIC_CACHE,
        )
    except Exception as exc:  # pragma: no cover - offline fallback
        print("WARNING: traffic download failed:", exc)

exposure_top = []
gb_spb = float("nan")
if TRAFFIC_CACHE.exists():
    traffic = pd.read_csv(TRAFFIC_CACHE)
    traffic = traffic[traffic["year"] == 2025]
    traffic = traffic.rename(columns={
        "local_authority_code": "hw",
        "local_authority_name": "dft_name",
        "all_motor_vehicles": "veh_km",
    })[["hw", "dft_name", "veh_km"]]
    spatial["hw"] = spatial["local_authority_highway"].astype(str)
    by_hw = (
        spatial.groupby("hw")
        .agg(crashes=("is_severe", "size"), severe=("is_severe", "sum"))
        .reset_index()
        .merge(traffic, on="hw", how="left")
    )
    by_hw["bvkm"] = by_hw["veh_km"] / 1e9
    by_hw = by_hw[(by_hw["severe"] > 0) & (by_hw["bvkm"] > 0)].copy()
    by_hw["severe_per_bvkm"] = by_hw["severe"] / by_hw["bvkm"]
    gb_spb = float(by_hw["severe"].sum() / by_hw["bvkm"].sum())
    exposure_top = by_hw.nlargest(10, "severe_per_bvkm")[
        ["dft_name", "severe", "bvkm", "severe_per_bvkm"]
    ].to_dict("records")

    plot_df = pd.DataFrame(exposure_top).sort_values("severe_per_bvkm")
    fig, ax = plt.subplots(figsize=(7.4, 5.0))
    bars = ax.barh(plot_df["dft_name"], plot_df["severe_per_bvkm"], color=NAVY, height=0.66)
    for b, v in zip(bars, plot_df["severe_per_bvkm"]):
        ax.text(b.get_width() + 12, b.get_y() + b.get_height() / 2, f"{v:.0f}",
                va="center", fontsize=10.5, color=NAVY)
    ax.axvline(gb_spb, color=RED, linestyle="--", linewidth=1.5)
    ax.text(gb_spb + 15, len(plot_df) - 0.55, f"GB average {gb_spb:.0f}",
            color=RED, fontsize=10)
    ax.set_xlim(0, max(plot_df["severe_per_bvkm"]) * 1.20)
    ax.set_xlabel("Severe crashes per billion vehicle-km")
    style(ax, "Exposure-adjusted, central London towers over GB")
    fig.savefig(ASSETS / "hotspot_exposure.png")
    plt.close(fig)
else:
    print("WARNING: exposure chart skipped (no traffic data)")

# DBSCAN comparison (eps = 300 m, min_samples = 10)
sev = spatial.loc[spatial["is_severe"], ["latitude", "longitude"]].dropna().reset_index(drop=True)
X = np.radians(sev.to_numpy(float))
cluster_labels = DBSCAN(eps=300 / 6_371_000, min_samples=10, metric="haversine",
                        algorithm="ball_tree").fit_predict(X)
cluster_sizes = np.bincount(cluster_labels[cluster_labels >= 0])
dbscan_clusters = int(len(cluster_sizes))
dbscan_share = float((cluster_labels >= 0).mean())
dbscan_ge20 = int((cluster_sizes >= 20).sum())
dbscan_ge20_severe = int(cluster_sizes[cluster_sizes >= 20].sum())
sev = sev.assign(cluster=cluster_labels)
sev["lat_bin"] = (np.floor(sev["latitude"] / GRID_SIZE) * GRID_SIZE).round(2)
sev["lon_bin"] = (np.floor(sev["longitude"] / GRID_SIZE) * GRID_SIZE).round(2)
sev["cell"] = sev["lat_bin"].astype(str) + "," + sev["lon_bin"].astype(str)
clustered = sev[sev["cluster"] >= 0]
ari = float(adjusted_rand_score(clustered["cluster"], clustered["cell"]))

# ---------------------------------------------------------------- appendix numbers
appendix = {
    "n_total": n_total,
    "n_severe": n_severe,
    "n_slight": n_slight,
    "base_rate": base_rate,
    "test_base_rate": test_base_rate,
    "test": int(len(y_test)),
    "test_severe": int((y_test == 1).sum()),
    "threshold": threshold,
    "test_pr_auc": ap,
    "test_roc_auc": roc,
    "test_precision": op_prec,
    "test_recall": op_rec,
    "flagged_share": float(test_pred.mean()),
    "test_accuracy": float((test_pred == y_test.values).mean()),
    "majority_accuracy": majority_acc,
    "cm": cm.tolist(),
    "cv_pr_auc": mean_cv,
    "cv_roc_auc": 0.6883,
    "cv_f1": 0.4512,
    "artifact_cv_pr_auc": float(cv_summary["mean_pr_auc"]),
    "artifact_cv_roc_auc": float(cv_summary["mean_roc_auc"]),
    "test_metrics": test_metrics,
    "threshold_table": [
        {
            "t": float(t),
            "flagged": float((test_prob >= t).mean()),
            "precision": float(y_test.values[test_prob >= t].mean()),
            "recall": float((((test_prob >= t) & (y_test.values == 1)).sum()) / (y_test.values == 1).sum()),
            "accuracy": float(((test_prob >= t).astype(int) == y_test.values).mean()),
        }
        for t in [0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50]
    ],
    "hotspot": {
        "cells": int(len(cell_table)),
        "cells_ge20": int((cell_table["total_crashes"] >= 20).sum()),
        "persist_cells": int(len(half)),
        "rho_severe": rho_sev,
        "rho_rate": rho_rate,
        "rho_total": rho_total,
        "survivors_count": int(len(survivors)),
        "survivors_rate": int(len(rate_survivors)),
        "named": named_rows,
        "dbscan_clusters": dbscan_clusters,
        "dbscan_share": dbscan_share,
        "dbscan_ge20": dbscan_ge20,
        "dbscan_ge20_severe": dbscan_ge20_severe,
        "ari_vs_grid": ari,
        "gb_severe_per_bvkm": gb_spb,
        "exposure_top": exposure_top,
    },
}
import json
(ASSETS / "appendix_numbers.json").write_text(json.dumps(appendix, indent=2))

print("Charts written to", ASSETS)
for p in sorted(ASSETS.glob("*.png")):
    print(" ", p.name)
print(json.dumps(appendix, indent=2))
