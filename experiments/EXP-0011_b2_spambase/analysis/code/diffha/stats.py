"""Tests of the stage 9 design: paired bootstrap over images, McNemar, seed-level t test, Holm."""
from __future__ import annotations

import numpy as np
from scipy import stats as sps


def paired_bootstrap(a: np.ndarray, b: np.ndarray, margin: float = 0.0, n: int = 10000, seed: int = 0) -> dict:
    """a, b: per-image scores (already averaged over seeds). H0: mean(a - b) <= -margin.

    p is the one-sided bootstrap share of resampled differences at or below -margin.
    """
    d = np.asarray(a, np.float64) - np.asarray(b, np.float64)
    rng = np.random.default_rng(seed)
    means = np.empty(n)
    for i in range(0, n, 1000):
        idx = rng.integers(0, len(d), (min(1000, n - i), len(d)))
        means[i : i + len(idx)] = d[idx].mean(1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    p = (np.sum(means <= -margin) + 1) / (n + 1)
    return {"diff": float(d.mean()), "ci95": [float(lo), float(hi)], "p": float(p)}


def mcnemar(a: np.ndarray, b: np.ndarray) -> float:
    """Exact two-sided McNemar test on per-image correctness."""
    n10 = int(np.sum(a & ~b))
    n01 = int(np.sum(~a & b))
    return 1.0 if n10 + n01 == 0 else float(sps.binomtest(n10, n10 + n01, 0.5).pvalue)


def relative_reduction_test(ours: np.ndarray, base: np.ndarray) -> dict:
    """Seed-paired leakage values (lower is better); one-sided t test on base - ours."""
    ours = np.maximum(np.asarray(ours, np.float64), 0.0)  # excess below ground truth counts as none
    base = np.asarray(base, np.float64)
    d = base - ours
    t = sps.ttest_1samp(d, 0.0, alternative="greater")
    ci = sps.ttest_1samp(d, 0.0).confidence_interval()
    return {"reduction": float(d.mean() / np.mean(base)), "ci95": [float(ci.low), float(ci.high)],
            "p": float(t.pvalue)}


def holm(pvalues: dict[str, float]) -> dict[str, float]:
    """Holm step-down adjusted p-values."""
    order = sorted(pvalues, key=pvalues.get)
    out, running = {}, 0.0
    for i, key in enumerate(order):
        running = max(running, min(1.0, (len(order) - i) * pvalues[key]))
        out[key] = running
    return out
