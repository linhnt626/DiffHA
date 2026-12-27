"""Branch 2: fuzzy classifier on tabular features. Only the membership layer differs between variants."""
from __future__ import annotations

import math

import torch
from torch import Tensor, nn

from . import algebra
from .rules import SparsemaxRuleHead

MFS = ("ha", "uniform", "ord2", "ordfull", "gauss")


class OrdFullPositions(algebra.TermPositions):
    """K increasing positions from a softmax over K + 1 gaps (K parameters per feature)."""

    def __init__(self, n_features: int, k: int = 7) -> None:
        super().__init__(n_features, k)
        self.u = nn.Parameter(torch.zeros(n_features, k + 1))

    def forward(self) -> Tensor:
        return torch.cumsum(torch.softmax(self.u, -1), -1)[:, :-1]


class FuzzyNet(nn.Module):
    """x in [0, 1]^F -> memberships (B, F, K) -> rule head or linear head -> class logits."""

    def __init__(self, mf: str, n_features: int, n_classes: int, head: str = "rules", k: int = 7,
                 n_rules: int = 100, tau: float = 1.0, kappa: float = 0.55) -> None:
        super().__init__()
        if mf not in MFS or head not in ("rules", "linear"):
            raise ValueError((mf, head))
        self.mf, self.k, self.kappa = mf, k, kappa
        if mf == "ha":
            self.pos: nn.Module = algebra.HAPositions(n_features, k)
        elif mf == "uniform":
            self.pos = algebra.UniformPositions(n_features, k)
        elif mf == "ord2":
            self.pos = algebra.Ord2Positions(n_features, k)
        elif mf == "ordfull":
            self.pos = OrdFullPositions(n_features, k)
        else:  # free Gaussians: 2K parameters per feature, no order constraint
            self.centre = nn.Parameter((torch.arange(k, dtype=torch.float32) + 0.5).div(k).repeat(n_features, 1))
            self.log_sigma = nn.Parameter(torch.full((n_features, k), math.log(0.5 / k)))
        self.head_kind = head
        self.head = (SparsemaxRuleHead(n_features, k, n_classes, n_rules, tau) if head == "rules"
                     else nn.Linear(n_features * k, n_classes))

    def positions(self) -> Tensor:
        return self.centre if self.mf == "gauss" else self.pos()

    def memberships(self, x: Tensor) -> Tensor:
        if self.mf == "gauss":
            return torch.exp(-((x.unsqueeze(-1) - self.centre) ** 2) / (2 * self.log_sigma.exp() ** 2))
        return algebra.triangular_membership(x, self.pos())

    def forward(self, x: Tensor) -> dict[str, Tensor]:
        p = self.memberships(x)
        if self.head_kind == "rules":
            logits, extra = self.head(p)
            return {"logits": logits, "p": p, **extra}
        return {"logits": self.head(p.flatten(1)), "p": p}

    def order_crossings(self) -> float:
        """Share of features whose term centres are not strictly increasing."""
        v = self.positions().detach()
        return float((v[:, 1:] <= v[:, :-1]).any(1).float().mean())
