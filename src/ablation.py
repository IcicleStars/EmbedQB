# src/ablation.py
# Runs feature ablation (LOFO), threshold sensitivity sweep, and LaTeX-ready
# baseline tables for the EmbedQB ACM sigconf final report.

import argparse
import csv
import glob
import os
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import lfilter
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from ml_model import DEFAULT_DATASET, FEATURE_COLUMNS, load_dataset

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TRIALS_DIR = os.path.join(BASE_DIR, "../data/trials")
FIG_DIR = os.path.join(BASE_DIR, "../figures")
os.makedirs(FIG_DIR, exist_ok=True)


def get_cv(y):
    _, counts = np.unique(y, return_counts=True)
    n_splits = min(5, int(np.min(counts)))
    if n_splits < 2:
        raise ValueError("Need at least 2 samples per class for cross-validation.")
    return StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42), n_splits


def run_baseline_table(X, y):
    """Prints a LaTeX-ready comparison table of Accuracy and Macro-F1."""
    cv, n_splits = get_cv(y)
    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
        "RBF SVM": SVC(kernel="rbf", class_weight="balanced", random_state=42),
        "Random Forest (EmbedQB)": RandomForestClassifier(
            n_estimators=100, max_depth=8, random_state=42, class_weight="balanced"
        ),
    }

    print(f"\n=== {n_splits}-Fold Stratified CV Baseline Table (LaTeX Rows) ===")
    for name, clf in models.items():
        pipe = Pipeline([("scaler", StandardScaler()), ("clf", clf)])
        acc = cross_val_score(pipe, X, y, cv=cv, scoring="accuracy") * 100
        f1 = cross_val_score(pipe, X, y, cv=cv, scoring="f1_macro") * 100
        print(f"{name:25s} & {acc.mean():.1f} $\\pm$ {acc.std():.1f} & {f1.mean():.1f} $\\pm$ {f1.std():.1f} \\\\")


def run_feature_ablation(X, y):
    """Computes RF feature importances and Leave-One-Feature-Out (LOFO) CV accuracy."""
    cv, n_splits = get_cv(y)
    rf = RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42, class_weight="balanced")

    # Full model baseline
    full_pipe = Pipeline([("scaler", StandardScaler()), ("clf", rf)])
    full_acc = cross_val_score(full_pipe, X, y, cv=cv, scoring="accuracy").mean() * 100

    # Fit once on all data to inspect Gini importances
    full_pipe.fit(X, y)
    importances = full_pipe.named_steps["clf"].feature_importances_ * 100

    print(f"\n=== Feature Ablation (Full {n_splits}-Fold CV: {full_acc:.2f}%) ===")
    lofo_drops = []
    for idx, col in enumerate(FEATURE_COLUMNS):
        X_sub = np.delete(X, idx, axis=1)
        sub_acc = cross_val_score(full_pipe, X_sub, y, cv=cv, scoring="accuracy").mean() * 100
        drop = full_acc - sub_acc
        lofo_drops.append(drop)
        print(f"  Drop {col:28s} -> Acc: {sub_acc:6.2f}% (Delta: {-drop:+.2f}%) | Importance: {importances[idx]:5.1f}%")

    # Plot Leave-One-Feature-Out (LOFO) Accuracy Drop
    lofo_drops = np.array(lofo_drops)
    order = np.argsort(lofo_drops)
    plt.figure(figsize=(8, 4.5))
    plt.barh([FEATURE_COLUMNS[i] for i in order], lofo_drops[order], color="#1B365D", alpha=0.9)
    plt.axvline(0, color="black", linewidth=0.8)
    plt.xlabel("5-Fold CV Accuracy Drop When Removed (Percentage Points)")
    plt.title("EmbedQB Leave-One-Feature-Out (LOFO) Ablation")
    plt.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    out_path = os.path.join(FIG_DIR, "feature_ablation.png")
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Saved {out_path}")


def run_threshold_sweep(trials_dir=TRIALS_DIR):
    """Sweeps energy threshold tau across archived data/trials/*.csv waveforms."""
    trial_files = sorted(glob.glob(os.path.join(trials_dir, "*.csv")))
    if not trial_files:
        print(f"\n[Skipped Threshold Sweep] No archived trial CSVs found in {trials_dir}.")
        return

    y_true = []
    peak_energies = []
    for path in trial_files:
        with open(path, mode="r", newline="") as f:
            rows = list(csv.DictReader(f))
        if not rows:
            continue
        label = rows[0]["label"].strip().lower()
        y_true.append(0 if label == "idle" else 1)
        peak_energies.append(max(float(r["energy"]) for r in rows))

    thresholds = np.arange(10, 55, 5)
    precs, recs, f1s = [], [], []
    print("\n=== Threshold Sensitivity Sweep (data/trials/) ===")
    for tau in thresholds:
        y_pred = [1 if e > tau else 0 for e in peak_energies]
        p = precision_score(y_true, y_pred, zero_division=0) * 100
        r = recall_score(y_true, y_pred, zero_division=0) * 100
        f = f1_score(y_true, y_pred, zero_division=0) * 100
        precs.append(p)
        recs.append(r)
        f1s.append(f)
        print(f"  tau = {tau:2d} -> Prec: {p:5.1f}% | Rec: {r:5.1f}% | F1: {f:5.1f}%")

    plt.figure(figsize=(8, 4.5))
    plt.plot(thresholds, precs, marker="o", label="Precision")
    plt.plot(thresholds, recs, marker="s", label="Recall")
    plt.plot(thresholds, f1s, marker="^", linewidth=2, label="F1-Score")
    plt.axvline(25.0, color="red", linestyle="--", alpha=0.7, label="Selected Threshold (25.0)")
    plt.xlabel("Energy Threshold (tau)")
    plt.ylabel("Score (%)")
    plt.title("On-Device Event Detection Sensitivity vs. Energy Threshold")
    plt.ylim(0, 105)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    out_path = os.path.join(FIG_DIR, "threshold_sweep.png")
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Saved {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="EmbedQB Ablation & Benchmark Suite")
    parser.add_argument("--dataset", default=DEFAULT_DATASET, help="Path to labeled dataset.csv")
    parser.add_argument("--trials-dir", default=TRIALS_DIR, help="Path to archived trial CSVs")
    args = parser.parse_args()

    X, y, _ = load_dataset(args.dataset)
    run_baseline_table(X, y)
    run_feature_ablation(X, y)
    run_threshold_sweep(args.trials_dir)