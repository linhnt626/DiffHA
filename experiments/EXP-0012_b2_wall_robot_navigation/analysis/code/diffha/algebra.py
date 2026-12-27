"""Linear hedge algebra (H- = {Little}, H+ = {Very}, k=1) and linguistic partitions on [0, 1].

theta = fm(c-), alpha = mu(Little), beta = 1 - alpha = mu(Very). Terms, in semantic order:
    0 Very c-, 1 c-, 2 Little c-, 3 W, 4 Little c+, 5 c+, 6 Very c+
Adjacent SQM positions differ by one of theta*beta^2, theta*alpha*beta, theta*alpha^2 (mirrored with
1 - theta), so with alpha, theta in [eps, 1 - eps] every gap is at least eps^3.
"""
from __future__ import annotations

import math

import torch
from torch import Tensor, nn

TERM_NAMES = ("Very c-", "c-", "Little c-", "W", "Little c+", "c+", "Very c+")
K_SUBSETS = {3: (1, 3, 5), 5: (0, 2, 3, 4, 6), 7: (0, 1, 2, 3, 4, 5, 6)}
# Certainty values {0, .25, .5, .75, 1} -> term index inside the K-term list
# (definitely absent, probably absent, guessing, probably present, definitely present).
LEVEL_TO_TERM = {3: (0, 0, 1, 2, 2), 5: (0, 1, 2, 3, 4), 7: (0, 1, 3, 5, 6)}


def sqm_positions(theta: Tensor, alpha: Tensor) -> Tensor:
    """SQM values of the 7 terms; output shape theta.shape + (7,)."""
    beta = 1.0 - alpha
    rest = 1.0 - theta
    return torch.stack(
        [
            theta * beta**2,
            theta * beta,
            theta * (beta + alpha**2),
            theta,
            theta + rest * alpha * beta,
            theta + rest * alpha,
            1.0 - rest * beta**2,
        ],
        dim=-1,
    )


def term_index(levels: Tensor, k: int) -> Tensor:
    """Map certainty values in {0, .25, .5, .75, 1} to term indices of a K-term partition."""
    table = torch.tensor(LEVEL_TO_TERM[k], device=levels.device)
    return table[(levels * 4).round().long()]


class TermPositions(nn.Module):
    """Base class: ordered term positions, shape (n_concepts, k)."""

    def __init__(self, n_concepts: int, k: int) -> None:
        super().__init__()
        if k not in K_SUBSETS:
            raise ValueError(f"K must be one of {sorted(K_SUBSETS)}, got {k}")
        self.n_concepts, self.k = n_concepts, k

    def forward(self) -> Tensor:
        raise NotImplementedError


class HAPositions(TermPositions):
    """Two learnable parameters (theta, alpha) per concept, kept in [eps, 1 - eps]."""

    def __init__(self, n_concepts: int, k: int = 7, eps: float = 0.05, learn: bool = True) -> None:
        super().__init__(n_concepts, k)
        self.eps = eps
        self.u_theta = nn.Parameter(torch.zeros(n_concepts), requires_grad=learn)
        self.u_alpha = nn.Parameter(torch.zeros(n_concepts), requires_grad=learn)

    def theta_alpha(self) -> tuple[Tensor, Tensor]:
        span = 1.0 - 2.0 * self.eps
        return (self.eps + span * torch.sigmoid(self.u_theta), self.eps + span * torch.sigmoid(self.u_alpha))

    def forward(self) -> Tensor:
        return sqm_positions(*self.theta_alpha())[:, list(K_SUBSETS[self.k])]


class UniformPositions(TermPositions):
    """Centres of k equal-width bins (no parameters)."""

    def __init__(self, n_concepts: int, k: int = 7) -> None:
        super().__init__(n_concepts, k)
        self.register_buffer("centres", (torch.arange(k, dtype=torch.float32) + 0.5) / k)

    def forward(self) -> Tensor:
        return self.centres.expand(self.n_concepts, self.k)


class Ord2Positions(TermPositions):
    """Ordered non-HA control: v_r = sigmoid(a + softplus(b) z_r), two parameters per concept."""

    def __init__(self, n_concepts: int, k: int = 7) -> None:
        super().__init__(n_concepts, k)
        self.register_buffer("z", torch.linspace(-3.0, 3.0, k))
        self.a = nn.Parameter(torch.zeros(n_concepts))
        # softplus(b) = 0.65 puts the outer terms near 0.125 / 0.875, like HA at theta = alpha = 0.5.
        self.b = nn.Parameter(torch.full((n_concepts,), math.log(math.expm1(0.65))))

    def forward(self) -> Tensor:
        slope = nn.functional.softplus(self.b)
        return torch.sigmoid(self.a[:, None] + slope[:, None] * self.z)


def triangular_membership(s: Tensor, v: Tensor) -> Tensor:
    """Ruspini triangular partition. s: (B, M), v: (M, K) increasing -> (B, M, K).

    Values of s outside [v_0, v_{K-1}] belong fully to the nearest outer term.
    """
    k = v.shape[-1]
    vb = v.expand(s.shape[0], -1, -1)
    x = torch.minimum(torch.maximum(s, vb[..., 0]), vb[..., -1])
    left = ((x.unsqueeze(-1) >= vb).sum(-1) - 1).clamp(0, k - 2).unsqueeze(-1)
    lo = vb.gather(-1, left)
    hi = vb.gather(-1, left + 1)
    t = ((x.unsqueeze(-1) - lo) / (hi - lo).clamp_min(1e-8)).clamp(0.0, 1.0)
    return torch.zeros_like(vb).scatter(-1, left, 1.0 - t).scatter(-1, left + 1, t)


def soft_term_logits(s: Tensor, v: Tensor, temperature: float) -> Tensor:
    """Smooth term logits -(s - v_r)^2 / T used by the concept loss only (ADR-0005)."""
    return -((s.unsqueeze(-1) - v) ** 2) / temperature


def straight_through(psi: Tensor) -> Tensor:
    """One-hot of the dominant term in the forward pass, gradient of psi in the backward pass."""
    q = nn.functional.one_hot(psi.argmax(-1), psi.shape[-1]).to(psi.dtype)
    return q + (psi - psi.detach())
