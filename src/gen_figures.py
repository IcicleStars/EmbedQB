import os
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import freqz, butter
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from ml_model import DEFAULT_DATASET, load_dataset

FIG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../figures")
os.makedirs(FIG_DIR, exist_ok=True)
FS = 416.0


def plot_filter_response():
    """Plots |H(e^jw)| for your exact src.ino Butterworth LPF vs. EWMA vs. High-Pass."""
    # Exact coefficients from src/src.ino (fs = 416 Hz, fc = 12 Hz)
    b_bw = [0.00726416, 0.01452832, 0.00726416]
    a_bw = [1.0, -1.74484287, 0.77389952]

    # Proposal baseline: EWMA (alpha = 0.5) -> y[n] = 0.5*x[n] + 0.5*y[n-1]
    b_ewma, a_ewma = [0.5], [1.0, -0.5]

    # High-pass baseline (fc = 12 Hz) for contrast
    b_hp, a_hp = butter(2, 12.0 / (FS / 2.0), btype="high")

    w_bw, h_bw = freqz(b_bw, a_bw, worN=2048, fs=FS)
    w_ew, h_ew = freqz(b_ewma, a_ewma, worN=2048, fs=FS)
    w_hp, h_hp = freqz(b_hp, a_hp, worN=2048, fs=FS)

    plt.figure(figsize=(9, 4.5))
    plt.plot(w_bw, 20 * np.log10(np.maximum(np.abs(h_bw), 1e-6)), label="2nd-Order Butterworth LPF (fc=12 Hz)", linewidth=2)
    plt.plot(w_ew, 20 * np.log10(np.maximum(np.abs(h_ew), 1e-6)), label="EWMA Baseline (alpha=0.5)", linestyle="--", linewidth=1.8)
    plt.plot(w_hp, 20 * np.log10(np.maximum(np.abs(h_hp), 1e-6)), label="2nd-Order Butterworth HPF (fc=12 Hz)", linestyle=":", linewidth=1.5)
    plt.axvline(12.0, color="red", linestyle="--", alpha=0.6, label="Cutoff (12 Hz)")
    plt.title("Digital Filter Frequency Response |H(e^jω)| (fs = 416 Hz, Nyquist = 208 Hz)")
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Magnitude (dB)")
    plt.ylim(-60, 5)
    plt.xlim(0, 100)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "filter_frequency_response.png"), dpi=300)
    plt.close()


def plot_pca_feature_space(X, y):
    """Projects the 6 extracted throw features into 2D PCA space to show class separability."""
    X_scaled = StandardScaler().fit_transform(X)
    pca = PCA(n_components=2, random_state=42)
    X_2d = pca.fit_transform(X_scaled)

    plt.figure(figsize=(7, 5))
    for label in np.unique(y):
        mask = y == label
        plt.scatter(X_2d[mask, 0], X_2d[mask, 1], label=label, alpha=0.8, edgecolors="k", s=60)

    var = pca.explained_variance_ratio_ * 100
    plt.title("2D PCA Feature Space Separability (6 Throw Features)")
    plt.xlabel(f"PC1 ({var[0]:.1f}% variance)")
    plt.ylabel(f"PC2 ({var[1]:.1f}% variance)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "pca_feature_space.png"), dpi=300)
    plt.close()


def plot_classifier_comparison(X, y):
    """Compares 5-fold Stratified CV accuracy across ML baselines (RF vs. SVM vs. LogReg)."""
    _, counts = np.unique(y, return_counts=True)
    n_splits = min(5, int(np.min(counts)))
    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)

    models = {
        "Random Forest\n(EmbedQB)": RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42, class_weight="balanced"),
        "RBF SVM\n(Baseline)": SVC(kernel="rbf", class_weight="balanced", random_state=42),
        "Logistic Reg.\n(Linear Baseline)": LogisticRegression(max_iter=1000, class_weight="balanced"),
    }

    names, means, stds = [], [], []
    for name, clf in models.items():
        pipe = Pipeline([("scaler", StandardScaler()), ("clf", clf)])
        scores = cross_val_score(pipe, X, y, cv=cv, scoring="accuracy") * 100
        names.append(name)
        means.append(scores.mean())
        stds.append(scores.std())

    plt.figure(figsize=(7, 4.5))
    bars = plt.bar(names, means, yerr=stds, capsize=6, color=["#1B365D", "#6E473B", "#2E7D32"], alpha=0.9)
    for bar, m in zip(bars, means):
        plt.text(bar.get_x() + bar.get_width() / 2, m + 1.5, f"{m:.1f}%", ha="center", fontweight="bold")
    plt.ylim(0, 110)
    plt.ylabel(f"{n_splits}-Fold Stratified CV Accuracy (%)")
    plt.title("Classifier Baseline Comparison on Extracted Features")
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "classifier_comparison.png"), dpi=300)
    plt.close()


if __name__ == "__main__":
    plot_filter_response()
    X, y, _ = load_dataset(DEFAULT_DATASET)
    plot_pca_feature_space(X, y)
    plot_classifier_comparison(X, y)
    print("Saved filter_frequency_response.png, pca_feature_space.png, and classifier_comparison.png to figures/")