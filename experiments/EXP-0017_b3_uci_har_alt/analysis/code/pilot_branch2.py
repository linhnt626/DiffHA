"""Branch 2 pilot on development datasets only (never the ten benchmark sets). Exploratory: nothing here is a result."""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import QuantileTransformer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from diffha.anfis import MFS, FuzzyNet  # noqa: E402

DEV = {"vehicle": 54, "steel-plates-fault": 1504, "phoneme": 1489, "kc1": 1067}


def load(name: str):
    import openml
    d = openml.datasets.get_dataset(DEV[name], download_data=True)
    X, y, _, _ = d.get_data(target=d.default_target_attribute, dataset_format="dataframe")
    X = X.select_dtypes("number").to_numpy(np.float32)
    y = np.unique(y.astype(str), return_inverse=True)[1]
    return X, y, d.dataset_id, d.licence if hasattr(d, "licence") else ""


def fit(make, Xtr, ytr, Xva, yva, Xte, yte, lr, seed, device, max_epochs=200, patience=20):
    torch.manual_seed(seed)
    m = make().to(device)
    opt = torch.optim.Adam(m.parameters(), lr)
    t = lambda a: torch.as_tensor(a).to(device)
    Xtr, ytr, Xva, yva, Xte, yte = map(t, (Xtr, ytr, Xva, yva, Xte, yte))
    best, best_state, bad = -1.0, None, 0
    for _ in range(max_epochs):
        m.train()
        for b in torch.randperm(len(ytr), device=device).split(128):
            opt.zero_grad()
            F.cross_entropy(m(Xtr[b])["logits"], ytr[b]).backward()
            opt.step()
        m.eval()
        with torch.no_grad():
            acc = (m(Xva)["logits"].argmax(1) == yva).float().mean().item()
        if acc > best:
            best, bad, best_state = acc, 0, {k: v.clone() for k, v in m.state_dict().items()}
        else:
            bad += 1
            if bad >= patience:
                break
    m.load_state_dict(best_state)
    with torch.no_grad():
        test = (m(Xte)["logits"].argmax(1) == yte).float().mean().item()
    return best, test, m


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--seeds", type=int, default=3)
    args = ap.parse_args()
    device = "cpu"  # small tensors; keeps the GPU free for the CUB runs
    results = {}
    for name in DEV:
        X, y, did, lic = load(name)
        rows = {}
        for seed in range(args.seeds):
            Xa, Xte, ya, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=seed)
            Xtr, Xva, ytr, yva = train_test_split(Xa, ya, test_size=0.25, stratify=ya, random_state=seed)
            q = QuantileTransformer(n_quantiles=min(200, len(Xtr)), output_distribution="uniform").fit(Xtr)
            Xtr, Xva, Xte = (q.transform(a).astype(np.float32) for a in (Xtr, Xva, Xte))
            nf, nc = X.shape[1], int(y.max()) + 1
            for mf, head in itertools.product(MFS, ("rules", "linear")):
                for lr, rules in itertools.product((3e-3, 1e-2), (50, 200) if head == "rules" else (0,)):
                    make = lambda: FuzzyNet(mf, nf, nc, head, n_rules=max(rules, 1))
                    va, te, m = fit(make, Xtr, ytr, Xva, yva, Xte, yte, lr, seed, device)
                    rows.setdefault(f"{mf}/{head}", []).append(
                        {"seed": seed, "lr": lr, "rules": rules, "val": va, "test": te,
                         "crossings": m.order_crossings()})
            from sklearn.linear_model import LogisticRegression
            from sklearn.neural_network import MLPClassifier
            for tag, clf in (("logreg", LogisticRegression(max_iter=2000)),
                             ("mlp", MLPClassifier((128, 128), max_iter=500, random_state=seed))):
                clf.fit(Xtr, ytr)
                rows.setdefault(tag, []).append({"seed": seed, "val": clf.score(Xva, yva), "test": clf.score(Xte, yte)})
        summary = {}
        for tag, r in rows.items():
            by_seed = {}
            for x in r:  # best config per seed by validation accuracy
                if x["seed"] not in by_seed or x["val"] > by_seed[x["seed"]]["val"]:
                    by_seed[x["seed"]] = x
            tests = [v["test"] for v in by_seed.values()]
            summary[tag] = {"test_mean": float(np.mean(tests)), "test_std": float(np.std(tests)),
                            "crossings": float(np.mean([v.get("crossings", 0) for v in by_seed.values()]))}
        results[name] = {"openml_id": did, "licence": lic, "n": len(y), "features": int(X.shape[1]), "summary": summary}
        print(name, json.dumps(summary, indent=1), flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
