"""EXP-0002: pooled features of a frozen ImageNet ResNet-50 -> data/processed/cub_resnet50.npz."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import torch
from PIL import Image
from torch.utils.data import DataLoader, Dataset
from torchvision.models import ResNet50_Weights, resnet50

ROOT = Path(__file__).resolve().parents[1]
WEIGHTS = ResNet50_Weights.IMAGENET1K_V2


class Images(Dataset):
    def __init__(self, paths: list[Path]) -> None:
        self.paths, self.transform = paths, WEIGHTS.transforms()

    def __len__(self) -> int:
        return len(self.paths)

    def __getitem__(self, i: int) -> torch.Tensor:
        with Image.open(self.paths[i]) as im:
            return self.transform(im.convert("RGB"))


@torch.no_grad()
def main() -> None:
    rel = np.load(ROOT / "data/processed/cub_concepts.npz")["paths"]
    paths = [ROOT / "data/interim/CUB_200_2011/images" / p for p in rel]
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = resnet50(weights=WEIGHTS)
    model.fc = torch.nn.Identity()
    model.eval().to(device)
    feats = [model(x.to(device)).float().cpu().numpy()
             for x in DataLoader(Images(paths), batch_size=128, num_workers=8)]
    x = np.concatenate(feats)
    np.savez(ROOT / "data/processed/cub_resnet50.npz", x=x)
    print(x.shape, np.isfinite(x).all(), WEIGHTS)


if __name__ == "__main__":
    main()
