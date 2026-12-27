"""Joint training on cached features with early stopping on validation accuracy."""
from __future__ import annotations

import copy
import random
from dataclasses import dataclass

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from .data import Split
from .models import CBM, BlackBox, LossWeights, ModelConfig, compute_loss


@dataclass
class HParams:
    lr: float = 1e-3
    lambda_c: float = 1.0
    lambda_ac: float = 0.01
    lambda_sp: float = 1e-3
    n_rules: int = 200
    tau: float = 1.0


@dataclass
class Spec:
    name: str
    tier: str          # ha | uniform | ord2 | soft | hard | blackbox
    head: str = "linear"
    hidden: int = 0    # black-box MLP width


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def sample_hparams(n: int, seed: int = 0) -> list[HParams]:
    """Random search space of the stage 9 design (the same draws for every model)."""
    rng = np.random.default_rng(seed)
    return [
        HParams(
            lr=float(10 ** rng.uniform(-4, -2)), lambda_c=float(10 ** rng.uniform(-3, 1)),
            lambda_ac=float(rng.choice([0.0, 0.01, 0.1])), lambda_sp=float(rng.choice([0.0, 1e-3, 1e-2])),
            n_rules=int(rng.choice([50, 200, 400])), tau=float(rng.choice([0.5, 1.0])),
        )
        for _ in range(n)
    ]


def build(spec: Spec, data: Split, n_classes: int, hp: HParams, **overrides) -> nn.Module:
    if spec.tier == "blackbox":
        return BlackBox(data.x.shape[1], n_classes, spec.hidden)
    cfg = ModelConfig(
        tier=spec.tier, head=spec.head, n_features=data.x.shape[1], n_concepts=data.levels.shape[1],
        n_classes=n_classes, n_rules=hp.n_rules, tau=hp.tau, **overrides,
    )
    return CBM(cfg)


@torch.no_grad()
def evaluate(model: nn.Module, data: Split) -> dict[str, float]:
    model.eval()
    out = model(data.x)
    metrics = {"accuracy": (out["logits"].argmax(-1) == data.y).float().mean().item()}
    if isinstance(model, CBM):
        ok = (model.concept_prediction(out) == (data.binary > 0.5)) & data.visible
        metrics["concept_accuracy"] = (ok.sum() / data.visible.sum()).item()
    return metrics


def fit(
    spec: Spec, splits: dict[str, Split], n_classes: int, hp: HParams, seed: int,
    max_epochs: int = 200, patience: int = 20, batch_size: int = 256, **overrides,
) -> tuple[nn.Module, dict[str, float]]:
    set_seed(seed)
    train, val = splits["train"], splits["val"]
    model = build(spec, train, n_classes, hp, **overrides).to(train.x.device)
    opt = torch.optim.Adam([p for p in model.parameters() if p.requires_grad], lr=hp.lr)
    weights = LossWeights(concept=hp.lambda_c, anti_collapse=hp.lambda_ac, sparse=hp.lambda_sp)
    best, best_state, best_epoch = -1.0, None, 0
    for epoch in range(max_epochs):
        model.train()
        for idx in torch.randperm(len(train.y), device=train.x.device).split(batch_size):
            out = model(train.x[idx])
            if isinstance(model, CBM):
                loss, _ = compute_loss(model, out, train.y[idx], train.levels[idx], train.visible[idx], weights)
            else:
                loss = F.cross_entropy(out["logits"], train.y[idx])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
        acc = evaluate(model, val)["accuracy"]
        if acc > best:
            best, best_state, best_epoch = acc, copy.deepcopy(model.state_dict()), epoch
        elif epoch - best_epoch >= patience:
            break
    model.load_state_dict(best_state)
    metrics = evaluate(model, val)
    metrics["best_epoch"] = best_epoch
    return model, metrics


def select(trials: list[dict], tolerance: float = 0.01) -> int:
    """Best val accuracy among trials whose concept accuracy is within `tolerance` of the best one."""
    top = max(t.get("concept_accuracy", 0.0) for t in trials)
    ok = [i for i, t in enumerate(trials) if t.get("concept_accuracy", 0.0) >= top - tolerance]
    return max(ok, key=lambda i: trials[i]["accuracy"])
