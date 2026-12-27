"""Test-time intervention on attribute groups (RAND and UCP orders)."""
from __future__ import annotations

import numpy as np
import torch
from torch import Tensor

from .data import Split
from .models import CBM, Intervention


def group_order(s: Tensor, groups: np.ndarray, policy: str, seed: int) -> Tensor:
    """(B, G) rank of every group for every image; rank 0 is corrected first."""
    n_groups = int(groups.max()) + 1 if len(groups) else 0
    present = np.unique(groups)
    if policy == "rand":
        gen = torch.Generator().manual_seed(seed)
        score = torch.rand(s.shape[0], n_groups, generator=gen).to(s.device)
    elif policy == "ucp":  # smallest mean |s - 0.5| first
        score = torch.full((s.shape[0], n_groups), float("inf"), device=s.device)
        for g in present:
            score[:, g] = (s[:, torch.from_numpy(groups == g).to(s.device)] - 0.5).abs().mean(1)
    else:
        raise ValueError(policy)
    absent = np.setdiff1d(np.arange(n_groups), present)
    if len(absent):
        score[:, torch.from_numpy(absent).to(s.device)] = float("inf")
    return score.argsort(1).argsort(1)


@torch.no_grad()
def intervention_curve(
    model: CBM, data: Split, groups: np.ndarray, policy: str, kind: str, seed: int = 0
) -> np.ndarray:
    """(N, G + 1) bool array: correctness after correcting 0..G groups. kind: 'binary' | 'graded'."""
    if kind not in ("binary", "graded"):
        raise ValueError(kind)
    model.eval()
    g = torch.from_numpy(groups).long().to(data.x.device)
    rank = group_order(model(data.x)["s"], groups, policy, seed)[:, g]  # (N, M)
    values = data.binary if kind == "binary" else data.graded
    curve = []
    for k in range(len(np.unique(groups)) + 1):
        out = model(data.x, Intervention((rank < k) & data.visible, values))
        curve.append(out["logits"].argmax(-1) == data.y)
    return torch.stack(curve, 1).cpu().numpy()


def delta_area(curve: np.ndarray) -> np.ndarray:
    """Per-image area (trapezoid, x scaled to [0, 1]) of accuracy gain over no intervention."""
    gain = curve.astype(np.float64) - curve[:, :1]
    return (gain[:, 1:] + gain[:, :-1]).sum(1) / (2 * (curve.shape[1] - 1))
