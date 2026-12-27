"""CUB cached features and concept labels for the two label regimes of the stage 9 design."""
from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import torch
from torch import Tensor

SPLITS = {"train": 0, "val": 1, "test": 2}


@dataclass
class Split:
    x: Tensor
    y: Tensor
    levels: Tensor   # training target in {0, .25, .5, .75, 1}
    visible: Tensor  # bool: concept loss and intervention apply
    binary: Tensor   # binary concept ground truth (0/1)
    graded: Tensor   # ground truth used by graded intervention

    def to(self, device: str) -> "Split":
        return Split(**{k: v.to(device) for k, v in vars(self).items()})


def load_cub(root: Path, regime: str) -> tuple[dict[str, Split], np.ndarray]:
    """regime 'bin': class-level binary labels; 'grad': per-image certainty levels."""
    if regime not in ("bin", "grad"):
        raise ValueError(regime)
    c = np.load(root / "data/processed/cub_concepts.npz")
    x = np.load(root / "data/processed/cub_resnet50.npz")["x"]
    if regime == "bin":
        levels, visible, binary = c["c_bin"], np.ones_like(c["visible"]), c["c_bin"]
    else:
        levels, visible, binary = c["c_levels"], c["visible"], c["present"].astype(np.float32)
    out = {}
    for name, code in SPLITS.items():
        i = c["split"] == code
        out[name] = Split(
            torch.from_numpy(x[i]), torch.from_numpy(c["y"][i]).long(), torch.from_numpy(levels[i]).float(),
            torch.from_numpy(visible[i]).bool(), torch.from_numpy(binary[i]).float(),
            torch.from_numpy(levels[i]).float(),
        )
    return out, c["groups"]


def random_concepts(splits: dict[str, Split], n_classes: int, seed: int) -> dict[str, Split]:
    """Control: replace concept labels by a random binary code per class."""
    gen = torch.Generator().manual_seed(seed)
    m = splits["train"].levels.shape[1]
    share = splits["train"].binary.mean().item()
    code = (torch.rand(n_classes, m, generator=gen) < share).float()
    out = {}
    for name, s in splits.items():
        c = code[s.y.cpu()].to(s.x.device)
        out[name] = replace(s, levels=c, binary=c, graded=c, visible=torch.ones_like(s.visible))
    return out


def drop_concepts(splits: dict[str, Split], groups: np.ndarray, keep_share: float, seed: int):
    """Control: keep a random subset of concepts (incomplete concept set)."""
    m = splits["train"].levels.shape[1]
    idx = np.sort(np.random.default_rng(seed).permutation(m)[: int(round(m * keep_share))])
    t = torch.from_numpy(idx)
    out = {
        name: replace(s, **{f: getattr(s, f)[:, t.to(s.x.device)] for f in ("levels", "visible", "binary", "graded")})
        for name, s in splits.items()
    }
    return out, groups[idx]
