"""EXP-0022 analysis (ADR-0021, design stage9_exp0022 sections 1-2).
A: learned-anchor diagnostics (descriptive, preset thresholds). B: TOST HA vs Ord2 (delta 0.5pt) on frozen EXP-0006..0015.
C: synthetic positive control. Holm over B1, B2, C1, C2."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
import torch
from scipy.optimize import minimize
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from analyze_branch2 import holm, wil
from diffha.algebra import sqm_positions
ROOT = Path(__file__).resolve().parents[1]
E = ROOT / "experiments"
X = next(E.glob("EXP-0022_*"))
KEYS = ["b2_wdbc", "b2_diabetes", "b2_segment", "b2_page_blocks", "b2_waveform_5000", "b2_spambase",
        "b2_wall_robot_navigation", "b2_satimage", "b2_pendigits", "b2_magictelescope"]
DELTA, DELTA_SENS, EPS = 0.005, 0.01, 0.05
Z = np.linspace(-3.0, 3.0, 7)
def runs(p): return {(r["seed"], r["fold"]): r for r in json.loads(Path(p).read_text())["runs"]}
def ord2_pos(a, s): return 1.0 / (1.0 + np.exp(-(a + s * Z)))
def ha_pos(th, al):
    return sqm_positions(torch.as_tensor(th, dtype=torch.float64), torch.as_tensor(al, dtype=torch.float64)).numpy()
HA_INIT, ORD_INIT, UNI = ha_pos(0.5, 0.5), ord2_pos(0.0, 0.65), (np.arange(7) + 0.5) / 7
def rms(a, b): return np.sqrt(((a - b) ** 2).mean(-1))
# grids for representability
_AG, _SG = np.meshgrid(np.linspace(-5, 5, 201), np.linspace(0.02, 3.0, 150), indexing="ij")
ORD_GRID = ord2_pos(_AG.reshape(-1, 1), _SG.reshape(-1, 1))
_TG, _LG = np.meshgrid(np.linspace(EPS, 1 - EPS, 91), np.linspace(EPS, 1 - EPS, 91), indexing="ij")
HA_GRID = ha_pos(_TG.reshape(-1), _LG.reshape(-1))
def best_fit(v, grid, f, lo, hi, p0s):
    d = np.sqrt(((v[:, None, :] - grid[None]) ** 2).mean(-1)); idx = d.argmin(1); out = d.min(1).copy()
    for i in range(len(v)):
        r = minimize(lambda p: rms(v[i], f(*np.clip(p, lo, hi))), p0s[idx[i]], method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-7, "maxiter": 200})
        out[i] = min(out[i], r.fun)
    return out
_P_ORD, _P_HA = np.stack([_AG.reshape(-1), _SG.reshape(-1)], 1), np.stack([_TG.reshape(-1), _LG.reshape(-1)], 1)
def e_ha_to_ord2(v): return best_fit(v, ORD_GRID, ord2_pos, [-5, 0.02], [5, 3.0], _P_ORD)
def e_ord2_to_ha(v): return best_fit(v, HA_GRID, ha_pos, [EPS, EPS], [1 - EPS, 1 - EPS], _P_HA)
def old_runs(key): return runs(next(iter(sorted(E.glob(f"EXP-00[01][0-9]_{key}/runs/*/results.json")))))
def mean(rs, mf, f): return float(np.mean([f(rs[i][mf]) for i in sorted(rs)]))
def tost(d, delta):
    return max(wil(d + delta), wil(delta - d))
def main() -> None:
    # ---- Part A
    A = {}
    for k in KEYS:
        rs = runs(X / f"runs/{k}_a/results.json"); assert len(rs) == 15, k
        A[k] = {}
        for mf, init in (("ha", HA_INIT), ("ord2", ORD_INIT)):
            V = np.array([a for r in rs.values() for a in r[mf]["anchors"]])
            A[k][mf] = {"n_feat_runs": len(V), "disp_med": float(np.median(np.abs(V - init).max(1))),
                        "uni_rms_med": float(np.median(rms(V, UNI))),
                        "cross": float(((V[:, 1:] <= V[:, :-1]).any(1)).mean())}
            A[k][mf]["rep_med"] = float(np.median((e_ha_to_ord2 if mf == "ha" else e_ord2_to_ha)(V)))
    # A4 analytic sup over HA grid (coarse)
    g = np.linspace(EPS, 1 - EPS, 19); TT, LL = np.meshgrid(g, g, indexing="ij")
    e4 = e_ha_to_ord2(ha_pos(TT.reshape(-1), LL.reshape(-1)))
    # ---- Part B
    B = {}
    cl, no, un_cl, un_no = [], [], [], []
    for k in KEYS:
        o = old_runs(k)
        cl.append(mean(o, "ha", lambda x: x["clean"]) - mean(o, "ord2", lambda x: x["clean"]))
        no.append(mean(o, "ha", lambda x: x["noisy"]["0.1"]) - mean(o, "ord2", lambda x: x["noisy"]["0.1"]))
        un_cl.append(mean(o, "ha", lambda x: x["clean"]) - mean(o, "uniform", lambda x: x["clean"]))
        un_no.append(mean(o, "ha", lambda x: x["noisy"]["0.1"]) - mean(o, "uniform", lambda x: x["noisy"]["0.1"]))
    cl, no, un_cl, un_no = map(np.array, (cl, no, un_cl, un_no))
    rng = np.random.default_rng(0)
    def ci(d): m = [rng.choice(d, len(d)).mean() for _ in range(10000)]; return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]
    B = {"B1_clean": {"mean": float(cl.mean()), "ci95": ci(cl), "p_tost": tost(cl, DELTA), "p_tost_delta1": tost(cl, DELTA_SENS), "max_abs_d": float(np.abs(cl).max())},
         "B2_noisy01": {"mean": float(no.mean()), "ci95": ci(no), "p_tost": tost(no, DELTA), "p_tost_delta1": tost(no, DELTA_SENS), "max_abs_d": float(np.abs(no).max())},
         "desc_HA_minus_Uniform": {"clean_mean": float(un_cl.mean()), "clean_ci95": ci(un_cl), "noisy01_mean": float(un_no.mean()), "noisy01_ci95": ci(un_no)},
         "per_dataset_clean": dict(zip(KEYS, map(float, cl))), "per_dataset_noisy01": dict(zip(KEYS, map(float, no)))}
    # ---- Part C
    c1d, c2d = [], []
    for sd in range(10):
        for fam, lst, sgn in (("ha", c1d, 1), ("ord2", c2d, -1)):
            rs = runs(X / f"runs/c_{fam}_{sd}_c/results.json"); assert len(rs) == 15, (fam, sd)
            lst.append(sgn * (mean(rs, "ha", lambda x: x["clean"]) - mean(rs, "ord2", lambda x: x["clean"])))
    c1d, c2d = np.array(c1d), np.array(c2d)  # C1: HA - Ord2 on HA-true; C2: Ord2 - HA on Ord2-true
    from synth_b2 import anchors as true_anchors
    rec, accs = {}, {}
    for fam in ("ha", "ord2"):
        ra, rb, aa, ab = [], [], [], []
        for sd in range(10):
            rs = runs(X / f"runs/c_{fam}_{sd}_c/results.json")
            ra += [float(rms(np.array(r["ha"]["anchors"][0]), true_anchors(fam))) for r in rs.values()]
            rb += [float(rms(np.array(r["ord2"]["anchors"][0]), true_anchors(fam))) for r in rs.values()]
            aa.append(mean(rs, "ha", lambda x: x["clean"])); ab.append(mean(rs, "ord2", lambda x: x["clean"]))
        rec[fam] = {"anchor_rms_to_truth_ha_med": float(np.median(ra)), "anchor_rms_to_truth_ord2_med": float(np.median(rb)),
                    "acc_ha": float(np.mean(aa)), "acc_ord2": float(np.mean(ab))}
    C = {"C1_ha_true": {"mean": float(c1d.mean()), "p": wil(c1d)}, "C2_ord2_true": {"mean": float(c2d.mean()), "p": wil(c2d)},
         "recovery": rec, "bayes_ceiling": 0.95 + 0.05 / 3,
         "truth_gap_ha_to_ord2_family": float(e_ha_to_ord2(true_anchors("ha")[None])[0]), "truth_gap_ord2_to_ha_family": float(e_ord2_to_ha(true_anchors("ord2")[None])[0])}
    # ---- Holm over B1, B2, C1, C2
    ps = np.array([B["B1_clean"]["p_tost"], B["B2_noisy01"]["p_tost"], C["C1_ha_true"]["p"], C["C2_ord2_true"]["p"]])
    adj = holm(ps)
    for key, a in zip((B["B1_clean"], B["B2_noisy01"], C["C1_ha_true"], C["C2_ord2_true"]), adj):
        key["p_holm"] = float(a); key["pass"] = bool(a < 0.05)
    sensitive = bool(C["C1_ha_true"]["pass"] and C["C2_ord2_true"]["pass"] and C["C1_ha_true"]["mean"] >= 0.02 and C["C2_ord2_true"]["mean"] >= 0.02)
    med = lambda mf, f: float(np.median([A[k][mf][f] for k in KEYS]))
    summ = {"disp_med_ha": med("ha", "disp_med"), "disp_med_ord2": med("ord2", "disp_med"),
            "uni_rms_med_ha": med("ha", "uni_rms_med"), "uni_rms_med_ord2": med("ord2", "uni_rms_med"),
            "rep_ha_to_ord2_med": med("ha", "rep_med"), "rep_ord2_to_ha_med": med("ord2", "rep_med"),
            "analytic_ha_to_ord2_sup": float(e4.max()), "analytic_ha_to_ord2_median": float(np.median(e4)),
            "thr_disp": 0.03, "thr_rep": 0.02}
    summ["layer_barely_learns"] = bool(summ["disp_med_ha"] < 0.03)
    summ["ord2_approximates_ha"] = bool(summ["rep_ha_to_ord2_med"] < 0.02)
    res = {"protocol": "ADR-0021", "delta": DELTA, "A_summary": summ, "B": B, "C": C, "audit_sensitive": sensitive, "A_per_dataset": A}
    out = X / "summary/experiment_summary.json"; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "A_per_dataset"}, indent=1))
if __name__ == "__main__":
    main()
