"""EXP-0022 part C (ADR-0021, design stage9_exp0022 section 1): synthetic positive-control datasets.
Feature 1 carries a 7-term concept whose true anchors follow either the HA family (theta=0.25, alpha=0.70) or the
Ord2 family (a=0.8, softplus(b)=0.45); label = fixed non-monotone table of the nearest term, 5% label noise; features 2..8 pure noise.
10 sets per family (seed 0..9), n=4000. Output: data/processed/synth_b2/c_{ha,ord2}_{seed}.csv (deterministic)."""
from __future__ import annotations
import math
import sys
from pathlib import Path
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
TABLE = np.array([0, 1, 2, 1, 0, 2, 1])
N, D, NOISE = 4000, 8, 0.05
def anchors(family: str) -> np.ndarray:
    import torch
    from diffha.algebra import sqm_positions
    if family == "ha":
        return sqm_positions(torch.tensor(0.25, dtype=torch.float64), torch.tensor(0.70, dtype=torch.float64)).numpy()
    z = np.linspace(-3.0, 3.0, 7)
    return 1.0 / (1.0 + np.exp(-(0.8 + 0.45 * z)))
def make(family: str, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(1000 * (family == "ord2") + seed)
    x = rng.standard_normal((N, D))
    s1 = 0.5 * (1.0 + np.vectorize(math.erf)(x[:, 0] / math.sqrt(2.0)))  # uniform marginal, like the quantile transform
    term = np.abs(s1[:, None] - anchors(family)[None, :]).argmin(1)
    y = TABLE[term]
    flip = rng.random(N) < NOISE
    y = np.where(flip, rng.integers(0, 3, N), y)
    df = pd.DataFrame(x.astype(np.float32), columns=[f"V{i + 1}" for i in range(D)])
    df["target"] = y
    return df
def main() -> None:
    out = ROOT / "data" / "processed" / "synth_b2"; out.mkdir(parents=True, exist_ok=True)
    for fam in ("ha", "ord2"):
        print(fam, np.round(anchors(fam), 3).tolist())
        for sd in range(10):
            make(fam, sd).to_csv(out / f"c_{fam}_{sd}.csv", index=False)
    print("written", len(list(out.glob("*.csv"))))
if __name__ == "__main__":
    main()
