"""EXP-0001: kiểm chứng đại số của tầng HA (gradcheck/thứ tự/cận eps^3) và đóng gói thành EXP.

Ba phần: (1) quét lưới (theta, alpha) mịn ở float64 với nhiều eps, so khoảng cách nhỏ nhất với eps^3;
(2) chạy bộ pytest (junit xml); (3) đọc tỉ lệ đảo thứ tự của HA trên 10 tập từ m2_analysis.json (EXP-0006..0015).
"""
import json, subprocess, sys, xml.etree.ElementTree as ET
from pathlib import Path
import torch
from diffha import algebra

ROOT = Path(__file__).resolve().parent.parent
EXP = ROOT / "experiments" / "EXP-0001_ha_layer_unit"
out = {"experiment": "EXP-0001", "protocol": "ADR-0004 mục 8 (đóng gói sau EXP-0003..0018)"}

# (1) quét lưới
sweep = []
for eps in (0.01, 0.02, 0.05, 0.1, 0.2):
    g = torch.linspace(eps, 1 - eps, 201, dtype=torch.float64)
    th, al = torch.meshgrid(g, g, indexing="ij")
    v = algebra.sqm_positions(th.reshape(-1), al.reshape(-1))
    gaps = torch.cat([v[:, :1], v.diff(dim=-1), 1 - v[:, -1:]], dim=-1)
    mn = gaps.min().item()
    sweep.append({"eps": eps, "points": int(v.shape[0]), "min_gap": mn, "eps_cubed": eps**3,
                  "ratio_min_gap_over_eps3": mn / eps**3, "strictly_ordered": bool((v.diff(dim=-1) > 0).all()),
                  "in_unit_interval": bool((v > 0).all() and (v < 1).all()), "bound_holds": mn >= eps**3 - 1e-12})
out["eps_sweep_float64"] = sweep
out["eps_bound_all_hold"] = all(s["bound_holds"] and s["strictly_ordered"] for s in sweep)

# (2) pytest
junit = EXP / "runs" / "main" / "junit.xml"
r = subprocess.run([sys.executable, "-m", "pytest", "tests", "-q", f"--junitxml={junit}"], cwd=ROOT,
                   capture_output=True, text=True)
(EXP / "logs" / "pytest.log").write_text(r.stdout + "\n--- stderr ---\n" + r.stderr)
root = ET.parse(junit).getroot()
ts = root if root.tag == "testsuite" else root.find("testsuite")
out["pytest"] = {"exit_code": r.returncode, "tests": int(ts.get("tests")), "failures": int(ts.get("failures")),
                 "errors": int(ts.get("errors")), "skipped": int(ts.get("skipped"))}

# (3) đảo thứ tự trên 10 tập (đã đo ở EXP-0006..0015)
m2 = json.load(open(ROOT / "experiments" / "analysis_branch2" / "m2_analysis.json"))
cr = {d: {v: m2["per_dataset"][d][v]["crossings"] for v in ("ha", "ord2", "gauss")} for d in m2["per_dataset"]}
out["order_crossing_rate_10_datasets"] = cr
out["order_crossing_ha_max"] = max(c["ha"] for c in cr.values())
out["order_crossing_gauss_mean"] = m2["mean_crossings_gauss"]
out["passed"] = bool(out["eps_bound_all_hold"] and r.returncode == 0 and out["order_crossing_ha_max"] == 0.0)
(EXP / "summary" / "experiment_summary.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
print(json.dumps({k: out[k] for k in ("eps_bound_all_hold", "pytest", "order_crossing_ha_max", "order_crossing_gauss_mean", "passed")}, indent=1))
sys.exit(0 if out["passed"] else 1)
