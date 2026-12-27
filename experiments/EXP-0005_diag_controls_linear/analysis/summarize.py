"""Summary of EXP-0005 with EXP-0003/0004 references (run from the project root)."""
import json, sys
import numpy as np
sys.path.insert(0, "src")
from diffha import stats

E5, E4, E3 = ("experiments/EXP-0005_diag_controls_linear/runs", "experiments/EXP-0004_diag_linear_head/runs",
              "experiments/EXP-0003_m1_gate_cub_val/runs")
runs = {"ub_l": f"{E5}/ub_l_bin", "ord2_l": f"{E5}/ord2_l_bin", "diffha_l": f"{E4}/diffha_l_bin", "soft": f"{E3}/soft_bin"}
out, per_image = {"split": "cub_val", "seeds": 5, "exploratory": True}, {}
for name, d in runs.items():
    z = [np.load(f"{d}/seed{s}_val.npz") for s in range(5)]
    m = [json.loads(str(x["metrics"])) for x in z]
    per_image[name] = np.mean([x["correct"].astype(float) for x in z], 0)
    out[name] = {"accuracy": [float(x["correct"].mean()) for x in z],
                 "curve_rand_binary": np.mean([x["curve_rand_binary"].mean(0) for x in z], 0).tolist(),
                 **{k: float(np.mean([a[k] for a in m])) for k in ("concept_accuracy", "ois_scalar", "macro_f1")}}
for a, b in [("diffha_l", "ub_l"), ("diffha_l", "ord2_l"), ("ord2_l", "ub_l"), ("diffha_l", "soft"), ("ord2_l", "soft"), ("ub_l", "soft")]:
    out[f"{a}_minus_{b}"] = stats.paired_bootstrap(per_image[a], per_image[b])
json.dump(out, open("experiments/EXP-0005_diag_controls_linear/summary/experiment_summary.json", "w"), indent=2)
for k, v in out.items():
    if isinstance(v, dict) and "accuracy" in v:
        c = v["curve_rand_binary"]; print(k, round(np.mean(v["accuracy"]), 4), round(np.std(v["accuracy"]), 4), "interv", [round(c[i], 3) for i in (0, 7, 14, 21, -1)], round(v["ois_scalar"], 3))
    elif isinstance(v, dict) and "diff" in v:
        print(k, round(v["diff"], 4), [round(x, 4) for x in v["ci95"]])
