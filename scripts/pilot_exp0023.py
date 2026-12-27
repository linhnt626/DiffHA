"""Pilot for the EXP-0023 design (positive control v2). Development data only (seeds 900+), results not used as evidence.
Writes synthetic CSVs for a few generator settings to data/processed/pilot_b2/."""
from __future__ import annotations
import math, sys
from pathlib import Path
import numpy as np, pandas as pd, torch
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from diffha.algebra import sqm_positions
TABLE = np.array([0, 1, 2, 1, 0, 2, 1])
def anchors(fam, p1, p2):
    if fam == "ha":
        return sqm_positions(torch.tensor(p1, dtype=torch.float64), torch.tensor(p2, dtype=torch.float64)).numpy()
    return 1 / (1 + np.exp(-(p1 + p2 * np.linspace(-3, 3, 7))))
def make(fam, p1, p2, n, d, noise, seed):
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((n, d))
    s1 = 0.5 * (1 + np.vectorize(math.erf)(x[:, 0] / math.sqrt(2)))
    y = TABLE[np.abs(s1[:, None] - anchors(fam, p1, p2)[None]).argmin(1)]
    y = np.where(rng.random(n) < noise, rng.integers(0, 3, n), y)
    df = pd.DataFrame(x.astype(np.float32), columns=[f"V{i+1}" for i in range(d)]); df["target"] = y; return df
if __name__ == "__main__":
    out = ROOT / "data" / "processed" / "pilot_b2"; out.mkdir(parents=True, exist_ok=True)
    for d in (1, 2, 8):
        for n in (4000, 16000):
            for fam, p1, p2 in (("ha", 0.5, 0.8), ("ord2", 0.0, 1.15)):
                make(fam, p1, p2, n, d, 0.02, 900).to_csv(out / f"p_{fam}_d{d}_n{n}.csv", index=False)
    print(sorted(p.name for p in out.glob("*.csv")))
