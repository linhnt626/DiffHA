"""Post hoc descriptive companion of EXP-0028 (ADR-0030): RMS from each truth's anchors to the nearest HA anchors (theta=0.5, alpha grid) and to the nearest Ord2 anchors."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import synth_b2_v3 as S
R = S.ROOT
lv = json.loads((R / "data/processed/synth_b2v4/levels.json").read_text())
al = np.linspace(0.02, 0.98, 961); out = {}
for g in ("g0", "g1", "g2", "g3"):
    v = np.array(lv[g]["anchors"]); r = [float(np.sqrt(np.mean((v - S.ha_anchors(a)) ** 2))) for a in al]
    out[g] = {"rms_to_ha": min(r), "alpha_nearest": float(al[int(np.argmin(r))]), "rms_to_ord2": lv[g]["min_rms_to_ord2"]}
(R / "results" / "exp0028_rms_to_ha.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
