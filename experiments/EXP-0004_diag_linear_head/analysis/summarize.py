"""Summary of EXP-0004 and the two EXP-0003 runs it is compared with (run from the project root)."""
import json, sys
import numpy as np
sys.path.insert(0, "src")
from diffha import stats

B = "experiments/EXP-0003_m1_gate_cub_val/runs"
E = "experiments/EXP-0004_diag_linear_head"
runs = {"diffha_l": f"{E}/runs/diffha_l_bin", "diffha": f"{B}/diffha_bin", "soft": f"{B}/soft_bin"}
out, per_image = {"split": "cub_val", "seeds": 5, "exploratory": True}, {}
for name, d in runs.items():
    z = [np.load(f"{d}/seed{s}_val.npz") for s in range(5)]
    m = [json.loads(str(x["metrics"])) for x in z]
    per_image[name] = np.mean([x["correct"].astype(float) for x in z], 0)
    out[name] = {"accuracy": [float(x["correct"].mean()) for x in z],
                 "curve_rand_binary": np.mean([x["curve_rand_binary"].mean(0) for x in z], 0).tolist(),
                 **{k: float(np.mean([a[k] for a in m])) for k in ("concept_accuracy", "ois_scalar", "macro_f1")}}
out["diffha_l_minus_soft"] = stats.paired_bootstrap(per_image["diffha_l"], per_image["soft"], margin=0.03)
json.dump(out, open(f"{E}/summary/experiment_summary.json", "w"), indent=2)
