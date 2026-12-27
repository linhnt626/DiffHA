"""M3 analysis (ADR-0012): two-level bootstrap (splits, then test subjects) of G1/G2 differences; absolute metrics alongside."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score

B = int(__import__("os").environ.get("B3_BOOT", 1000))
G1_PAIRS = {"F_HA - base_HA": ("ha_F", "ha_base"), "F_HA - F_Ord2(own classifier)": ("ha_F", "ord2_F"), "F_HA - predictive entropy": ("ha_F", "ha_ent")}
COMBO_ERR = {"ha_base": "ha", "ha_F": "ha", "ha_Fw": "ha", "ha_ent": "ha", "ha_Ford2": "ha", "ord2_base": "ord2", "ord2_F": "ord2", "gauss_base": "gauss"}


def auroc(err, dec):
    return roc_auc_score(err, dec) if 0 < err.sum() < len(err) and not np.isnan(dec).any() else np.nan


def aurc(err, dec):
    o = np.argsort(dec)  # most confident (lowest error logit) first
    risk = np.cumsum(err[o]) / np.arange(1, len(err) + 1)
    return float(risk.mean())


def ece(conf, correct, bins=10):
    e, n = 0.0, len(conf)
    for lo in np.linspace(0, 1, bins, endpoint=False):
        m = (conf > lo) & (conf <= lo + 1 / bins)
        if m.any():
            e += m.sum() / n * abs(conf[m].mean() - correct[m].mean())
    return float(e)


def stat(sp, idx, kind, args):
    """Statistic of one split on a (re)sampled set of test samples idx."""
    z = sp["z"]
    if kind == "auc":
        c = args
        return auroc(z[f"err_{COMBO_ERR[c]}"][idx], z[f"dec|{c}"][idx])
    if kind == "size":
        return float(z[f"size|{args[0]}|{args[1]}"][idx].mean())
    if kind == "cov":
        h = z[f"hit|{args[0]}|{args[1]}"][idx].astype(float); s = z["sub_test"][idx]
        return float(np.mean([h[s == u].mean() for u in np.unique(s)]))


def boot(splits, fns, rng):
    """fns: list of (kind, args) combined by a linear combination dict -> returns point estimate and CI for sum(coef*stat)."""
    n = len(splits)
    pts = np.array([[stat(sp, np.arange(len(sp["z"]["y_test"])), k, a) for (k, a, _) in fns] for sp in splits])
    coefs = np.array([c for (_, _, c) in fns])
    point = float(np.nanmean(pts @ coefs))
    draws = np.empty(B)
    for b in range(B):
        vals = []
        for i in rng.integers(0, n, n):
            sp = splits[i]
            subs = sp["subs"]
            pick = rng.integers(0, len(subs), len(subs))
            idx = np.concatenate([sp["by_sub"][subs[j]] for j in pick])
            vals.append(sum(c * stat(sp, idx, k, a) for (k, a, c) in fns))
        draws[b] = np.nanmean(vals)
    return point, np.nanpercentile(draws, [2.5, 97.5]).tolist()


def load(run: Path):
    splits = []
    for f in sorted((run / "tasks").glob("s*.npz"), key=lambda p: int(p.stem[1:])):
        z = dict(np.load(f))
        sub = z["sub_test"]
        subs = np.unique(sub)
        splits.append({"z": z, "subs": subs, "by_sub": {u: np.where(sub == u)[0] for u in subs}})
    meta = [json.loads(p.read_text()) for p in sorted((run / "tasks").glob("s*.json"), key=lambda p: int(p.stem[1:]))]
    return splits, meta


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=Path, nargs="+", required=True, help="run dirs (…/<dataset>_main)")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    rng = np.random.default_rng(0)
    res = {}
    for run in a.runs:
        name = run.name.replace("_main", "")
        splits, meta = load(run)
        alphas = sorted({float(k.split("|")[2]) for k in splits[0]["z"] if k.startswith("size|")})
        r = {"n_splits": len(splits), "acc": {mf: float(np.mean([m["acc"][mf]["test"] for m in meta])) for mf in ("ha", "ord2", "gauss")},
             "F_stats": {k: {s: float(np.mean([m["F_stats"][k][s] for m in meta])) for s in ("mean", "std")} for k in meta[0]["F_stats"]}}
        r["auroc"] = {c: float(np.nanmean([stat(sp, np.arange(len(sp["z"]["y_test"])), "auc", c) for sp in splits])) for c in COMBO_ERR}
        r["aurc"] = {c: float(np.nanmean([aurc(sp["z"][f"err_{COMBO_ERR[c]}"].astype(float), sp["z"][f"dec|{c}"]) for sp in splits])) for c in COMBO_ERR}
        r["ece"] = {mf: float(np.mean([ece(sp["z"][f"pmax_{mf}"], 1 - sp["z"][f"err_{mf}"]) for sp in splits])) for mf in ("ha", "ord2", "gauss")}
        r["err_rate"] = {mf: float(np.mean([sp["z"][f"err_{mf}"].mean() for sp in splits])) for mf in ("ha", "ord2", "gauss")}
        methods = sorted({k.split("|")[1] for k in splits[0]["z"] if k.startswith("size|")})
        r["sets"] = {}
        for al in alphas:
            r["sets"][str(al)] = {}
            for m in methods:
                sz = [sp["z"][f"size|{m}|{al}"] for sp in splits]
                hit = [sp["z"][f"hit|{m}|{al}"] for sp in splits]
                ycl = [sp["z"]["y_test"] for sp in splits]
                worst = np.mean([min(h[y == c].mean() for c in np.unique(y)) for h, y in zip(hit, ycl)])
                r["sets"][str(al)][m] = {
                    "size": float(np.mean([s.mean() for s in sz])), "coverage_subject_mean": float(np.mean([stat(sp, np.arange(len(sp["z"]["y_test"])), "cov", (m, al)) for sp in splits])),
                    "empty": float(np.mean([(s == 0).mean() for s in sz])), "single": float(np.mean([(s == 1).mean() for s in sz])),
                    "ge2": float(np.mean([(s >= 2).mean() for s in sz])), "worst_class_coverage": float(worst)}
        r["G1"] = {}
        for lab, (c1, c2) in G1_PAIRS.items():
            p, ci = boot(splits, [("auc", c1, 1.0), ("auc", c2, -1.0)], rng)
            r["G1"][lab] = {"diff": p, "ci95": ci, "pass": bool(ci[0] > 0)}
        r["G1_pass"] = all(v["pass"] for v in r["G1"].values())
        r["G2"] = {}
        for al in alphas:
            d = {}
            for lab, (m1, m2) in {"norm_HA - LAC_HA": ("norm_ha", "lac_ha"), "norm_HA - norm_Ord2": ("norm_ha", "norm_ord2")}.items():
                p, ci = boot(splits, [("size", (m1, al), 1.0), ("size", (m2, al), -1.0)], rng)
                d[lab] = {"diff": p, "ci95": ci, "pass": bool(ci[1] < 0)}
            cov = r["sets"][str(al)]["norm_ha"]["coverage_subject_mean"]
            d["coverage_ok"] = bool(cov >= 1 - al)
            d["pass"] = bool(all(v["pass"] for v in d.values() if isinstance(v, dict)) and d["coverage_ok"])
            r["G2"][str(al)] = d
        res[name] = r
        print(name, json.dumps({k: r[k] for k in ("acc", "auroc", "G1")}, indent=1)[:1500], flush=True)
    main_sets = {"b3_uci_har": ("0.2",), "b3_mice_protein": ("0.1", "0.2")}
    go = True
    summary = {}
    for k, als in main_sets.items():
        if k not in res:
            go = False
            continue
        g1 = res[k]["G1_pass"]
        g2 = all(res[k]["G2"][al]["pass"] for al in als)
        summary[k] = {"G1": g1, "G2": g2}
        go = go and g1 and g2
    res["M3_decision"] = {"per_dataset": summary, "decision": "Go" if go else "Kill"}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(res, indent=2, default=float))
    print(json.dumps(res["M3_decision"], indent=1))


if __name__ == "__main__":
    main()
