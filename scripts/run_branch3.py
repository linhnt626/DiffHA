"""Branch 3 benchmark (ADR-0012): subject-disjoint splits, HCP conformal sets with HA/Ord2 fuzziness F, error detection.

One task = one split seed. Saves per-sample test arrays (so the analysis can bootstrap over subjects)."""
from __future__ import annotations

import argparse
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
ETAS = (0.5, 1.0, 2.0, 4.0, 8.0)
ALPHAS = {"b3_uci_har": (0.2,), "b3_uci_har_alt": (0.1, 0.2), "b3_mice_protein": (0.1, 0.2)}
GRID = list(itertools.product((3e-3, 1e-2), (50, 200)))


def wquantile(s, subj, q):
    ids, inv, cnt = np.unique(subj, return_inverse=True, return_counts=True)
    w = 1.0 / cnt[inv]
    o = np.argsort(s)
    c = np.cumsum(w[o]) / w.sum()
    return float(s[o][min(np.searchsorted(c, q), len(s) - 1)])


def scores_all(kind, P, F=None, eta=0.0):
    """(n, C) matrix of conformity scores for every candidate label."""
    if kind == "lac":
        return 1.0 - P
    if kind in ("aps", "raps"):
        rank_mass = (P[:, None, :] >= P[:, :, None]).astype(float)  # [i, y, y'] = p_y' >= p_y
        cum = (rank_mass * P[:, None, :]).sum(-1)
        if kind == "aps":
            return cum
        rank = rank_mass.sum(-1)
        return cum + 0.01 * np.maximum(0.0, rank - 2)
    if kind == "norm":
        return (1.0 - P) / (1.0 + eta * F)[:, None]
    if kind == "add":
        return (1.0 - P) + eta * F[:, None]
    raise ValueError(kind)


def one_task(dataset: str, seed: int):
    import torch
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import QuantileTransformer, StandardScaler
    from diffha.anfis import FuzzyNet
    from diffha.conformal import hcp_threshold
    from pilot_branch2 import fit
    from pilot_branch3 import split
    torch.set_num_threads(1)
    csv = dataset.replace("_alt", "")
    df = pd.read_csv(ROOT / f"data/raw/{csv}.csv")
    sub_all, y_all = df.pop("subject").to_numpy(), df.pop("target").to_numpy()
    X_all = df.to_numpy(np.float32)
    nc, nf = int(y_all.max()) + 1, X_all.shape[1]
    fit_s, val_s, cal_s, te_s = split(sub_all, dataset, seed, y_all)
    msk = lambda s: np.isin(sub_all, s)
    med = np.nanmedian(X_all[msk(np.concatenate([fit_s, val_s]))], 0)
    Xf = np.where(np.isnan(X_all), med, X_all)
    Xq = QuantileTransformer(n_quantiles=200, output_distribution="uniform").fit(Xf[msk(fit_s)]).transform(Xf).astype(np.float32)
    D = {k: (Xq[msk(s)], y_all[msk(s)], sub_all[msk(s)]) for k, s in (("fit", fit_s), ("val", val_s), ("cal", cal_s), ("test", te_s))}
    out: dict = {"meta": {"dataset": dataset, "seed": seed, "n_subj": [len(fit_s), len(val_s), len(cal_s), len(te_s)]}}
    P, F, acc = {}, {}, {}
    for mf in ("ha", "ord2", "gauss"):
        best = None
        for lr, rules in GRID:
            va, te, m = fit(lambda: FuzzyNet(mf, nf, nc, "rules", n_rules=rules), D["fit"][0], D["fit"][1], D["val"][0], D["val"][1],
                            D["test"][0], D["test"][1], lr, seed, "cpu")
            if best is None or va > best[0]:
                best = (va, te, m, lr, rules)
        va, te, m, lr, rules = best
        m.eval()
        acc[mf] = {"val": va, "test": te, "lr": lr, "rules": rules}
        with torch.no_grad():
            logits = {k: m(torch.as_tensor(D[k][0]))["logits"] for k in ("val", "cal", "test")}
        P[mf] = {k: torch.softmax(v, -1).numpy().astype(np.float64) for k, v in logits.items()}
        if mf != "gauss":
            F[mf] = {k: m.fuzziness(torch.as_tensor(D[k][0]), "entropy").numpy().astype(np.float64) for k in ("val", "cal", "test")}
        if mf == "ha":
            F["ha_w"] = {k: m.fuzziness(torch.as_tensor(D[k][0]), "width").numpy().astype(np.float64) for k in ("val", "cal", "test")}
        if mf == "ha":  # temperature scaling on val subjects
            lv = logits["val"].numpy().astype(np.float64)
            yv = D["val"][1]
            nll = lambda T: -np.mean(np.log(np.clip(np.exp(lv / T - (lv / T).max(1, keepdims=True)) /
                                                    np.exp(lv / T - (lv / T).max(1, keepdims=True)).sum(1, keepdims=True), 1e-12, 1))[np.arange(len(yv)), yv])
            Ts = min(np.linspace(0.3, 5, 48), key=nll)
            P["ha_ts"] = {}
            for k in ("cal", "test"):
                z = logits[k].numpy().astype(np.float64) / Ts
                e = np.exp(z - z.max(1, keepdims=True))
                P["ha_ts"][k] = e / e.sum(1, keepdims=True)
            acc["ha"]["temperature"] = float(Ts)
    out["acc"] = acc
    ycal, ytest, subcal, subtest = D["cal"][1], D["test"][1], D["cal"][2], D["test"][2]
    arrays = {"y_test": ytest, "sub_test": subtest, "y_cal": ycal, "sub_cal": subcal}
    # eta selection on val subjects (selection only)
    eta = {}
    for name, (pk, fk, kind) in {"norm_ha": ("ha", "ha", "norm"), "norm_ord2": ("ord2", "ord2", "norm"),
                                 "norm_ha_w": ("ha", "ha_w", "norm"), "add_ha": ("ha", "ha", "add")}.items():
        best = None
        for e in ETAS:
            S = scores_all(kind, P[pk]["val"], F[fk]["val"], e)
            T = wquantile(S[np.arange(len(D["val"][1])), D["val"][1]], D["val"][2], 0.8)
            size = float((S <= T).sum(1).mean())
            if best is None or size < best[0] - 1e-12:
                best = (size, e)
        eta[name] = best[1]
    out["eta"] = eta
    methods = {"lac_ha": ("lac", "ha", None), "aps_ha": ("aps", "ha", None), "raps_ha": ("raps", "ha", None),
               "lac_ts_ha": ("lac", "ha_ts", None), "lac_ord2": ("lac", "ord2", None), "lac_gauss": ("lac", "gauss", None),
               "norm_ha": ("norm", "ha", "ha"), "norm_ord2": ("norm", "ord2", "ord2"), "norm_ha_w": ("norm", "ha", "ha_w"),
               "add_ha": ("add", "ha", "ha")}
    for name, (kind, pk, fk) in methods.items():
        e = eta.get(name, 0.0)
        Sc = scores_all(kind, P[pk]["cal"], F[fk]["cal"] if fk else None, e)
        St = scores_all(kind, P[pk]["test"], F[fk]["test"] if fk else None, e)
        for al in ALPHAS[dataset]:
            T = hcp_threshold(Sc[np.arange(len(ycal)), ycal], subcal, al)
            sets = St <= T
            arrays[f"size|{name}|{al}"] = sets.sum(1).astype(np.int16)
            arrays[f"hit|{name}|{al}"] = sets[np.arange(len(ytest)), ytest]
            out.setdefault("T", {})[f"{name}|{al}"] = T
    # error detection: LR on cal samples, decision on test samples
    logit = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / np.clip(1 - p, 1e-6, 1))
    ent = lambda p: -(p * np.log(np.clip(p, 1e-12, 1))).sum(1) / np.log(nc)
    feats = {}
    for mf in ("ha", "ord2", "gauss"):
        feats[mf] = {k: logit(P[mf][k].max(1)) for k in ("cal", "test")}
    combos = {"ha_base": ("ha", []), "ha_F": ("ha", [("F", "ha")]), "ha_Fw": ("ha", [("F", "ha_w")]),
              "ha_ent": ("ha", [("H", None)]), "ord2_base": ("ord2", []), "ord2_F": ("ord2", [("F", "ord2")]),
              "gauss_base": ("gauss", []), "ha_Ford2": ("ha", [("F", "ord2")])}
    for mf in ("ha", "ord2", "gauss"):
        arrays[f"err_{mf}"] = (P[mf]["test"].argmax(1) != ytest).astype(np.int8)
        arrays[f"pmax_{mf}"] = P[mf]["test"].max(1)
    for cname, (mf, extra) in combos.items():
        def A(k):
            cols = [feats[mf][k]]
            for t, key in extra:
                cols.append(ent(P[mf][k]) if t == "H" else F[key][k])
            return np.column_stack(cols)
        ecal = (P[mf]["cal"].argmax(1) != ycal).astype(int)
        if ecal.min() == ecal.max():
            arrays[f"dec|{cname}"] = np.full(len(ytest), np.nan)
            continue
        sc = StandardScaler().fit(A("cal"))
        lrm = LogisticRegression(max_iter=1000).fit(sc.transform(A("cal")), ecal)
        arrays[f"dec|{cname}"] = lrm.decision_function(sc.transform(A("test")))
    out["F_stats"] = {k: {"mean": float(v["test"].mean()), "std": float(v["test"].std())} for k, v in F.items()}
    return out, arrays


def main() -> None:
    from joblib import Parallel, delayed
    from runmeta import write_run_meta
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, choices=list(ALPHAS))
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--splits", type=int, default=20)
    ap.add_argument("--jobs", type=int, default=15)
    a = ap.parse_args()
    run = a.out / f"{a.dataset}_main"
    (run / "tasks").mkdir(parents=True, exist_ok=True)
    write_run_meta(run, repo_dir=ROOT)
    (run / "config.snapshot.yaml").write_text(json.dumps({"dataset": a.dataset, "splits": a.splits, "etas": ETAS, "grid": GRID,
                                                          "alphas": ALPHAS[a.dataset], "adr": "ADR-0012"}, indent=2))
    todo = [s for s in range(a.splits) if not (run / "tasks" / f"s{s}.npz").exists()]
    t0 = time.time()

    def work(s):
        o, arr = one_task(a.dataset, s)
        np.savez_compressed(run / "tasks" / f"s{s}.npz", **arr)
        (run / "tasks" / f"s{s}.json").write_text(json.dumps(o, default=float))
    Parallel(n_jobs=a.jobs, verbose=5)(delayed(work)(s) for s in todo)
    rows = [json.loads(p.read_text()) for p in sorted((run / "tasks").glob("*.json"))]
    (run / "results.json").write_text(json.dumps({"dataset": a.dataset, "splits": rows}, indent=1))
    print(f"{a.dataset}: {len(rows)} splits, {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
