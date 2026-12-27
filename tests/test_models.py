import pytest
import torch

from diffha.models import CBM, Intervention, LossWeights, ModelConfig, compute_loss

COMBOS = [(t, "linear") for t in ("ha", "uniform", "ord2", "soft", "hard")] + [
    (t, "rules") for t in ("ha", "uniform", "ord2")
]


def make(tier, head):
    torch.manual_seed(0)
    return CBM(ModelConfig(tier=tier, head=head, n_features=16, n_concepts=6, n_classes=4, n_rules=10))


def batch():
    torch.manual_seed(1)
    levels = torch.randint(0, 5, (8, 6)) / 4.0
    return torch.randn(8, 16), torch.randint(0, 4, (8,)), levels, torch.rand(8, 6) > 0.2


@pytest.mark.parametrize("tier,head", COMBOS)
def test_loss_reaches_every_parameter(tier, head):
    model = make(tier, head)
    x, y, levels, visible = batch()
    loss, _ = compute_loss(model, model(x), y, levels, visible, LossWeights())
    loss.backward()
    assert torch.isfinite(loss)
    for name, p in model.named_parameters():
        assert p.grad is not None and torch.isfinite(p.grad).all(), name
        assert p.grad.abs().sum() > 0, name


@pytest.mark.parametrize("tier", ["ha", "uniform", "ord2"])
def test_concept_loss_has_gradient_far_from_target(tier):
    model = make(tier, "linear")
    with torch.no_grad():
        model.concept_net.weight.zero_()
        model.concept_net.bias.fill_(4.0)  # s ~ 0.98 while the target is 'Very c-'
    x, y, _, _ = batch()
    out = model(x)
    out["logits"] = out["logits"].detach()
    zeros = torch.zeros(8, 6)
    loss, _ = compute_loss(model, out, y, zeros, zeros == 0, LossWeights())
    loss.backward()
    assert (model.concept_net.bias.grad > 0).all()


@pytest.mark.parametrize("tier,head", COMBOS)
def test_full_intervention_removes_dependence_on_input(tier, head):
    model = make(tier, head)
    x, _, levels, _ = batch()
    iv = Intervention(torch.ones(8, 6, dtype=torch.bool), levels)
    a, b = model(x, iv)["logits"], model(torch.randn_like(x), iv)["logits"]
    assert torch.allclose(a, b)


@pytest.mark.parametrize("tier,head", COMBOS)
def test_empty_intervention_is_identity(tier, head):
    model = make(tier, head)
    x, _, levels, _ = batch()
    iv = Intervention(torch.zeros(8, 6, dtype=torch.bool), levels)
    assert torch.equal(model(x, iv)["logits"], model(x)["logits"])


def test_linguistic_head_input_is_one_hot():
    model = make("ha", "rules")
    rep = model(batch()[0])["rep"]
    assert torch.equal(rep.sum(-1), torch.ones(8, 6)) and set(rep.unique().tolist()) <= {0.0, 1.0}


def test_hard_model_ignores_grades():
    model = make("hard", "linear")
    x = batch()[0]
    mask = torch.ones(8, 6, dtype=torch.bool)
    lo = model(x, Intervention(mask, torch.full((8, 6), 0.75)))["logits"]
    hi = model(x, Intervention(mask, torch.ones(8, 6)))["logits"]
    assert torch.equal(lo, hi)


def test_ha_and_ord2_have_equal_parameter_counts():
    count = lambda m: sum(p.numel() for p in m.parameters())
    assert count(make("ha", "rules")) == count(make("ord2", "rules"))


@pytest.mark.parametrize("mf", ["ha_gauss", "ord2_gauss"])
def test_tied_gaussian_has_two_parameters_per_feature_and_ordered_centres(mf):
    from diffha.anfis import FuzzyNet
    net = FuzzyNet(mf, 5, 3, "rules", n_rules=10)
    n_mf = sum(p.numel() for p in net.pos.parameters())
    assert n_mf == 2 * 5
    assert net.order_crossings() == 0.0
    v = net.pos()
    sig = net.tied_sigma()
    gap = v[:, 1:] - v[:, :-1]
    assert torch.allclose(sig[:, 1:-1], 0.5 * torch.minimum(gap[:, :-1], gap[:, 1:]))
    assert torch.allclose(sig[:, 0], 0.5 * gap[:, 0]) and torch.allclose(sig[:, -1], 0.5 * gap[:, -1])
    x = torch.rand(4, 5)
    m = net.memberships(x)
    assert m.shape == (4, 5, 7) and torch.isfinite(m).all()
    # membership peaks (=1) at a centre
    assert torch.allclose(net.memberships(v[:, 3].detach().unsqueeze(0))[0, torch.arange(5), 3], torch.ones(5))


@pytest.mark.parametrize("mf", ["ha_gauss", "ord2_gauss"])
def test_tied_gaussian_loss_reaches_position_parameters(mf):
    from diffha.anfis import FuzzyNet
    net = FuzzyNet(mf, 4, 3, "rules", n_rules=10)
    out = net(torch.rand(16, 4))
    torch.nn.functional.cross_entropy(out["logits"], torch.randint(0, 3, (16,))).backward()
    assert all(p.grad is not None and p.grad.abs().sum() > 0 for p in net.pos.parameters())
