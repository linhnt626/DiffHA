"""Split hierarchical conformal prediction (Lee 2023, eq. 6): subjects are the exchangeable unit."""
from __future__ import annotations

import numpy as np


def hcp_threshold(scores: np.ndarray, subjects: np.ndarray, alpha: float) -> float:
    """Weighted (1 - alpha) quantile; each calibration sample of subject k has weight 1/((K+1) N_k), mass 1/(K+1) at +inf."""
    ids, inv, counts = np.unique(subjects, return_inverse=True, return_counts=True)
    K = len(ids)
    w = 1.0 / ((K + 1) * counts[inv])
    order = np.argsort(scores)
    cum = np.cumsum(w[order])
    j = np.searchsorted(cum, 1 - alpha, side="left")
    return float(scores[order][j]) if j < len(scores) and cum[j] >= 1 - alpha - 1e-12 else float("inf")


def min_cal_subjects(alpha: float) -> int:
    return int(np.ceil(1 / alpha - 1))


def lac_sets(p: np.ndarray, T: float) -> np.ndarray:
    """y in C(x) iff 1 - p_y <= T. Boolean (n, C)."""
    return (1.0 - p) <= T


def cal_scores_lac(p: np.ndarray, y: np.ndarray) -> np.ndarray:
    return 1.0 - p[np.arange(len(y)), y]


def norm_sets(p: np.ndarray, F: np.ndarray, eta: float, T: float) -> np.ndarray:
    """Normalised score s = (1 - p_y) / (1 + eta F(x)); y in C(x) iff s <= T."""
    return ((1.0 - p) / (1.0 + eta * F)[:, None]) <= T


def cal_scores_norm(p: np.ndarray, y: np.ndarray, F: np.ndarray, eta: float) -> np.ndarray:
    return (1.0 - p[np.arange(len(y)), y]) / (1.0 + eta * F)


def subject_mean(values: np.ndarray, subjects: np.ndarray) -> float:
    """Average over subjects of the per-subject mean (weight 1/N_k per sample, as in the coverage guarantee)."""
    return float(np.mean([values[subjects == s].mean() for s in np.unique(subjects)]))
