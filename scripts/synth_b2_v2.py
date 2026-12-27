"""EXP-0023 (ADR-0023): positive-control datasets v2. D=8, N=4000, label noise 2%, only feature 1 informative.
HA truth (theta=0.5, alpha=0.8); Ord2 truth (a=0, slope 1.15). 10 sets per family, generator seeds 2000..2009.
Output: data/processed/synth_b2v2/c2_{ha,ord2}_{k}.csv"""
from __future__ import annotations
import math, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
TABLE = np.array([0, 1, 2, 1, 0, 2, 1])
N, D, NOISE = 4000, 8, 0.02
def anchors(family: str) -> np.ndarray:
    import torch
    from diffha.algebra import sqm_positions
    if family == "ha":
        return sqm_positions(torch.tensor(0.5, dtype=torch.float64), torch.tensor(0.8, dtype=torch.float64)).numpy()
    return 1.0 / (1.0 + np.exp(-(0.0 + 1.15 * np.linspace(-3.0, 3.0, 7))))
def make(family: str, k: int) -> pd.DataFrame:
    rng = np.random.default_rng(2000 + k + (100 if family == "ord2" else 0))
    x = rng.standard_normal((N, D))
    s1 = 0.5 * (1 + np.vectorize(math.erf)(x[:, 0] / math.sqrt(2)))
    y = TABLE[np.abs(s1[:, None] - anchors(family)[None]).argmin(1)]
    y = np.where(rng.random(N) < NOISE, rng.integers(0, 3, N), y)
    df = pd.DataFrame(x.astype(np.float32), columns=[f"V{i + 1}" for i in range(D)]); df["target"] = y
    return df
def main() -> None:
    out = ROOT / "data" / "processed" / "synth_b2v2"; out.mkdir(parents=True, exist_ok=True)
    for fam in ("ha", "ord2"):
        print(fam, np.round(anchors(fam), 3).tolist())
        for k in range(10): make(fam, k).to_csv(out / f"c2_{fam}_{k}.csv", index=False)
    print("written", len(list(out.glob("*.csv"))))
if __name__ == "__main__": main()
