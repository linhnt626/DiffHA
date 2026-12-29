"""EXP-0025 analysis (ADR-0027, design section EXP-0025). Noisy(0.1) accuracy of ha_gauss/ord2_gauss vs kappa (0.7,1.0,1.5 from EXP-0021 plus 2.0,2.5,3.0 here),
saturation rule |acc(3.0)-acc(2.0)|<=0.3pt and not monotone-rising at last two levels. kappa* chosen on VALIDATION accuracy; ha_gauss vs free gauss (EXP-0006..0015)
and vs ord2_gauss at kappa*, two-sided Wilcoxon, Holm 2."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from analyze_branch2 import holm
from scipy.stats import wilcoxon
ROOT = Path(__file__).resolve().parents[1]
E = ROOT / "experiments"; X = next(E.glob("EXP-0025_*")); X21 = next(E.glob("EXP-0021_*")); X19 = next(E.glob("EXP-0019_*"))
KEYS = ["b2_wdbc", "b2_diabetes", "b2_segment", "b2_page_blocks", "b2_waveform_5000", "b2_spambase",
        "b2_wall_robot_navigation", "b2_satimage", "b2_pendigits", "b2_magictelescope"]
KAP = [("0.7", X21, "k07"), ("1.0", X21, "k10"), ("1.5", X21, "k15"), ("2.0", X, "k20"), ("2.5", X, "k25"), ("3.0", X, "k30")]
def runs(p): return {(r["seed"], r["fold"]): r for r in json.loads(Path(p).read_text())["runs"]}
def mean(rs, mf, f): return float(np.mean([f(rs[i][mf]) for i in sorted(rs)]))
def w2(d): return 1.0 if np.allclose(d, 0) else float(wilcoxon(d, alternative="two-sided").pvalue)
def main() -> None:
    rng = np.random.default_rng(0)
    def ci(d): m = [rng.choice(d, len(d)).mean() for _ in range(10000)]; return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]
    M = {}
    for kv, base, tag in KAP:
        M[kv] = {mf: {"n01": [], "val": [], "clean": []} for mf in ("ha_gauss", "ord2_gauss")}
        for k in KEYS:
            rs = runs(base / f"runs/{k}_{tag}/results.json"); assert len(rs) == 15, (k, kv)
            for mf in M[kv]:
                M[kv][mf]["n01"].append(mean(rs, mf, lambda x: x["noisy"]["0.1"])); M[kv][mf]["val"].append(mean(rs, mf, lambda x: x["val"])); M[kv][mf]["clean"].append(mean(rs, mf, lambda x: x["clean"]))
    M = {k: {m: {x: np.array(v) for x, v in d.items()} for m, d in a.items()} for k, a in M.items()}
    curve = {kv: {mf: {x: float(M[kv][mf][x].mean()) for x in ("n01", "clean", "val")} for mf in M[kv]} for kv in M}
    n = {kv: curve[kv]["ha_gauss"]["n01"] for kv in M}
    last2_rising = n["2.0"] < n["2.5"] < n["3.0"]
    saturated = bool(abs(n["3.0"] - n["2.0"]) <= 0.003 and not last2_rising)
    kstar = max(M, key=lambda kv: curve[kv]["ha_gauss"]["val"])
    g = [mean(runs(next(iter(sorted(E.glob(f"EXP-00[01][0-9]_{k}/runs/*/results.json"))))), "gauss", lambda x: x["noisy"]["0.1"]) for k in KEYS]
    d1 = M[kstar]["ha_gauss"]["n01"] - np.array(g); d2 = M[kstar]["ha_gauss"]["n01"] - M[kstar]["ord2_gauss"]["n01"]
    adj = holm(np.array([w2(d1), w2(d2)]))
    res = {"protocol": "ADR-0027", "curve": curve, "saturation_rule": "abs(acc(3.0)-acc(2.0))<=0.3pt and not strictly rising at 2.0<2.5<3.0",
           "saturated": saturated, "last_two_levels_rising": bool(last2_rising), "kappa_star_by_validation": kstar,
           "ha_gauss_minus_gauss_n01": {"mean": float(d1.mean()), "ci95": ci(d1), "p_two_sided": w2(d1), "p_holm": float(adj[0])},
           "ha_gauss_minus_ord2_gauss_n01": {"mean": float(d2.mean()), "ci95": ci(d2), "p_two_sided": w2(d2), "p_holm": float(adj[1])}}
    out = X / "summary/experiment_summary.json"; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1)[:3500])
if __name__ == "__main__": main()
