"""EXP-0028 (ADR-0029): groups g0 N-Ord2 (lambda=0), g1 d=0.005, g2 d=0.01 (interpolated truth), g3 N-Uniform. Frame as synth_b2_v3.
Truth anchors v(lam) = (1-lam) o* + lam h, h = HA anchors of EXP-0026 level 0.02 (alpha from levels.json), o* = nearest Ord2 point (RMS).
Output data/processed/synth_b2v4/v{g}_{k}.csv + levels.json. Seeds 4000+10g+k."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import minimize
sys.path.insert(0, str(Path(__file__).parent))
import synth_b2_v3 as S
ROOT = S.ROOT
Z = S.Z
def ord2(p): return 1 / (1 + np.exp(-(p[0] + abs(p[1]) * Z)))
def nearest_ord2(v):
    f = lambda p: float(np.sqrt(np.mean((v - ord2(p)) ** 2)))
    return min((minimize(f, x0, method="Nelder-Mead", options={"xatol": 1e-9, "fatol": 1e-12}) for x0 in ([0, 1.0], [0, .5], [.3, 1.5], [-.3, 1.])), key=lambda r: r.fun).x
def make_from(anchors, seed):
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((S.N, S.D)); import math
    s1 = 0.5 * (1 + np.vectorize(math.erf)(x[:, 0] / math.sqrt(2)))
    y = S.TABLE[np.abs(s1[:, None] - anchors[None]).argmin(1)]
    y = np.where(rng.random(S.N) < S.NOISE, rng.integers(0, 3, S.N), y)
    df = pd.DataFrame(x.astype(np.float32), columns=[f"V{i + 1}" for i in range(S.D)]); df["target"] = y
    return df
def main():
    a02 = json.loads((ROOT / "data/processed/synth_b2v3/levels.json").read_text())["0.02"]["alpha"]
    h = S.ha_anchors(a02); p = nearest_ord2(h); o = ord2(p)
    def vlam(l): return (1 - l) * o + l * h
    def solve(d):
        lo, hi = 0.0, 1.0
        for _ in range(50):
            mid = .5 * (lo + hi); (lo, hi) = (mid, hi) if S.min_rms(vlam(mid)) < d else (lo, mid)
        return .5 * (lo + hi)
    groups = {"g0": ("Ord2 truth", o), "g3": ("Uniform truth", (np.arange(7) + .5) / 7)}
    for g, d in (("g1", 0.005), ("g2", 0.01)):
        l = solve(d); groups[g] = (f"interp d={d} lam={l:.4f}", vlam(l))
    out = ROOT / "data/processed/synth_b2v4"; out.mkdir(parents=True, exist_ok=True); info = {}
    for gi, g in enumerate(("g0", "g1", "g2", "g3")):
        name, v = groups[g]
        info[g] = {"name": name, "anchors": np.round(v, 5).tolist(), "min_rms_to_ord2": S.min_rms(v), "level": gi}
        print(g, info[g])
        for k in range(10): make_from(v, 4000 + 10 * gi + k).to_csv(out / f"v{gi}_{k}.csv", index=False)
    info["ha_ref_alpha"] = a02; info["ha_ref_anchors"] = np.round(h, 5).tolist(); info["ord2_nearest_params"] = [float(p[0]), float(abs(p[1]))]
    (out / "levels.json").write_text(json.dumps(info, indent=1))
if __name__ == "__main__": main()
