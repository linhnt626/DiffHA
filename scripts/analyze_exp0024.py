"""EXP-0024 analysis (ADR-0027, design stage9_exp0024_0027 section EXP-0024). Per scaler (minmax, robust): TOST HA vs Ord2 (delta 0.5pt) at clean and
noise sigma=0.1, Holm over the 4 TOST tests; superiority HA>Ord2 (one-sided Wilcoxon, Holm over 4). Descriptive: HA-Uniform, HA-Gauss, CI, median |skewness|."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import skew
sys.path.insert(0, str(Path(__file__).parent))
from analyze_branch2 import holm, wil
ROOT = Path(__file__).resolve().parents[1]
E = ROOT / "experiments"; X = next(E.glob("EXP-0024_*"))
KEYS = ["b2_wdbc", "b2_diabetes", "b2_segment", "b2_page_blocks", "b2_waveform_5000", "b2_spambase",
        "b2_wall_robot_navigation", "b2_satimage", "b2_pendigits", "b2_magictelescope"]
DELTA = 0.005
def runs(p): return {(r["seed"], r["fold"]): r for r in json.loads(Path(p).read_text())["runs"]}
def mean(rs, mf, f): return float(np.mean([f(rs[i][mf]) for i in sorted(rs)]))
def tost(d, delta): return max(wil(d + delta), wil(delta - d))
def main() -> None:
    rng = np.random.default_rng(0)
    def ci(d): m = [rng.choice(d, len(d)).mean() for _ in range(10000)]; return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]
    A = {}  # A[scaler][variant][metric] -> array over datasets
    for sc in ("minmax", "robust"):
        A[sc] = {v: {"clean": [], "n01": []} for v in ("ha", "ord2", "uniform", "gauss")}
        for k in KEYS:
            rs = runs(X / f"runs/{k}_{sc}/results.json"); assert len(rs) == 15, (k, sc)
            for v in A[sc]:
                A[sc][v]["clean"].append(mean(rs, v, lambda x: x["clean"])); A[sc][v]["n01"].append(mean(rs, v, lambda x: x["noisy"]["0.1"]))
    A = {s: {v: {m: np.array(x) for m, x in d.items()} for v, d in a.items()} for s, a in A.items()}
    tests, sup = {}, {}
    for sc in A:
        for m in ("clean", "n01"):
            d = A[sc]["ha"][m] - A[sc]["ord2"][m]
            tests[f"{sc}|{m}"] = {"mean": float(d.mean()), "ci95": ci(d), "p_tost": tost(d, DELTA), "max_abs_d": float(np.abs(d).max())}
            sup[f"{sc}|{m}"] = {"p_one_sided_ha_gt_ord2": wil(d)}
    names = list(tests)
    for nm, a in zip(names, holm(np.array([tests[n]["p_tost"] for n in names]))): tests[nm]["p_tost_holm"] = float(a); tests[nm]["equivalent"] = bool(a < 0.05)
    for nm, a in zip(names, holm(np.array([sup[n]["p_one_sided_ha_gt_ord2"] for n in names]))): sup[nm]["p_holm"] = float(a); sup[nm]["ha_superior"] = bool(a < 0.05 and tests[nm]["mean"] > 0)
    desc = {sc: {"ha_minus_uniform": {m: [float((A[sc]["ha"][m] - A[sc]["uniform"][m]).mean()), ci(A[sc]["ha"][m] - A[sc]["uniform"][m])] for m in ("clean", "n01")},
                 "ha_minus_gauss": {m: [float((A[sc]["ha"][m] - A[sc]["gauss"][m]).mean()), ci(A[sc]["ha"][m] - A[sc]["gauss"][m])] for m in ("clean", "n01")},
                 "means": {v: {m: float(x.mean()) for m, x in d.items()} for v, d in A[sc]["ha"].items()} if False else {v: {m: float(x.mean()) for m, x in d.items()} for v, d in A[sc].items()}}
            for sc in A}
    skews = []
    for k in KEYS:
        X0 = pd.read_csv(ROOT / f"data/raw/{k}.csv").drop(columns="target").to_numpy(float)
        skews.append(float(np.median(np.abs(np.nan_to_num(skew(X0, axis=0))))))
    all_eq = all(t["equivalent"] for t in tests.values()); any_sup = any(s["ha_superior"] for s in sup.values())
    res = {"protocol": "ADR-0027", "tost_delta_pts": 0.5, "tost": tests, "superiority": sup, "desc": desc,
           "median_abs_skew_per_dataset": dict(zip(KEYS, skews)),
           "reading": "a_equivalent_all4" if all_eq else ("b_ha_superior_somewhere" if any_sup else "c_inconclusive")}
    out = X / "summary/experiment_summary.json"; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1)[:3500])
if __name__ == "__main__": main()
