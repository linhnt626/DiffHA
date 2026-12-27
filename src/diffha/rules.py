"""Sparsemax rule head over linguistic term memberships."""
from __future__ import annotations

import torch
from entmax import sparsemax
from torch import Tensor, nn


class SparsemaxRuleHead(nn.Module):
    """gamma_l = sum_j pi_lj <a_lj, p_j>; w = sparsemax(gamma / tau); logits = w @ B."""

    def __init__(
        self, n_concepts: int, k: int, n_classes: int, n_rules: int = 200, tau: float = 1.0,
        freeze_structure: bool = False,
    ) -> None:
        super().__init__()
        self.tau = tau
        self.rho = nn.Parameter(0.1 * torch.randn(n_rules, n_concepts), requires_grad=not freeze_structure)
        self.eta = nn.Parameter(0.1 * torch.randn(n_rules, n_concepts, k), requires_grad=not freeze_structure)
        self.consequents = nn.Parameter(0.1 * torch.randn(n_rules, n_classes))

    def structure(self) -> tuple[Tensor, Tensor]:
        """(pi: rules x concepts, a: rules x concepts x terms)."""
        return sparsemax(self.rho, dim=-1), sparsemax(self.eta, dim=-1)

    def forward(self, p: Tensor) -> tuple[Tensor, dict[str, Tensor]]:
        pi, a = self.structure()
        gamma = torch.einsum("bmk,rmk->br", p, pi.unsqueeze(-1) * a)
        w = sparsemax(gamma / self.tau, dim=-1)
        return w @ self.consequents, {"pi": pi, "w": w}


def anti_collapse_loss(w: Tensor) -> Tensor:
    """KL(mean rule activation || uniform)."""
    m = w.mean(0)
    return (m * torch.log(m.clamp_min(1e-12) * m.numel())).sum()


def sparsity_loss(pi: Tensor) -> Tensor:
    """mean over rules of 1 - sum_j pi_lj^2 (0 when each rule uses a single concept)."""
    return (1.0 - (pi**2).sum(-1)).mean()
