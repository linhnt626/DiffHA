"""Early check of Q2 (HA vs Ord2 vs free Gaussian) on development datasets. Exploratory, never the ten benchmark sets.

Rule fixed before the run: per dataset, paired by seed, HA - Ord2 test accuracy (clean) and accuracy under Gaussian noise
(sigma 0.1 on quantile-uniform features, clipped to [0, 1], mean of 5 draws). A dataset counts as a signal for HA only if the
bootstrap 95% CI over seeds of the difference is above 0. Absolute accuracy is always reported next to the difference.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import torch
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import QuantileTransformer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pilot_branch2 import fit, load  # noqa: E402
from diffha.anfis import FuzzyNet  # noqa: E402

MFS = ("ha", "ord2", "gauss")


def noisy_acc(m, X, y, sigma=0.1, draws=5, seed=0):
    g = torch.Generator().manual_seed(seed)
    X, y = torch.as_tensor(X), torch.as_tensor(y)
    accs = []
    with torch.no_grad():
        for _ in range(draws):
            xn = (X + sigma * torch.randn(X.shape, generator=g)).clamp(0, 1)
            accs.append((m(xn)["logits"].argmax(1) == y).float().mean().item())
    return float(np.mean(accs))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--datasets", nargs="+", default=["vehicle", "phoneme", "kc1"])
    args = ap.parse_args()
    results = {}
    for name in args.datasets:
        X, y, did, _ = load(name)
        per = {mf: [] for mf in MFS}
        for seed in range(args.seeds):
            Xa, Xte, ya, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=seed)
            Xtr, Xva, ytr, yva = train_test_split(Xa, ya, test_size=0.25, stratify=ya, random_state=seed)
            q = QuantileTransformer(n_quantiles=min(200, len(Xtr)), output_distribution="uniform").fit(Xtr)
            Xtr, Xva, Xte = (q.transform(a).astype(np.float32) for a in (Xtr, Xva, Xte))
            nf, nc = X.shape[1], int(y.max()) + 1
            for mf in MFS:
                best = None
                for lr, rules in itertools.product((3e-3, 1e-2), (50, 200)):
                    va, te, m = fit(lambda: FuzzyNet(mf, nf, nc, "rules", n_rules=rules), Xtr, ytr, Xva, yva, Xte, yte,
                                    lr, seed, "cpu")
                    if best is None or va > best[0]:
                        m.eval()
                        best = (va, te, noisy_acc(m, Xte, yte), lr, rules)
                per[mf].append({"seed": seed, "val": best[0], "clean": best[1], "noisy": best[2], "lr": best[3], "rules": best[4]})
        rng = np.random.default_rng(0)
        out = {"openml_id": did, "n": len(y), "features": int(X.shape[1]), "seeds": args.seeds}
        for mf in MFS:
            c, n = (np.array([r[k] for r in per[mf]]) for k in ("clean", "noisy"))
            out[mf] = {"clean": float(c.mean()), "noisy": float(n.mean()), "drop": float((c - n).mean())}
        for a, b in (("ha", "ord2"), ("ha", "gauss")):
            for key in ("clean", "noisy"):
                d = np.array([ra[key] - rb[key] for ra, rb in zip(per[a], per[b])])
                boots = d[rng.integers(0, len(d), (10000, len(d)))].mean(1)
                out[f"{a}_minus_{b}_{key}"] = {"diff": float(d.mean()), "ci95": np.percentile(boots, [2.5, 97.5]).tolist()}
        out["per_seed"] = per
        results[name] = out
        print(name, json.dumps({k: v for k, v in out.items() if k != "per_seed"}, indent=1), flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
