"""EXP-0028 analysis (ADR-0029). Groups g0 N-Ord2, g1 d=0.005, g2 d=0.01, g3 N-Uniform: HA-Ord2 clean accuracy, one-sided Wilcoxon both directions,
Holm 4 (HA>Ord2), power, detection reading; plus oracle label-mismatch bound for all truth anchor sets (EXP-0026 levels + EXP-0028 groups)."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon
sys.path.insert(0, str(Path(__file__).parent))
from analyze_branch2 import holm, wil
ROOT = Path(__file__).resolve().parents[1]
X = next((ROOT / "experiments").glob("EXP-0028_*"))
CEIL = 1 - 0.02 * 2 / 3; V_THR = CEIL - 0.02
TABLE = np.array([0, 1, 2, 1, 0, 2, 1]); Z = np.linspace(-3, 3, 7)
def runs(p): return {(r["seed"], r["fold"]): r for r in json.loads(Path(p).read_text())["runs"]}
def mismatch_floor(v):
    """min over Ord2 (a,b) of P_{s~U(0,1)}[label(s;v) != label(s;Ord2(a,b))] (grid then refine)."""
    s = (np.arange(20000) + .5) / 20000
    lab = lambda an: TABLE[np.abs(s[:, None] - an[None]).argmin(1)]
    l0 = lab(np.asarray(v)); f = lambda a, b: float(np.mean(l0 != lab(1 / (1 + np.exp(-(a + b * Z))))))
    best = (2, 0, 0)
    for a in np.linspace(-1, 1, 41):
        for b in np.linspace(0.3, 3, 55):
            m = f(a, b); best = min(best, (m, a, b))
    m, a0, b0 = best
    for a in np.linspace(a0 - .05, a0 + .05, 21):
        for b in np.linspace(max(.05, b0 - .1), b0 + .1, 21): m = min(m, f(a, b))
    return float(m)
def main():
    rng = np.random.default_rng(0)
    def ci(d): m = [rng.choice(d, len(d)).mean() for _ in range(10000)]; return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]
    lv = json.loads((ROOT / "data/processed/synth_b2v4/levels.json").read_text())
    rows, pg, ph = {}, [], []
    for g in ("g0", "g1", "g2", "g3"):
        li = lv[g]["level"]; ha, od, un, pw, pwr = [], [], [], 0, 0
        for k in range(10):
            rs = runs(X / f"runs/v{li}_{k}_v/results.json"); assert len(rs) == 15, (g, k)
            h = np.array([r["ha"]["clean"] for r in rs.values()]); o = np.array([r["ord2"]["clean"] for r in rs.values()])
            ha.append(h.mean()); od.append(o.mean()); un.append(np.mean([r["uniform"]["clean"] for r in rs.values()])); dd = h - o
            pw += int(np.any(dd != 0) and wilcoxon(dd, alternative="greater").pvalue < 0.05)
            pwr += int(np.any(dd != 0) and wilcoxon(dd, alternative="less").pvalue < 0.05)
        ha, od, un = map(np.array, (ha, od, un)); diff = ha - od
        rows[g] = {"name": lv[g]["name"], "rms_to_ord2": lv[g]["min_rms_to_ord2"], "valid": bool(ha.mean() >= V_THR), "ha_mean": float(ha.mean()),
                   "ord2_mean": float(od.mean()), "uniform_mean": float(un.mean()), "diff_mean": float(diff.mean()), "diff_ci95": ci(diff),
                   "n_sets_ha_better": int((diff > 0).sum()), "p_ha_gt_ord2": wil(diff), "p_ord2_gt_ha": wil(-diff),
                   "power_ha_gt": pw / 10, "power_ord2_gt": pwr / 10, "oracle_mismatch": mismatch_floor(lv[g]["anchors"])}
        pg.append(rows[g]["p_ha_gt_ord2"])
    ad = holm(np.array(pg))
    for g, a in zip(("g0", "g1", "g2", "g3"), ad): rows[g]["p_holm_ha_gt"] = float(a)
    det = [g for g in ("g1", "g2") if rows[g]["valid"] and rows[g]["p_holm_ha_gt"] < 0.05 and rows[g]["diff_mean"] > 0]
    fp = [g for g in ("g0", "g3") if rows[g]["p_holm_ha_gt"] < 0.05 and rows[g]["diff_mean"] > 0]
    reading = ("MDE <= 0.005 RMS" if "g1" in det else "MDE in (0.005, 0.01]" if "g2" in det else "MDE in (0.01, 0.02]")
    old = json.loads((ROOT / "experiments/EXP-0026_b2_mde_curve/summary/experiment_summary.json").read_text())["levels"]
    orc = {}
    for d, r in old.items():
        orc[d] = {"observed_diff": r["diff_mean"], "oracle_mismatch": mismatch_floor(r["anchors"]) if "anchors" in r else None}
    v3 = json.loads((ROOT / "data/processed/synth_b2v3/levels.json").read_text())
    for d in orc: orc[d]["oracle_mismatch"] = mismatch_floor(v3[d]["anchors"])
    res = {"protocol": "ADR-0029", "groups": rows, "detected_groups": det, "false_positive_groups": fp, "reading": reading,
           "exp0026_oracle": orc, "note": "oracle_mismatch = min over Ord2 of label-mismatch mass, upper bound on achievable HA-Ord2 accuracy gap"}
    out = X / "summary/experiment_summary.json"; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
if __name__ == "__main__": main()
