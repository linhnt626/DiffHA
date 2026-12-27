import itertools

import pytest
import torch

from diffha import algebra

EPS = 0.05


def sqm_by_intervals(theta: float, alpha: float) -> list[float]:
    """Independent derivation: v(x) splits the fuzziness interval of x between its two children."""
    beta = 1 - alpha

    def v(lo: float, size: float, sign: int) -> float:
        # sign = direction in which 'Very' pushes this term; Very's child (size beta) sits on that side.
        return lo + beta * size if sign < 0 else lo + alpha * size

    neg_lo, neg = 0.0, theta
    pos_lo, pos = theta, 1 - theta
    # Very c- is left part of c- (keeps sign -1); Little c- is right part (sign flips to +1).
    very_neg = (neg_lo, beta * neg, -1)
    little_neg = (neg_lo + beta * neg, alpha * neg, +1)
    little_pos = (pos_lo, alpha * pos, -1)
    very_pos = (pos_lo + alpha * pos, beta * pos, +1)
    return [v(*very_neg), v(neg_lo, neg, -1), v(*little_neg), theta,
            v(*little_pos), v(pos_lo, pos, +1), v(*very_pos)]


@pytest.mark.parametrize("theta,alpha", [(0.5, 0.5), (0.3, 0.7), (0.8, 0.2), (0.05, 0.95)])
def test_positions_match_interval_construction(theta, alpha):
    got = algebra.sqm_positions(torch.tensor(theta, dtype=torch.float64), torch.tensor(alpha, dtype=torch.float64))
    assert got.tolist() == pytest.approx(sqm_by_intervals(theta, alpha), abs=1e-12)


def test_symmetric_values():
    half = torch.tensor(0.5, dtype=torch.float64)
    assert algebra.sqm_positions(half, half).tolist() == pytest.approx([0.125 * i for i in range(1, 8)])


def test_no_order_crossing_and_eps_cubed_gap():
    grid = [EPS, 0.2, 0.5, 0.8, 1 - EPS]
    pairs = torch.tensor(list(itertools.product(grid, grid)), dtype=torch.float64)
    v = algebra.sqm_positions(pairs[:, 0], pairs[:, 1])
    gaps = torch.cat([v[:, :1], v.diff(dim=-1), 1 - v[:, -1:]], dim=-1)
    assert gaps.min().item() >= EPS**3 - 1e-12


@pytest.mark.parametrize("sign", [-50.0, 50.0])
def test_saturated_parameters_stay_ordered_in_float32(sign):
    layer = algebra.HAPositions(4, eps=EPS)
    with torch.no_grad():
        layer.u_theta.fill_(sign)
        layer.u_alpha.fill_(-sign)
    assert (layer().diff(dim=-1) > 0).all()


@pytest.mark.parametrize("cls", [algebra.HAPositions, algebra.Ord2Positions, algebra.UniformPositions])
@pytest.mark.parametrize("k", [3, 5, 7])
def test_positions_ordered_and_shaped(cls, k):
    v = cls(6, k)()
    assert v.shape == (6, k)
    assert (v.diff(dim=-1) > 0).all()


def test_membership_is_ruspini_with_two_neighbours():
    torch.manual_seed(0)
    v = algebra.HAPositions(5)()
    s = torch.rand(200, 5)
    psi = algebra.triangular_membership(s, v)
    assert torch.allclose(psi.sum(-1), torch.ones(200, 5))
    assert (psi >= 0).all() and ((psi > 0).sum(-1) <= 2).all()
    inside = (s >= v[:, 0]) & (s <= v[:, -1])
    assert torch.allclose((psi * v).sum(-1)[inside], s[inside], atol=1e-5)
    assert (psi.argmax(-1)[s < v[:, 0]] == 0).all()
    assert (psi.argmax(-1)[s > v[:, -1]] == 6).all()


def test_gradcheck_positions_and_membership():
    torch.manual_seed(1)
    layer = algebra.HAPositions(3).double()
    with torch.no_grad():
        layer.u_theta.copy_(torch.tensor([-0.7, 0.1, 0.9]))
        layer.u_alpha.copy_(torch.tensor([0.4, -0.2, 0.3]))
    s = torch.tensor([[0.21, 0.47, 0.66], [0.33, 0.52, 0.71]], dtype=torch.float64, requires_grad=True)

    def f(s_, ut, ua):
        theta = EPS + (1 - 2 * EPS) * torch.sigmoid(ut)
        alpha = EPS + (1 - 2 * EPS) * torch.sigmoid(ua)
        return algebra.triangular_membership(s_, algebra.sqm_positions(theta, alpha))

    assert torch.autograd.gradcheck(f, (s, layer.u_theta, layer.u_alpha))


def test_straight_through():
    psi = torch.tensor([[[0.3, 0.7, 0.0]]], requires_grad=True)
    q = algebra.straight_through(psi)
    assert q.tolist() == [[[0.0, 1.0, 0.0]]]
    (q * torch.tensor([1.0, 2.0, 3.0])).sum().backward()
    assert psi.grad.tolist() == [[[1.0, 2.0, 3.0]]]


@pytest.mark.parametrize("k,expected", [(3, [0, 0, 1, 2, 2]), (5, [0, 1, 2, 3, 4]), (7, [0, 1, 3, 5, 6])])
def test_term_index(k, expected):
    levels = torch.tensor([0.0, 0.25, 0.5, 0.75, 1.0])
    assert algebra.term_index(levels, k).tolist() == expected
