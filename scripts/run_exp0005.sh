#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-/home/linhnt/miniconda3/envs/ARC_torch/bin/python}
EXP=$(ls -d experiments/EXP-0005*)
for m in ub_l ord2_l; do
  echo "$(date '+%F %T') start $m"
  "$PY" -u scripts/run_cbm.py --model $m --regime bin --out "$EXP/runs" --eval val >>"$EXP/logs/${m}_bin.log" 2>&1
  echo "$(date '+%F %T') done $m"
done
