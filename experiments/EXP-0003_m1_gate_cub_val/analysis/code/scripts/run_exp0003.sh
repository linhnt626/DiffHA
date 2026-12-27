#!/usr/bin/env bash
# EXP-0003: seven model/regime runs on CUB val, then the M1 gate. Re-running resumes finished seeds.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-/home/linhnt/miniconda3/envs/ARC_torch/bin/python}
EXP=experiments/EXP-0003_m1_gate_cub_val
mkdir -p "$EXP/logs"
for run in diffha:bin soft:bin random:bin diffha:grad ub:grad hard:grad ord2:grad; do
  m=${run%:*}; g=${run#*:}
  echo "$(date '+%F %T') start $m $g"
  "$PY" -u scripts/run_cbm.py --model "$m" --regime "$g" --out "$EXP/runs" --eval val >>"$EXP/logs/${m}_$g.log" 2>&1
  echo "$(date '+%F %T') done $m $g"
done
"$PY" scripts/gate_m1.py --exp "$EXP"
echo "$(date '+%F %T') gate done"
