"""D4 pilot for Branch 3 (ADR-0011). Checks only protocol soundness; G1/G2 outcomes on real data are NOT computed.

Reported: subject-disjoint accuracy of HA/Ord2/Gaussian, spread of F and its correlation between definitions,
noise floor of the error-detection gain (F permuted, F planted), LAC-HCP coverage (validity check), number of subjects.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import QuantileTransformer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from diffha.anfis import FuzzyNet  # noqa: E402
from diffha.conformal import cal_scores_lac, hcp_threshold, lac_sets, subject_mean  # noqa: E402
from pilot_branch2 import fit  # noqa: E402

SPLIT = {"b3_uci_har": (0.47, 0.27), "b3_uci_har_alt": (0.4, 0.3), "b3_mice_protein": (0.5, 0.25)}  # train, cal share of subjects (rest = test)


def split(subjects, key, seed, y=None):
    """Subject-disjoint fit/val/cal/test. If every subject has one class (Mice), subjects are stratified by class."""
    rng = np.random.default_rng(seed)
    ids = np.unique(subjects)
    a, b = SPLIT[key]
    if y is not None and all(len(np.unique(y[subjects == s])) == 1 for s in ids):
        cls = {s: int(y[subjects == s][0]) for s in ids}
        groups = [rng.permutation([s for s in ids if cls[s] == c]) for c in sorted(set(cls.values()))]
        out = [[], [], [], []]
        for g in groups:
            n1, n2 = int(round(a * len(g))), int(round(b * len(g)))
            nfit = int(round(0.75 * n1))
            for k, part in enumerate((g[:nfit], g[nfit:n1], g[n1:n1 + n2], g[n1 + n2:])):
                out[k] += list(part)
        return tuple(np.array(o) for o in out)
    ids = rng.permutation(ids)
    n1, n2 = int(round(a * len(ids))), int(round(b * len(ids)))
    tr, ca, te = ids[:n1], ids[n1:n1 + n2], ids[n1 + n2:]
    nfit = int(round(0.75 * len(tr)))
    return ids[:nfit], tr[nfit:], ca, te


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--splits", type=int, default=3)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    df = pd.read_csv(ROOT / f"data/raw/{a.dataset}.csv")
    sub_all = df.pop("subject").to_numpy()
    y_all = df.pop("target").to_numpy()
    X_all = df.to_numpy(np.float32)
    nc = int(y_all.max()) + 1
    res = {"dataset": a.dataset, "n": len(y_all), "subjects": int(len(np.unique(sub_all))), "features": X_all.shape[1], "classes": nc, "splits": []}
    for sd in range(a.splits):
        fit_s, val_s, cal_s, te_s = split(sub_all, a.dataset, sd, y_all)
        m_ = lambda s: np.isin(sub_all, s)
        med = np.nanmedian(X_all[m_(np.concatenate([fit_s, val_s]))], 0)
        Xf = np.where(np.isnan(X_all), med, X_all)
        qt = QuantileTransformer(n_quantiles=200, output_distribution="uniform").fit(Xf[m_(fit_s)])
        Xq = qt.transform(Xf).astype(np.float32)
        D = {k: (Xq[m_(s)], y_all[m_(s)], sub_all[m_(s)]) for k, s in (("fit", fit_s), ("val", val_s), ("cal", cal_s), ("test", te_s))}
        row = {"seed": sd, "n_subj": {k: len(s) for k, s in (("fit", fit_s), ("val", val_s), ("cal", cal_s), ("test", te_s))}}
        feats = {}
        for mf in ("ha", "ord2", "gauss"):
            best = None
            for lr, rules in itertools.product((1e-2,), (50, 200)):
                va, te, m = fit(lambda: FuzzyNet(mf, X_all.shape[1], nc, "rules", n_rules=rules), D["fit"][0], D["fit"][1],
                                D["val"][0], D["val"][1], D["test"][0], D["test"][1], lr, sd, "cpu", max_epochs=60, patience=8)
                if best is None or va > best[0]:
                    best = (va, te, m, rules)
            va, te, m, rules = best
            m.eval()
            row[mf] = {"val_acc": va, "test_acc": te, "rules": rules}
            with torch.no_grad():
                P = {k: torch.softmax(m(torch.as_tensor(D[k][0]))["logits"], -1).numpy() for k in ("cal", "test")}
            feats[mf] = (m, P)
            # validity check of the calibration code: LAC under HCP, coverage averaged over test subjects, alphas allowed by K
            K = len(cal_s)
            cov = {}
            for al in (0.1, 0.2):
                if K + 1 >= 1 / al:
                    T = hcp_threshold(cal_scores_lac(P["cal"], D["cal"][1]), D["cal"][2], al)
                    S = lac_sets(P["test"], T)
                    hit = S[np.arange(len(D["test"][1])), D["test"][1]]
                    cov[str(al)] = {"coverage": subject_mean(hit.astype(float), D["test"][2]), "mean_set_size": float(S.sum(1).mean()), "T": T}
            row[mf]["lac_hcp"] = cov
        # F spread and agreement between definitions (no outcome used)
        Xt = torch.as_tensor(D["test"][0])
        Fs = {f"{mf}_{k}": feats[mf][0].fuzziness(Xt, k).numpy() for mf in ("ha", "ord2") for k in ("width", "entropy")}
        row["F"] = {k: {"mean": float(v.mean()), "std": float(v.std()), "cv": float(v.std() / max(v.mean(), 1e-9))} for k, v in Fs.items()}
        names = list(Fs)
        row["F_corr"] = {f"{i}|{j}": float(np.corrcoef(Fs[i], Fs[j])[0, 1]) for i, j in itertools.combinations(names, 2)}
        # noise floor of the gain in error-detection AUROC: F permuted (no information) and F planted (information)
        rng = np.random.default_rng(100 + sd)
        P = feats["ha"][1]["test"]
        err = (P.argmax(1) != D["test"][1]).astype(int)
        pm = np.log(np.clip(P.max(1), 1e-6, 1 - 1e-6) / np.clip(1 - P.max(1), 1e-6, 1))
        sub_t = D["test"][2]
        half = np.isin(sub_t, rng.permutation(np.unique(sub_t))[: len(np.unique(sub_t)) // 2])

        def gain(F):
            A = np.c_[pm, F]
            ok = err[half].min() != err[half].max() and err[~half].min() != err[~half].max()
            if not ok:
                return None
            g = lambda cols: roc_auc_score(err[~half], LogisticRegression(max_iter=500).fit(A[half][:, cols], err[half]).decision_function(A[~half][:, cols]))
            return g([0, 1]) - g([0])
        row["floor"] = {"err_rate": float(err.mean()), "gain_F_permuted": [gain(rng.permutation(Fs["ha_width"])) for _ in range(20)],
                        "gain_F_planted": gain(err + rng.normal(0, 1.0, len(err)))}
        res["splits"].append(row)
        print(a.dataset, "split", sd, json.dumps({k: row[k] for k in ("n_subj", "ha", "ord2", "gauss")}), flush=True)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
