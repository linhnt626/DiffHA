"""M2 analysis (ADR-0009): per-dataset means over 15 runs, Wilcoxon one-sided over 10 datasets, Holm over Q1-Q3."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.stats import wilcoxon

MARGIN = 0.015


def holm(p):
    order = np.argsort(p)
    adj, run = np.empty(len(p)), 0.0
    for rank, i in enumerate(order):
        run = max(run, (len(p) - rank) * p[i])
        adj[i] = min(1.0, run)
    return adj


def wil(d):
    d = np.asarray(d, float)
    if np.allclose(d, 0):
        return 1.0
    return float(wilcoxon(d, alternative="greater", zero_method="wilcox").pvalue)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=Path, nargs="+", required=True, help="results.json files, one per dataset")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    per = {}
    for f in a.runs:
        r = json.loads(f.read_text())
        rows = r["runs"]
        g = lambda mf, k: float(np.mean([x[mf][k] for x in rows if mf in x and k in x[mf]]))
        n = lambda mf, s: float(np.mean([x[mf]["noisy"][s] for x in rows]))
        d = {"n_runs": len(rows)}
        for mf in ("ha", "ord2", "gauss", "uniform", "ordfull"):
            d[mf] = {"clean": g(mf, "clean"), "macro_f1": g(mf, "macro_f1"), "noisy": {s: n(mf, s) for s in ("0.05", "0.1", "0.2")},
                     "rules_used": g(mf, "rules_used"), "mean_rule_length": g(mf, "mean_rule_length"),
                     "top_rule_stable": g(mf, "top_rule_stable_s0.1"), "crossings": g(mf, "crossings")}
        for mf in ("mlp", "xgb", "ebm"):
            if any(mf in x for x in rows):
                d[mf] = {"clean": g(mf, "clean"), "macro_f1": g(mf, "macro_f1")}
        per[r["dataset"]] = d
    ds = sorted(per)
    drop = lambda mf, k: np.array([per[x][mf]["clean"] - per[x][mf]["noisy"][k] for x in ds])
    cl = lambda mf: np.array([per[x][mf]["clean"] for x in ds])
    no = lambda mf, k: np.array([per[x][mf]["noisy"][k] for x in ds])
    q1 = cl("ha") - cl("gauss")
    p1 = wil(q1 + MARGIN)
    q2a, q2b = cl("ha") - cl("ord2"), drop("ord2", "0.1") - drop("ha", "0.1")
    p2a, p2b = wil(q2a), wil(q2b)
    p2 = min(1.0, 2 * min(p2a, p2b))
    q3 = drop("gauss", "0.1") - drop("ha", "0.1")
    p3 = wil(q3)
    adj = holm(np.array([p1, p2, p3]))
    res = {"datasets": ds, "n_datasets": len(ds),
           "Q1": {"mean_diff_ha_minus_gauss": float(q1.mean()), "margin": MARGIN, "p": p1, "p_holm": float(adj[0]), "pass": bool(adj[0] < 0.05)},
           "Q2": {"mean_diff_acc_ha_minus_ord2": float(q2a.mean()), "p_acc": p2a,
                  "mean_drop_ord2_minus_drop_ha_s0.1": float(q2b.mean()), "p_noise": p2b, "p": p2, "p_holm": float(adj[1]),
                  "pass": bool(adj[1] < 0.05)},
           "Q3": {"mean_drop_gauss_minus_drop_ha_s0.1": float(q3.mean()), "p": p3, "p_holm": float(adj[2]), "pass": bool(adj[2] < 0.05),
                  "mean_noisy_acc_s0.1": {mf: float(no(mf, "0.1").mean()) for mf in ("ha", "ord2", "gauss")},
                  "absolute_ok": bool(no("ha", "0.1").mean() >= no("gauss", "0.1").mean())},
           "M2_decision": "Go" if (adj[0] < 0.05 and adj[1] < 0.05) else "Kill",
           "mean_clean": {mf: float(cl(mf).mean()) for mf in ("ha", "ord2", "gauss", "uniform", "ordfull")},
           "mean_crossings_gauss": float(np.mean([per[x]["gauss"]["crossings"] for x in ds])),
           "per_dataset": per}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(res, indent=2))
    print(json.dumps({k: v for k, v in res.items() if k != "per_dataset"}, indent=1))


if __name__ == "__main__":
    main()
