"""EXP-0019 analysis (ADR-0015, design stage9_exp0019 mục 2): R1-R3, Wilcoxon one-sided over 10 datasets, Holm over R1-R3.
New variants ha_gauss/ord2_gauss from EXP-0019; ha/ord2/gauss from EXP-0006..0015 (paired by dataset, seed, fold)."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from analyze_branch2 import holm, wil, MARGIN

ROOT = Path(__file__).resolve().parents[1]
KEYS = ["b2_wdbc", "b2_diabetes", "b2_segment", "b2_page_blocks", "b2_waveform_5000", "b2_spambase",
        "b2_wall_robot_navigation", "b2_satimage", "b2_pendigits", "b2_magictelescope"]


def load_old(key):
    for p in sorted((ROOT / "experiments").glob("EXP-00[01][0-9]_" + key + "/runs/*/results.json")):
        return json.loads(p.read_text())["runs"]
    raise FileNotFoundError(key)


def main() -> None:
    per, paired_ok = {}, True
    for k in KEYS:
        new = json.loads((ROOT / "experiments/EXP-0019_b2_ha_gaussian/runs" / f"{k}_main/results.json").read_text())["runs"]
        old = load_old(k)
        key = lambda r: (r["seed"], r["fold"])
        nm, om = {key(r): r for r in new}, {key(r): r for r in old}
        assert set(nm) == set(om) and len(nm) == 15, (k, len(nm), len(om))
        paired_ok &= all(nm[i]["n_test"] == om[i]["n_test"] for i in nm)
        g = lambda mf, src, f: float(np.mean([f(src[i][mf]) for i in sorted(src)]))
        d = {}
        for mf, src in (("ha", om), ("ord2", om), ("gauss", om), ("ha_gauss", nm), ("ord2_gauss", nm)):
            d[mf] = {"clean": g(mf, src, lambda x: x["clean"]), "n01": g(mf, src, lambda x: x["noisy"]["0.1"]),
                     "n005": g(mf, src, lambda x: x["noisy"]["0.05"]), "n02": g(mf, src, lambda x: x["noisy"]["0.2"]),
                     "crossings": g(mf, src, lambda x: x["crossings"]),
                     "top_rule_stable": g(mf, src, lambda x: x["top_rule_stable_s0.1"])}
        per[k] = d
    ds = KEYS
    A = lambda mf, f: np.array([per[x][mf][f] for x in ds])
    r1 = A("ha_gauss", "n01") - A("ha", "n01")
    r2n, r2c = A("ha_gauss", "n01") - A("ord2_gauss", "n01"), A("ha_gauss", "clean") - A("ord2_gauss", "clean")
    p1 = wil(r1)
    p2n, p2c = wil(r2n), wil(r2c)
    p2 = min(1.0, 2 * min(p2n, p2c))
    r3 = A("ha_gauss", "n01") - A("gauss", "n01")
    p3 = wil(r3 + MARGIN)
    adj = holm(np.array([p1, p2, p3]))
    guard = A("ha_gauss", "clean") - A("ha", "clean")
    res = {"protocol": "ADR-0015", "n_datasets": len(ds), "paired_n_test_ok": bool(paired_ok),
           "R1": {"mean_diff_noisy01_hagauss_minus_ha": float(r1.mean()), "p": p1, "p_holm": float(adj[0]), "pass": bool(adj[0] < .05)},
           "R2": {"mean_diff_noisy01": float(r2n.mean()), "p_noisy": p2n, "mean_diff_clean": float(r2c.mean()), "p_clean": p2c,
                  "p": p2, "p_holm": float(adj[1]), "pass": bool(adj[1] < .05)},
           "R3": {"mean_diff_noisy01_hagauss_minus_gauss": float(r3.mean()), "margin": MARGIN, "p": p3, "p_holm": float(adj[2]),
                  "pass": bool(adj[2] < .05)},
           "guard_clean_hagauss_minus_ha": {"mean": float(guard.mean()), "p_noninferior": wil(guard + MARGIN)},
           "mean_clean": {m: float(A(m, "clean").mean()) for m in ("ha", "ord2", "gauss", "ha_gauss", "ord2_gauss")},
           "mean_noisy01": {m: float(A(m, "n01").mean()) for m in ("ha", "ord2", "gauss", "ha_gauss", "ord2_gauss")},
           "mean_noisy005": {m: float(A(m, "n005").mean()) for m in ("ha", "ord2", "gauss", "ha_gauss", "ord2_gauss")},
           "mean_noisy02": {m: float(A(m, "n02").mean()) for m in ("ha", "ord2", "gauss", "ha_gauss", "ord2_gauss")},
           "mean_crossings": {m: float(A(m, "crossings").mean()) for m in ("ha", "ord2", "gauss", "ha_gauss", "ord2_gauss")},
           "mean_top_rule_stable": {m: float(A(m, "top_rule_stable").mean()) for m in ("ha", "ord2", "gauss", "ha_gauss", "ord2_gauss")},
           "per_dataset": per}
    out = ROOT / "experiments/EXP-0019_b2_ha_gaussian/summary/experiment_summary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=2))
    print(json.dumps({k: v for k, v in res.items() if k != "per_dataset"}, indent=1))


if __name__ == "__main__":
    main()
