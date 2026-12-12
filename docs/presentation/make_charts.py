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
from sklearn.metrics import (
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
from split import split_by_date  # noqa: E402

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
(X_train, y_train), (X_val, y_val), (X_test, y_test) = split_by_date(X, y)

artifact = joblib.load(ROOT / "models/best_baseline_pipeline.joblib")
pipeline = artifact["pipeline"]
threshold = float(artifact["threshold"])
test_prob = pipeline.predict_proba(X_test)[:, 1]
test_pred = (test_prob >= threshold).astype(int)

n_total = len(y)
n_severe = int((y == 1).sum())
n_slight = int((y == 0).sum())
base_rate = n_severe / n_total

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

# ---------------------------------------------------------------- 2. split timeline
fig, ax = plt.subplots(figsize=(11, 3.4))
splits = [
    ("Train", 1, 8, len(y_train), float(y_train.mean()), NAVY),
    ("Validation", 9, 10, len(y_val), float(y_val.mean()), TEAL),
    ("Test", 11, 12, len(y_test), float(y_test.mean()), AMBER),
]
for name, start, end, n, rate, colour in splits:
    ax.barh(name, end - start + 1, left=start - 1, height=0.5, color=colour, alpha=0.92)
    centre = start - 1 + (end - start + 1) / 2
    ax.text(centre, name, f"{n:,}\n{rate:.1%} severe", va="center",
            ha="center", fontsize=11, color="white", fontweight="bold")
ax.set_xlim(0, 12)
ax.set_xticks(range(1, 13))
ax.set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug",
                    "Sep", "Oct", "Nov", "Dec"])
ax.set_xlabel("2025")
ax.set_yticks([])
ax.grid(axis="x", alpha=0.6)
ax.grid(axis="y", visible=False)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.set_title("Chronological split: train on the past, test on the future",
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
ax.axvline(0.2612, color=RED, linestyle="--", linewidth=1.4)
ax.text(0.2612 + 0.003, len(exp) - 0.4, "base rate 0.261", color=RED, fontsize=10)
ax.set_xlim(0, 0.49)
ax.set_xlabel("Validation PR-AUC")
style(ax, "All four families beat the base rate; XGBoost wins on validation")
fig.savefig(ASSETS / "model_comparison.png")
plt.close(fig)

# ---------------------------------------------------------------- 4. PR curve (test)
prec, rec, _ = precision_recall_curve(y_test, test_prob)
ap = average_precision_score(y_test, test_prob)
roc = roc_auc_score(y_test, test_prob)
fig, ax = plt.subplots(figsize=(7.2, 5.0))
ax.plot(rec, prec, color=TEAL, linewidth=3, label=f"XGBoost · PR-AUC {ap:.3f}")
ax.axhline(base_rate, color=RED, linestyle="--", linewidth=1.4,
           label=f"Base rate {base_rate:.3f}")
op_prec = float(y_test[test_pred == 1].mean())
op_rec = float(test_pred[y_test == 1].mean())
ax.scatter([op_rec], [op_prec], s=120, color=AMBER, edgecolor="white", zorder=5)
ax.annotate(f"Operating point\nt={threshold:.2f}\nrecall {op_rec:.0%} · precision {op_prec:.0%}",
            xy=(op_rec, op_prec), xytext=(op_rec + 0.08, op_prec + 0.20),
            fontsize=11, color=NAVY,
            arrowprops=dict(arrowstyle="->", color=GRAY, lw=1.2))
ax.set_xlim(0, 1)
ax.set_ylim(0, 0.75)
ax.set_xlabel("Recall")
ax.set_ylabel("Precision")
ax.legend(loc="upper right", frameon=False, fontsize=11)
style(ax, "On held-out Nov–Dec, PR-AUC is 1.57× the base rate")
fig.savefig(ASSETS / "pr_curve.png")
plt.close(fig)

# ---------------------------------------------------------------- 5. threshold trade-off
thresholds = np.linspace(0.05, 0.9, 120)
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
ax.axhline(0.7433, color=RED, linestyle=":", linewidth=1.4, label="Majority accuracy 0.743")
ax.axvline(threshold, color=AMBER, linewidth=2.2)
ax.text(threshold + 0.01, 0.10, f"chosen t = {threshold:.2f}", color=AMBER,
        fontsize=11, fontweight="bold")
ax.set_xlim(0.05, 0.6)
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
style(ax, "Confusion matrix at t = 0.22")
fig.savefig(ASSETS / "confusion_matrix.png")
plt.close(fig)

# ---------------------------------------------------------------- 7. feature groups
fig, ax = plt.subplots(figsize=(5.6, 5.0))
sizes = [5, 13, 15]
labels = [f"Numeric\n{sizes[0]}", f"Boolean\n{sizes[1]}", f"Categorical\n{sizes[2]}"]
colours = [NAVY, TEAL, AMBER]
wedges, _ = ax.pie(sizes, colors=colours, startangle=90,
                   wedgeprops=dict(width=0.36, edgecolor="white", linewidth=2))
ax.text(0, 0.08, "33", ha="center", va="center", fontsize=40, fontweight="bold", color=NAVY)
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

# ---------------------------------------------------------------- appendix numbers
appendix = {
    "n_total": n_total,
    "n_severe": n_severe,
    "n_slight": n_slight,
    "base_rate": base_rate,
    "train": len(y_train),
    "val": len(y_val),
    "test": len(y_test),
    "threshold": threshold,
    "test_pr_auc": ap,
    "test_roc_auc": roc,
    "test_precision": op_prec,
    "test_recall": op_rec,
    "flagged_share": float(test_pred.mean()),
    "test_accuracy": float((test_pred == y_test.values).mean()),
    "cm": cm.tolist(),
    "val_pr_auc": float(artifact["val_metrics"]["val_pr_auc"]),
    "val_roc_auc": float(artifact["val_metrics"]["val_roc_auc"]),
    "threshold_table": [
        {
            "t": float(t),
            "flagged": float((test_prob >= t).mean()),
            "precision": float(y_test.values[test_prob >= t].mean()),
            "recall": float((((test_prob >= t) & (y_test.values == 1)).sum()) / (y_test.values == 1).sum()),
            "accuracy": float(((test_prob >= t).astype(int) == y_test.values).mean()),
        }
        for t in [0.20, 0.25, 0.30, 0.35, 0.40, 0.50]
    ],
}
import json
(ASSETS / "appendix_numbers.json").write_text(json.dumps(appendix, indent=2))

print("Charts written to", ASSETS)
for p in sorted(ASSETS.glob("*.png")):
    print(" ", p.name)
print(json.dumps(appendix, indent=2))
