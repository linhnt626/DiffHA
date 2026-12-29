"""Branch 2 benchmark (ADR-0009): one dataset, 5-fold x 3 seeds, variants ha/ord2/gauss (+uniform, ordfull), refs mlp/xgb/ebm.

Frozen protocol: quantile-uniform features fit on train; 25% of train held out for validation; 4 configs
(lr {3e-3,1e-2} x rules {50,200}) equal for all variants; config picked by validation accuracy;
noise = Gaussian on [0,1] features, clipped, mean of 5 draws.
"""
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
SIGMAS = (0.05, 0.1, 0.2)
VARIANTS = ("ha", "ord2", "gauss", "uniform", "ordfull")
GRID = list(itertools.product((3e-3, 1e-2), (50, 200)))


def one_task(csv: str, seed: int, fold: int, variants: tuple = VARIANTS, refs: bool = True, kappa: float = 0.5, save_anchors: bool = False, scaler: str = "quantile") -> dict:
    import torch
    from sklearn.metrics import f1_score
    from sklearn.model_selection import StratifiedKFold, train_test_split
    from sklearn.preprocessing import QuantileTransformer
    from diffha.anfis import FuzzyNet
    from pilot_branch2 import fit
    torch.set_num_threads(1)
    df = pd.read_csv(csv)
    X, y = df.drop(columns="target").to_numpy(np.float32), df["target"].to_numpy()
    tr_idx, te_idx = list(StratifiedKFold(5, shuffle=True, random_state=seed).split(X, y))[fold]
    Xtr0, ytr0, Xte, yte = X[tr_idx], y[tr_idx], X[te_idx], y[te_idx]
    Xtr, Xva, ytr, yva = train_test_split(Xtr0, ytr0, test_size=0.25, stratify=ytr0, random_state=seed * 10 + fold)
    if scaler == "quantile":
        q = QuantileTransformer(n_quantiles=min(200, len(Xtr)), output_distribution="uniform").fit(Xtr)
        Xtr, Xva, Xte = (q.transform(a).astype(np.float32) for a in (Xtr, Xva, Xte))
    else:  # EXP-0024: skew-preserving scalers fit on train only, val/test clipped into [0, 1]
        lo, hi = (Xtr.min(0), Xtr.max(0)) if scaler == "minmax" else (np.percentile(Xtr, 1, axis=0), np.percentile(Xtr, 99, axis=0))
        span = np.where(hi - lo > 0, hi - lo, 1.0)
        Xtr, Xva, Xte = (np.clip((a - lo) / span, 0.0, 1.0).astype(np.float32) for a in (Xtr, Xva, Xte))
    nf, nc = X.shape[1], int(y.max()) + 1
    out: dict = {"seed": seed, "fold": fold, "n_train": len(ytr), "n_test": len(yte)}
    Xt_t, yt_t = torch.as_tensor(Xte), torch.as_tensor(yte)

    def noisy(m, sigma):
        g = torch.Generator().manual_seed(1000 + seed * 10 + fold)
        accs = []
        with torch.no_grad():
            for _ in range(5):
                xn = (Xt_t + sigma * torch.randn(Xt_t.shape, generator=g)).clamp(0, 1)
                accs.append((m(xn)["logits"].argmax(1) == yt_t).float().mean().item())
        return float(np.mean(accs))

    for mf in variants:
        best = None
        for lr, rules in GRID:
            va, te, m = fit(lambda: FuzzyNet(mf, nf, nc, "rules", n_rules=rules, gauss_kappa=kappa), Xtr, ytr, Xva, yva, Xte, yte, lr, seed, "cpu")
            if best is None or va > best[0]:
                best = (va, te, m, lr, rules)
        va, te, m, lr, rules = best
        m.eval()
        with torch.no_grad():
            o = m(Xt_t)
            pred = o["logits"].argmax(1).numpy()
            w, pi = o["w"], o["pi"]
            top = w.argmax(1)
            g = torch.Generator().manual_seed(2000 + seed * 10 + fold)
            top_n = m((Xt_t + 0.1 * torch.randn(Xt_t.shape, generator=g)).clamp(0, 1))["w"].argmax(1)
        active = (w > 0).any(0)
        length = (pi > 1e-4).sum(1).float()
        out[mf] = {"val": va, "clean": te, "macro_f1": float(f1_score(yte, pred, average="macro")),
                   "noisy": {str(s): noisy(m, s) for s in SIGMAS}, "lr": lr, "rules": rules,
                   "rules_used": int(active.sum()), "mean_rule_length": float(length[active].mean()),
                   "top_rule_stable_s0.1": float((top == top_n).float().mean()), "crossings": m.order_crossings()}
        if save_anchors:  # EXP-0022: learned anchors (features x 7) of the selected config
            out[mf]["anchors"] = [[round(float(t), 8) for t in row] for row in m.positions().detach().tolist()]
    if not refs:
        return out
    from sklearn.neural_network import MLPClassifier
    from xgboost import XGBClassifier
    refs = {"mlp": MLPClassifier((128, 128), max_iter=500, early_stopping=True, random_state=seed),
            "xgb": XGBClassifier(n_estimators=300, max_depth=6, learning_rate=0.1, n_jobs=1, random_state=seed)}
    try:
        from interpret.glassbox import ExplainableBoostingClassifier
        refs["ebm"] = ExplainableBoostingClassifier(random_state=seed, n_jobs=1, interactions=0, outer_bags=4, inner_bags=0, max_rounds=300)
    except Exception as e:  # noqa: BLE001
        out["ebm_error"] = repr(e)
    for tag, clf in refs.items():
        try:
            clf.fit(Xtr, ytr)
            pred = clf.predict(Xte)
            out[tag] = {"clean": float((pred == yte).mean()), "macro_f1": float(f1_score(yte, pred, average="macro"))}
        except Exception as e:  # noqa: BLE001
            out[f"{tag}_error"] = repr(e)
    return out


def main() -> None:
    from joblib import Parallel, delayed
    from runmeta import write_run_meta
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, help="key in data/raw, e.g. b2_wdbc")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--jobs", type=int, default=15)
    ap.add_argument("--variants", nargs="+", default=list(VARIANTS))
    ap.add_argument("--no-refs", action="store_true", help="skip mlp/xgb/ebm (EXP-0019 reuses EXP-0006..0015 references)")
    ap.add_argument("--adr", default="ADR-0009")
    ap.add_argument("--kappa", type=float, default=0.5, help="sigma = kappa * min gap, only for ha_gauss/ord2_gauss (EXP-0020 sweeps it)")
    ap.add_argument("--save-anchors", action="store_true", help="store learned anchors per feature (EXP-0022)")
    ap.add_argument("--data-dir", type=Path, default=ROOT / "data" / "raw", help="directory of <dataset>.csv")
    ap.add_argument("--scaler", choices=("quantile", "minmax", "robust"), default="quantile", help="EXP-0024: input scaling into [0,1]")
    ap.add_argument("--tag", default="main", help="run directory suffix: <dataset>_<tag>")
    a = ap.parse_args()
    run = a.out / f"{a.dataset}_{a.tag}"
    (run / "tasks").mkdir(parents=True, exist_ok=True)
    write_run_meta(run, repo_dir=ROOT)
    (run / "config.snapshot.yaml").write_text(json.dumps(
        {"dataset": a.dataset, "seeds": a.seeds, "folds": 5, "variants": a.variants, "refs": not a.no_refs, "grid": GRID, "sigmas": SIGMAS,
         "adr": a.adr, "kappa": a.kappa, "save_anchors": a.save_anchors, "scaler": a.scaler, "data_dir": str(a.data_dir)}, indent=2))
    csv = str(a.data_dir / f"{a.dataset}.csv")
    todo = [(s, f) for s in range(a.seeds) for f in range(5) if not (run / "tasks" / f"s{s}_f{f}.json").exists()]
    t0 = time.time()

    def work(s, f):
        r = one_task(csv, s, f, tuple(a.variants), not a.no_refs, a.kappa, a.save_anchors, a.scaler)
        (run / "tasks" / f"s{s}_f{f}.json").write_text(json.dumps(r))
        return r
    Parallel(n_jobs=a.jobs, verbose=5)(delayed(work)(s, f) for s, f in todo)
    rows = [json.loads(p.read_text()) for p in sorted((run / "tasks").glob("*.json"))]
    (run / "results.json").write_text(json.dumps({"dataset": a.dataset, "runs": rows}, indent=1))
    print(f"{a.dataset}: {len(rows)} runs, {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
