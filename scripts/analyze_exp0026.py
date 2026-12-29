"""EXP-0026 analysis (ADR-0027, design stage9_exp0024_0027 section EXP-0026). Per level: V validity (HA mean >= Bayes ceiling - 0.02),
HA - Ord2 clean accuracy (mean over 10 sets, bootstrap CI), one-sided Wilcoxon over sets, Holm over valid levels, power = share of sets with
one-sided seed-paired Wilcoxon p<0.05 (15 paired runs). MDE = smallest valid level passing Holm 0.05."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon
sys.path.insert(0, str(Path(__file__).parent))
from analyze_branch2 import holm, wil
ROOT = Path(__file__).resolve().parents[1]
X = next((ROOT / "experiments").glob("EXP-0026_*"))
CEIL = 1 - 0.02 * 2 / 3
V_THR = CEIL - 0.02
def runs(p): return {(r["seed"], r["fold"]): r for r in json.loads(Path(p).read_text())["runs"]}
def main() -> None:
    rng = np.random.default_rng(0)
    def ci(d): m = [rng.choice(d, len(d)).mean() for _ in range(10000)]; return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]
    levels = json.loads((ROOT / "data/processed/synth_b2v3/levels.json").read_text())
    rows, ps = {}, []
    for d, info in levels.items():
        if info == "unreachable":
            rows[d] = {"status": "unreachable"}; continue
        li = info["level"]; ha, od, un, pw = [], [], [], 0
        for k in range(10):
            rs = runs(X / f"runs/m{li}_{k}_m/results.json"); assert len(rs) == 15, (li, k)
            h = np.array([r["ha"]["clean"] for r in rs.values()]); o = np.array([r["ord2"]["clean"] for r in rs.values()])
            ha.append(h.mean()); od.append(o.mean()); un.append(np.mean([r["uniform"]["clean"] for r in rs.values()]))
            dd = h - o
            pw += int(np.any(dd != 0) and wilcoxon(dd, alternative="greater").pvalue < 0.05)
        ha, od, un = map(np.array, (ha, od, un)); diff = ha - od
        valid = bool(ha.mean() >= V_THR)
        rows[d] = {"status": "ok", "alpha": info["alpha"], "rms": info["rms_achieved"], "valid": valid, "ha_mean": float(ha.mean()), "ord2_mean": float(od.mean()),
                   "uniform_mean": float(un.mean()), "diff_mean": float(diff.mean()), "diff_ci95": ci(diff), "min_set_diff": float(diff.min()),
                   "p_one_sided": wil(diff), "power_sets": pw / 10}
        if valid: ps.append((d, wil(diff)))
    adj = holm(np.array([p for _, p in ps])) if ps else []
    for (d, _), a in zip(ps, adj): rows[d]["p_holm"] = float(a); rows[d]["detected"] = bool(a < 0.05 and rows[d]["diff_mean"] > 0)
    det = [float(d) for d, r in rows.items() if r.get("detected")]
    res = {"protocol": "ADR-0027", "levels": rows, "mde_rms": min(det) if det else None,
           "mde_note": "smallest valid level passing Holm 0.05" if det else "MDE > largest valid level in this design"}
    out = X / "summary/experiment_summary.json"; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
if __name__ == "__main__": main()
