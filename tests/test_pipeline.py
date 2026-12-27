import numpy as np
import pytest
import torch

from diffha import stats
from diffha.data import Split, drop_concepts, random_concepts
from diffha.intervention import delta_area, group_order, intervention_curve
from diffha.train import HParams, Spec, fit, sample_hparams, select

GROUPS = np.array([0, 0, 1, 1, 2, 2])


def toy(seed=0, n=240):
    """Class is determined by 6 binary concepts that are visible in the features."""
    gen = torch.Generator().manual_seed(seed)
    codes = torch.tensor([[1, 0, 1, 0, 0, 1], [0, 1, 1, 0, 1, 0], [1, 1, 0, 1, 0, 0]]).float()
    y = torch.randint(0, 3, (n,), generator=gen)
    c = codes[y]
    x = torch.cat([c * 2 - 1, torch.zeros(n, 4)], 1) + 0.3 * torch.randn(n, 10, generator=gen)
    return Split(x, y, c, torch.ones_like(c, dtype=torch.bool), c, c)


@pytest.fixture(scope="module")
def splits():
    return {"train": toy(0), "val": toy(1), "test": toy(2)}


@pytest.mark.parametrize("tier,head", [("ha", "rules"), ("ha", "linear"), ("soft", "linear")])
def test_fit_learns_toy_problem(splits, tier, head):
    model, metrics = fit(Spec("m", tier, head), splits, 3, HParams(lr=0.05, n_rules=20), seed=0, max_epochs=40)
    assert metrics["accuracy"] > 0.9 and metrics["concept_accuracy"] > 0.9
    curve = intervention_curve(model, splits["test"], GROUPS, "rand", "binary")
    assert curve.shape == (240, 4)


def test_fit_is_deterministic(splits):
    run = lambda: fit(Spec("m", "ha", "rules"), splits, 3, HParams(n_rules=8), seed=3, max_epochs=3)[1]
    assert run() == run()


@pytest.mark.parametrize("policy", ["rand", "ucp"])
def test_group_order_is_a_permutation_and_skips_absent_groups(policy):
    s = torch.rand(5, 4)
    rank = group_order(s, np.array([0, 0, 2, 2]), policy, seed=0)
    assert all(sorted(r.tolist()) == [0, 1, 2] for r in rank)
    assert (rank[:, 1] == 2).all()  # group 1 has no concept: ranked last


def test_ucp_takes_most_uncertain_group_first():
    s = torch.tensor([[0.9, 0.9, 0.5, 0.5, 0.0, 0.0]])
    assert group_order(s, GROUPS, "ucp", 0).tolist() == [[1, 0, 2]]


def test_delta_area():
    curve = np.array([[False, True, True], [True, True, True]])
    assert delta_area(curve).tolist() == [0.75, 0.0]


def test_controls(splits):
    r = random_concepts(splits, 3, seed=0)
    assert r["train"].levels.shape == (240, 6)
    d, g = drop_concepts(splits, GROUPS, 0.5, seed=0)
    assert d["val"].levels.shape == (240, 3) and len(g) == 3


def test_select_applies_concept_accuracy_filter():
    trials = [{"accuracy": 0.9, "concept_accuracy": 0.80}, {"accuracy": 0.7, "concept_accuracy": 0.95},
              {"accuracy": 0.8, "concept_accuracy": 0.945}]
    assert select(trials) == 2
    assert len(sample_hparams(20)) == 20 and sample_hparams(3) == sample_hparams(3)


def test_stats():
    rng = np.random.default_rng(0)
    b = rng.random(2000) < 0.6
    assert stats.paired_bootstrap(b, b, margin=0.03, n=2000)["p"] < 0.01  # non-inferior
    assert stats.paired_bootstrap(b, b, n=2000)["p"] > 0.9                # not superior
    assert stats.mcnemar(b, b) == 1.0
    assert stats.holm({"a": 0.01, "b": 0.04, "c": 0.03}) == pytest.approx({"a": 0.03, "c": 0.06, "b": 0.06})
    res = stats.relative_reduction_test(np.array([1.0, 1.1, 0.9]), np.array([2.0, 2.2, 1.9]))
    assert res["reduction"] > 0.4 and res["p"] < 0.01
