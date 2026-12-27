"""EXP-0021 analysis (ADR-0019, design stage9_exp0021 mục 2): N(k) non-inferiority ha_gauss vs ha (margin 1.5pt, one-sided),
S(k) ha_gauss vs ord2_gauss (two-sided, min of noisy/clean), Wilcoxon over 10 datasets, Holm over 6. Also asserts pendigits k=0.7 == EXP-0020."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from analyze_branch2 import holm, wil, MARGIN
ROOT = Path(__file__).resolve().parents[1]
E = ROOT / "experiments"
X = next(E.glob("EXP-0021_*"))
KEYS = ["b2_wdbc", "b2_diabetes", "b2_segment", "b2_page_blocks", "b2_waveform_5000", "b2_spambase",
        "b2_wall_robot_navigation", "b2_satimage", "b2_pendigits", "b2_magictelescope"]
KAPPAS = [("0.7", "k07"), ("1.0", "k10"), ("1.5", "k15")]
def runs(p): return {(r["seed"], r["fold"]): r for r in json.loads(Path(p).read_text())["runs"]}
def old_runs(key):
    return runs(next(iter(sorted((E).glob("EXP-00[01][0-9]_" + key + "/runs/*/results.json")))))
def mean(rs, mf, f): return float(np.mean([f(rs[i][mf]) for i in sorted(rs)]))
def main() -> None:
    per = {k: {} for k in KEYS}
    for k in KEYS:
        old = old_runs(k)
        per[k]["ref"] = {mf: {"clean": mean(old, mf, lambda x: x["clean"]), "n01": mean(old, mf, lambda x: x["noisy"]["0.1"])} for mf in ("ha", "ord2", "gauss")}
        k5 = runs(E / f"EXP-0019_b2_ha_gaussian/runs/{k}_main/results.json")
        per[k]["0.5"] = {mf: {"clean": mean(k5, mf, lambda x: x["clean"]), "n01": mean(k5, mf, lambda x: x["noisy"]["0.1"])} for mf in ("ha_gauss", "ord2_gauss")}
        for kv, tag in KAPPAS:
            rs = runs(X / f"runs/{k}_{tag}/results.json")
            assert set(rs) == set(old) and len(rs) == 15, (k, kv)
            assert all(rs[i]["n_test"] == old[i]["n_test"] for i in rs), (k, kv)
            per[k][kv] = {mf: {"clean": mean(rs, mf, lambda x: x["clean"]), "n01": mean(rs, mf, lambda x: x["noisy"]["0.1"]),
                               "crossings": mean(rs, mf, lambda x: x["crossings"])} for mf in ("ha_gauss", "ord2_gauss")}
    # reproducibility check: pendigits k=0.7 vs EXP-0020 (exact)
    a = runs(X / "runs/b2_pendigits_k07/results.json"); b = runs(E / "EXP-0020_b2_kappa_sensitivity/runs/b2_pendigits_k07/results.json")
    repro = max(abs(a[i][m]["noisy"]["0.1"] - b[i][m]["noisy"]["0.1"]) for i in a for m in ("ha_gauss", "ord2_gauss"))
    assert repro < 1e-9, f"pendigits k=0.7 not reproducible: {repro}"
    A = lambda kv, mf, f: np.array([per[k][kv][mf][f] for k in KEYS])
    H = lambda mf, f: np.array([per[k]["ref"][mf][f] for k in KEYS])
    tests, ps = [], []
    for kv, _ in KAPPAS:
        d = A(kv, "ha_gauss", "n01") - H("ha", "n01")
        tests.append(("N", kv, float(d.mean()))); ps.append(wil(d + MARGIN))
    for kv, _ in KAPPAS:
        dn = A(kv, "ha_gauss", "n01") - A(kv, "ord2_gauss", "n01"); dc = A(kv, "ha_gauss", "clean") - A(kv, "ord2_gauss", "clean")
        pn, pc = wil(dn), wil(dc)
        tests.append(("S", kv, float(dn.mean()))); ps.append(min(1.0, 2 * min(pn, pc)))
    adj = holm(np.array(ps))
    res = {"protocol": "ADR-0019", "repro_pendigits_k07_maxabs": repro, "n_datasets": len(KEYS), "margin": MARGIN,
           "tests": [{"id": f"{t}({kv})", "mean_diff_noisy01": m, "p": p, "p_holm": float(h), "pass": bool(h < .05)} for (t, kv, m), p, h in zip(tests, ps, adj)],
           "mean_noisy01": {kv: {mf: float(A(kv, mf, "n01").mean()) for mf in ("ha_gauss", "ord2_gauss")} for kv in ("0.5", "0.7", "1.0", "1.5")} |
                           {"ref": {mf: float(H(mf, "n01").mean()) for mf in ("ha", "ord2", "gauss")}},
           "mean_clean": {kv: {mf: float(A(kv, mf, "clean").mean()) for mf in ("ha_gauss", "ord2_gauss")} for kv in ("0.5", "0.7", "1.0", "1.5")} |
                         {"ref": {mf: float(H(mf, "clean").mean()) for mf in ("ha", "ord2", "gauss")}},
           "guard_clean_hagauss_minus_ha": {kv: float((A(kv, "ha_gauss", "clean") - H("ha", "clean")).mean()) for kv, _ in KAPPAS},
           "mean_crossings": {kv: {mf: float(A(kv, mf, "crossings").mean()) for mf in ("ha_gauss", "ord2_gauss")} for kv, _ in KAPPAS},
           "per_dataset": per}
    out = X / "summary/experiment_summary.json"; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "per_dataset"}, indent=1))
if __name__ == "__main__":
    main()
