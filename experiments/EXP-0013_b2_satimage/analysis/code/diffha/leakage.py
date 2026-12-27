"""Oracle Impurity Score and Niche Impurity Score (Zarlenga et al. 2023, arXiv:2301.10367).

Implemented from Definitions 3.1-3.6 and Appendix A.3 of the paper:
* OIS = 2 ||purity(rep, c) - purity(c, c)||_F / k; purity[i, j] = test AUC of a ReLU MLP (one hidden
  layer of 32) predicting concept j from the representation of concept i; 80/20 split, 25 epochs,
  batch 128.
* NIS = integral over beta in [0, 1] of the mean AUC of predicting concept i when a ReLU MLP (20, 20)
  only sees representations outside the niche {j : |Pearson(rep_j, c_i)| > beta}.
Departures from the paper (ADR-0006): OIS purity is 5-fold cross-fitted instead of one 80/20 split,
probe inputs are standardised per column with probe-train
statistics, and OIS probes get at least `min_steps` Adam steps, because at n ~ 1000 the paper's 25
epochs leave them unconverged and the score then depends on the input scale.
The k x k helper MLPs are independent and trained together in one batched model.
Representations have shape (N, k) or (N, k, d); concept labels (N, k) are binary.
"""
from __future__ import annotations

import math

import numpy as np
import torch
from scipy.stats import rankdata
from sklearn.neural_network import MLPClassifier


def column_auc(scores: np.ndarray, labels: np.ndarray) -> np.ndarray:
    """AUC per column; scores, labels: (N, C). Columns with a single class get 0.5."""
    ranks = rankdata(scores, axis=0)
    n1 = labels.sum(0)
    n0 = len(labels) - n1
    u = (ranks * labels).sum(0) - n1 * (n1 + 1) / 2
    return np.where((n1 > 0) & (n0 > 0), u / np.maximum(n1 * n0, 1), 0.5)


def _split(n: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    idx = np.random.default_rng(seed).permutation(n)
    cut = int(round(0.8 * n))
    return idx[:cut], idx[cut:]


def _standardise_by(a: np.ndarray, train: np.ndarray) -> np.ndarray:
    """Column-wise z-score using the probe-training rows; constant columns become 0."""
    mean, std = a[train].mean(0), a[train].std(0)
    return np.where(std > 1e-8, (a - mean) / np.maximum(std, 1e-8), 0.0)


def _as3d(rep: np.ndarray) -> np.ndarray:
    return rep[:, :, None] if rep.ndim == 2 else rep


def purity_matrix(
    rep: np.ndarray, c: np.ndarray, seed: int = 0, epochs: int = 25, batch: int = 128,
    hidden: int = 32, min_steps: int = 1000, folds: int = 5, device: str = "cpu",
) -> np.ndarray:
    """Purity matrix, AUC averaged over `folds` cross-fitting folds (every row is scored once)."""
    parts = np.array_split(np.random.default_rng(seed).permutation(len(c)), folds)
    matrices = []
    for i, te in enumerate(parts):
        tr = np.concatenate([p for j, p in enumerate(parts) if j != i])
        matrices.append(_purity_fold(rep, c, tr, te, seed, epochs, batch, hidden, min_steps, device))
    return np.mean(matrices, axis=0)


def _purity_fold(rep, c, tr, te, seed, epochs, batch, hidden, min_steps, device) -> np.ndarray:
    rep = _as3d(rep)
    n, k, d = rep.shape
    kc = c.shape[1]
    x = torch.as_tensor(_standardise_by(rep.astype(np.float64), tr), dtype=torch.float32, device=device)
    epochs = max(epochs, math.ceil(min_steps / math.ceil(len(tr) / batch)))
    t = torch.as_tensor(c, dtype=torch.float32, device=device)
    gen = torch.Generator().manual_seed(seed)

    def glorot(shape, fan_in, fan_out):
        lim = math.sqrt(6.0 / (fan_in + fan_out))
        return ((torch.rand(shape, generator=gen) * 2 - 1) * lim).to(device).requires_grad_()

    w1 = glorot((k, kc, d, hidden), d, hidden)
    b1 = torch.zeros(k, kc, hidden, device=device, requires_grad=True)
    w2 = glorot((k, kc, hidden), hidden, 1)
    b2 = torch.zeros(k, kc, device=device, requires_grad=True)
    opt = torch.optim.Adam([w1, b1, w2, b2], lr=1e-3, eps=1e-7)

    def forward(xb: torch.Tensor) -> torch.Tensor:  # (B, k, d) -> (B, k, kc)
        h = torch.relu(torch.einsum("bid,ijdh->bijh", xb, w1) + b1)
        return torch.einsum("bijh,ijh->bij", h, w2) + b2

    tr_t = torch.as_tensor(tr, device=device)
    for _ in range(epochs):
        order = tr_t[torch.randperm(len(tr), generator=gen).to(device)]
        for idx in order.split(batch):
            target = t[idx].unsqueeze(1).expand(-1, k, -1)
            # Sum over the k x kc helpers, mean over samples: each helper gets its own mean loss gradient.
            loss = torch.nn.functional.binary_cross_entropy_with_logits(
                forward(x[idx]), target, reduction="sum") / len(idx)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
    with torch.no_grad():
        scores = torch.cat([forward(x[torch.as_tensor(i, device=device)]) for i in np.array_split(te, 4)])
    scores = scores.cpu().numpy().reshape(len(te), k * kc)
    labels = np.tile(c[te][:, None, :], (1, k, 1)).reshape(len(te), k * kc)
    return column_auc(scores, labels).reshape(k, kc)


def oracle_impurity(rep: np.ndarray, c: np.ndarray, oracle: np.ndarray | None = None, **kw) -> float:
    """`oracle` = purity_matrix(c, c) may be passed in to reuse it across models."""
    if oracle is None:
        oracle = purity_matrix(c, c, **kw)
    return float(2.0 * np.linalg.norm(purity_matrix(rep, c, **kw) - oracle) / c.shape[1])


def niche_impurity(rep: np.ndarray, c: np.ndarray, seed: int = 0, step: float = 0.05,
                   max_iter: int = 1000) -> float:
    rep = _as3d(rep).astype(np.float64)
    n, k, d = rep.shape
    tr, te = _split(n, seed)
    flat = _standardise_by(rep.reshape(n, k * d), tr)

    def standardise(a: np.ndarray) -> np.ndarray:
        a = a - a.mean(0)
        norm = np.linalg.norm(a, axis=0)
        return np.where(norm > 1e-12, a / np.maximum(norm, 1e-12), 0.0)

    corr = np.abs(standardise(flat[tr]).T @ standardise(c[tr].astype(np.float64)))  # (k*d, kc)
    corr = corr.reshape(k, d, c.shape[1]).max(1)  # (k, kc)
    clf = MLPClassifier((20, 20), batch_size=min(512, len(tr)), max_iter=max_iter, random_state=seed)
    clf.fit(flat[tr], c[tr].astype(int))
    betas = np.linspace(0.0, 1.0, int(round(1 / step)) + 1)
    values = []
    for beta in betas:
        niche = corr > beta  # (representation i, concept j)
        auc = np.empty(c.shape[1])
        for j in range(c.shape[1]):
            keep = np.repeat(~niche[:, j], d)
            prob = clf.predict_proba(flat[te] * keep)
            prob = prob if c.shape[1] > 1 else prob[:, 1:]
            auc[j] = column_auc(prob[:, [j]], c[te][:, [j]])[0]
        values.append(auc.mean())
    values = np.asarray(values)
    return float(((values[1:] + values[:-1]) / 2 * np.diff(betas)).sum())
