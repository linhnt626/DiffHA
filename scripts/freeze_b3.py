"""Write summary + code snapshot for a finished Branch-3 EXP (args: exp dir, dataset key)."""
import json, shutil, sys
from pathlib import Path
exp, key = Path(sys.argv[1]), sys.argv[2]
an = json.load(open("experiments/analysis_branch3/m3_analysis.json"))
s = {"dataset": key, "protocol": "ADR-0012, 20 subject-disjoint splits", "analysis": an[key]}
(exp/"summary").mkdir(exist_ok=True); json.dump(s, open(exp/"summary/experiment_summary.json", "w"), indent=2)
(exp/"analysis/code").mkdir(parents=True, exist_ok=True)
for f in ("scripts/run_branch3.py", "scripts/analyze_branch3.py", "scripts/pilot_branch2.py", "scripts/pilot_branch3.py", "scripts/run_exp_b3.sh"):
    shutil.copy(f, exp/"analysis/code")
shutil.copytree("src/diffha", exp/"analysis/code/diffha", dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
shutil.copy("experiments/analysis_branch3/m3_analysis.json", exp/"analysis/m3_analysis.json")
(exp/"README.md").write_text(f"# {exp.name}\n\nGiao thức ADR-0012 trên {key}, 20 lần chia chủ thể. Kết luận G1/G2 và quyết định M3 chỉ có nghĩa trên tổng hợp hai tập: xem analysis/m3_analysis.json và ADR-0013.\n")
