"""EXP-0026 (ADR-0027): MDE-curve datasets. Same frame as synth_b2_v2 (D=8, N=4000, label noise 2%, one informative feature),
HA truth theta=0.5 with alpha chosen by bisection so that min over Ord2 (a, slope) of RMS(HA anchors - Ord2 anchors) equals d.
Levels d in {0.02, 0.04, 0.06, 0.08}; 10 sets per level, generator seed 3000 + 10*level + k.
Output: data/processed/synth_b2v3/m{level}_{k}.csv and levels.json (alpha, achieved RMS, or 'unreachable')."""
from __future__ import annotations
import json, math, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
TABLE = np.array([0, 1, 2, 1, 0, 2, 1])
N, D, NOISE = 4000, 8, 0.02
LEVELS = (0.02, 0.04, 0.06, 0.08)
Z = np.linspace(-3.0, 3.0, 7)
def ha_anchors(alpha: float) -> np.ndarray:
    import torch
    from diffha.algebra import sqm_positions
    return sqm_positions(torch.tensor(0.5, dtype=torch.float64), torch.tensor(alpha, dtype=torch.float64)).numpy()
def min_rms(v: np.ndarray) -> float:
    from scipy.optimize import minimize
    f = lambda p: float(np.sqrt(np.mean((v - 1 / (1 + np.exp(-(p[0] + abs(p[1]) * Z)))) ** 2)))
    best = min((minimize(f, x0, method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-10}) for x0 in ([0, 1.0], [0, 0.5], [0.3, 1.5], [-0.3, 1.0])), key=lambda r: r.fun)
    return float(best.fun)
def solve(d: float, lo: float = 0.5, hi: float = 0.95) -> float | None:
    g = lambda a: min_rms(ha_anchors(a)) - d
    if g(lo) > 0 or g(hi) < 0: return None
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if g(mid) < 0 else (lo, mid)
    return 0.5 * (lo + hi)
def make(alpha: float, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((N, D))
    s1 = 0.5 * (1 + np.vectorize(math.erf)(x[:, 0] / math.sqrt(2)))
    y = TABLE[np.abs(s1[:, None] - ha_anchors(alpha)[None]).argmin(1)]
    y = np.where(rng.random(N) < NOISE, rng.integers(0, 3, N), y)
    df = pd.DataFrame(x.astype(np.float32), columns=[f"V{i + 1}" for i in range(D)]); df["target"] = y
    return df
def main() -> None:
    out = ROOT / "data" / "processed" / "synth_b2v3"; out.mkdir(parents=True, exist_ok=True)
    info = {}
    for li, d in enumerate(LEVELS):
        a = solve(d)
        if a is None:
            info[str(d)] = "unreachable"; print(d, "unreachable"); continue
        info[str(d)] = {"alpha": a, "rms_achieved": min_rms(ha_anchors(a)), "anchors": np.round(ha_anchors(a), 4).tolist(), "level": li}
        print(d, info[str(d)])
        for k in range(10): make(a, 3000 + 10 * li + k).to_csv(out / f"m{li}_{k}.csv", index=False)
    (out / "levels.json").write_text(json.dumps(info, indent=1))
if __name__ == "__main__": main()
