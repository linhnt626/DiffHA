"""EXP-0023 analysis (ADR-0023, design stage9_exp0023 sections 1-2). V validity, C1/C2 one-sided Wilcoxon over 10 datasets, Holm over 2,
min effect 0.5pt. Descriptive: anchor RMS to truth, HA-Uniform, bootstrap CI."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from analyze_branch2 import holm, wil
from synth_b2_v2 import anchors as truth
ROOT = Path(__file__).resolve().parents[1]
X = next((ROOT / "experiments").glob("EXP-0023_*"))
CEIL = 1 - 0.02 * 2 / 3
V_THR, MIN_EFF = CEIL - 0.02, 0.005
def runs(p): return {(r["seed"], r["fold"]): r for r in json.loads(Path(p).read_text())["runs"]}
def mean(rs, mf): return float(np.mean([r[mf]["clean"] for r in rs.values()]))
def rms(a, b): return float(np.sqrt(((np.asarray(a) - np.asarray(b)) ** 2).mean()))
def main() -> None:
    rng = np.random.default_rng(0)
    def ci(d): m = [rng.choice(d, len(d)).mean() for _ in range(10000)]; return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]
    acc = {f: {m: [] for m in ("ha", "ord2", "uniform")} for f in ("ha", "ord2")}
    rec = {f: {"ha": [], "ord2": []} for f in ("ha", "ord2")}
    for fam in ("ha", "ord2"):
        for k in range(10):
            rs = runs(X / f"runs/c2_{fam}_{k}_c/results.json"); assert len(rs) == 15, (fam, k)
            for m in acc[fam]: acc[fam][m].append(mean(rs, m))
            for m in rec[fam]: rec[fam][m] += [rms(r[m]["anchors"][0], truth(fam)) for r in rs.values()]
    a = {f: {m: np.array(v) for m, v in acc[f].items()} for f in acc}
    c1 = a["ha"]["ha"] - a["ha"]["ord2"]; c2 = a["ord2"]["ord2"] - a["ord2"]["ha"]
    V = {"ha_true_right_family_mean": float(a["ha"]["ha"].mean()), "ord2_true_right_family_mean": float(a["ord2"]["ord2"].mean()), "threshold": V_THR, "bayes_ceiling": CEIL}
    V["ha_valid"] = V["ha_true_right_family_mean"] >= V_THR; V["ord2_valid"] = V["ord2_true_right_family_mean"] >= V_THR
    adj = holm(np.array([wil(c1), wil(c2)]))
    C = {}
    for name, d, p, valid in (("C1_ha_true", c1, adj[0], V["ha_valid"]), ("C2_ord2_true", c2, adj[1], V["ord2_valid"])):
        C[name] = {"mean": float(d.mean()), "ci95": ci(d), "p_one_sided": wil(d), "p_holm": float(p), "min_dataset_diff": float(d.min()),
                   "pass": bool(p < 0.05 and d.mean() >= MIN_EFF and valid)}
    desc = {"ha_minus_uniform_on_ha_true": ci(a["ha"]["ha"] - a["ha"]["uniform"]), "ha_minus_uniform_on_ord2_true": ci(a["ord2"]["ha"] - a["ord2"]["uniform"]),
            "acc_means": {f: {m: float(v.mean()) for m, v in a[f].items()} for f in a},
            "anchor_rms_med": {f: {m: float(np.median(v)) for m, v in rec[f].items()} for f in rec}}
    res = {"protocol": "ADR-0023", "V": V, "C": C, "desc": desc,
           "all_valid": bool(V["ha_valid"] and V["ord2_valid"]), "audit_sensitive": bool(C["C1_ha_true"]["pass"] and C["C2_ord2_true"]["pass"])}
    out = X / "summary/experiment_summary.json"; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
if __name__ == "__main__": main()
