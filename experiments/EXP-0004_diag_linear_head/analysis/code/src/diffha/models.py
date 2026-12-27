"""Concept bottleneck models on frozen backbone features.

tier: 'ha' | 'uniform' | 'ord2' (linguistic, ST-LQ) or 'soft' | 'hard' (numeric concepts).
head: 'linear' | 'rules' (rules only for linguistic tiers).
"""
from __future__ import annotations

from dataclasses import dataclass

import torch
from torch import Tensor, nn
from torch.nn import functional as F

from . import algebra, rules

LINGUISTIC = ("ha", "uniform", "ord2")
NUMERIC = ("soft", "hard")


@dataclass
class ModelConfig:
    tier: str
    head: str = "linear"
    n_features: int = 2048
    n_concepts: int = 112
    n_classes: int = 200
    k: int = 7
    eps: float = 0.05
    n_rules: int = 200
    tau: float = 1.0
    st: bool = True          # False: soft memberships reach the head (ablation)
    learn_ha: bool = True    # False: theta = alpha = 0.5 fixed (ablation)
    freeze_rules: bool = False


@dataclass
class Intervention:
    """mask (B, M) bool; levels (B, M) in {0, .25, .5, .75, 1} used where mask is True."""

    mask: Tensor
    levels: Tensor


class CBM(nn.Module):
    def __init__(self, cfg: ModelConfig) -> None:
        super().__init__()
        if cfg.tier not in LINGUISTIC + NUMERIC:
            raise ValueError(f"unknown tier {cfg.tier!r}")
        if cfg.head == "rules" and cfg.tier in NUMERIC:
            raise ValueError("the rule head needs a linguistic tier")
        self.cfg = cfg
        self.concept_net = nn.Linear(cfg.n_features, cfg.n_concepts)
        self.positions: algebra.TermPositions | None = None
        if cfg.tier == "ha":
            self.positions = algebra.HAPositions(cfg.n_concepts, cfg.k, cfg.eps, cfg.learn_ha)
        elif cfg.tier == "uniform":
            self.positions = algebra.UniformPositions(cfg.n_concepts, cfg.k)
        elif cfg.tier == "ord2":
            self.positions = algebra.Ord2Positions(cfg.n_concepts, cfg.k)
        width = cfg.n_concepts * (cfg.k if cfg.tier in LINGUISTIC else 1)
        if cfg.head == "linear":
            self.head: nn.Module = nn.Linear(width, cfg.n_classes)
        elif cfg.head == "rules":
            self.head = rules.SparsemaxRuleHead(
                cfg.n_concepts, cfg.k, cfg.n_classes, cfg.n_rules, cfg.tau, cfg.freeze_rules
            )
        else:
            raise ValueError(f"unknown head {cfg.head!r}")

    def forward(self, x: Tensor, intervention: Intervention | None = None) -> dict[str, Tensor]:
        s = torch.sigmoid(self.concept_net(x))
        out: dict[str, Tensor] = {"s": s}
        if self.cfg.tier in NUMERIC:
            c = s
            if self.cfg.tier == "hard":
                c = (s > 0.5).to(s.dtype) + (s - s.detach())
            if intervention is not None:
                value = intervention.levels
                if self.cfg.tier == "hard":  # a hard bottleneck cannot take graded values
                    value = (value > 0.5).to(s.dtype)
                c = torch.where(intervention.mask, value, c)
            rep = c
        else:
            assert self.positions is not None
            v = self.positions()
            psi = algebra.triangular_membership(s, v)
            rep = algebra.straight_through(psi) if self.cfg.st else psi
            if intervention is not None:
                idx = algebra.term_index(intervention.levels, self.cfg.k)
                target = F.one_hot(idx, self.cfg.k).to(rep.dtype)
                rep = torch.where(intervention.mask.unsqueeze(-1), target, rep)
            out.update(v=v, psi=psi)
        out["rep"] = rep
        if self.cfg.head == "rules":
            out["logits"], extra = self.head(rep)
            out.update(extra)
        else:
            out["logits"] = self.head(rep.flatten(1))
        return out

    def concept_prediction(self, out: dict[str, Tensor]) -> Tensor:
        """Binary concept decision: above the middle term (linguistic) or above 0.5 (numeric)."""
        if self.cfg.tier in NUMERIC:
            return out["s"] > 0.5
        return out["s"] > out["v"][:, self.cfg.k // 2]


class BlackBox(nn.Module):
    """Linear or one-hidden-layer classifier on the same features (upper reference)."""

    def __init__(self, n_features: int, n_classes: int, hidden: int = 0) -> None:
        super().__init__()
        self.net: nn.Module = (
            nn.Linear(n_features, n_classes)
            if hidden == 0
            else nn.Sequential(nn.Linear(n_features, hidden), nn.ReLU(), nn.Linear(hidden, n_classes))
        )

    def forward(self, x: Tensor) -> dict[str, Tensor]:
        return {"logits": self.net(x)}


@dataclass
class LossWeights:
    concept: float = 1.0
    anti_collapse: float = 0.01
    sparse: float = 1e-3
    temperature: float = 0.005  # concept-loss temperature for linguistic tiers (ADR-0005)


def compute_loss(
    model: CBM, out: dict[str, Tensor], y: Tensor, levels: Tensor, visible: Tensor, w: LossWeights
) -> tuple[Tensor, dict[str, float]]:
    """levels: (B, M) certainty values (0/1 for binary labels); visible: (B, M) bool."""
    task = F.cross_entropy(out["logits"], y)
    if model.cfg.tier in NUMERIC:
        per = F.binary_cross_entropy(out["s"], levels, reduction="none")
    else:
        logits = algebra.soft_term_logits(out["s"], out["v"], w.temperature)
        target = algebra.term_index(levels, model.cfg.k)
        per = F.cross_entropy(logits.permute(0, 2, 1), target, reduction="none")
    concept = (per * visible).sum() / visible.sum().clamp_min(1)
    total = task + w.concept * concept
    if "w" in out:
        total = total + w.anti_collapse * rules.anti_collapse_loss(out["w"])
        total = total + w.sparse * rules.sparsity_loss(out["pi"])
    return total, {"task": task.item(), "concept": concept.item()}
