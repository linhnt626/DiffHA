"""Branch 2: fuzzy classifier on tabular features. Only the membership layer differs between variants."""
from __future__ import annotations

import math

import torch
from torch import Tensor, nn

from . import algebra
from .rules import SparsemaxRuleHead

MFS = ("ha", "uniform", "ord2", "ordfull", "gauss", "ha_gauss", "ord2_gauss")
TIED_GAUSS = ("ha_gauss", "ord2_gauss")  # EXP-0019: Gaussians centred on the ordered positions, sigma tied to the gaps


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
                 n_rules: int = 100, tau: float = 1.0, kappa: float = 0.55, gauss_kappa: float = 0.5) -> None:
        super().__init__()
        if mf not in MFS or head not in ("rules", "linear"):
            raise ValueError((mf, head))
        self.mf, self.k, self.kappa, self.gauss_kappa = mf, k, kappa, gauss_kappa
        if mf in ("ha", "ha_gauss"):
            self.pos: nn.Module = algebra.HAPositions(n_features, k)
        elif mf == "uniform":
            self.pos = algebra.UniformPositions(n_features, k)
        elif mf in ("ord2", "ord2_gauss"):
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

    def tied_sigma(self) -> Tensor:
        """sigma_r = gauss_kappa * min(gap to the neighbour(s)); the two end terms use their single neighbour. Shape (F, K)."""
        v = self.pos()
        gap = v[:, 1:] - v[:, :-1]
        left = torch.cat([gap[:, :1], gap], 1)
        right = torch.cat([gap, gap[:, -1:]], 1)
        return (self.gauss_kappa * torch.minimum(left, right)).clamp_min(1e-6)  # clamp only guards against 0/0

    def memberships(self, x: Tensor) -> Tensor:
        if self.mf in TIED_GAUSS:
            return torch.exp(-((x.unsqueeze(-1) - self.pos()) ** 2) / (2 * self.tied_sigma() ** 2))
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

    def segment_widths(self) -> Tensor:
        """Support width of each term: half the distance between its neighbours (edges use 0 and 1). Shape (F, K)."""
        v = self.positions().detach()
        lo = torch.cat([torch.zeros_like(v[:, :1]), v[:, :-1]], 1)
        hi = torch.cat([v[:, 1:], torch.ones_like(v[:, :1])], 1)
        return (hi - lo) / 2

    @torch.no_grad()
    def fuzziness(self, x: Tensor, kind: str = "width") -> Tensor:
        """F(x): rule-weighted mean over concepts of the width of the active segment ('width') or of the membership
        entropy ('entropy'). Needs the rule head. Not defined for free Gaussians (no ordered segments)."""
        if self.head_kind != "rules" or self.mf == "gauss":
            raise ValueError("fuzziness needs the rule head and an ordered partition")
        o = self(x)
        p = o["p"]
        if kind == "width":
            f = (p * self.segment_widths()).sum(-1) / p.sum(-1).clamp_min(1e-9)
        else:
            q = p / p.sum(-1, keepdim=True).clamp_min(1e-9)
            f = -(q * q.clamp_min(1e-12).log()).sum(-1) / math.log(self.k)
        return ((o["w"] @ o["pi"]) * f).sum(-1)  # (B, M) concept weights sum to 1
