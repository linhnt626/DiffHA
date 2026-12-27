#!/bin/bash
# EXP-0020: do nhay kappa (khám phá) cho ha_gauss/ord2_gauss tren pendigits. kappa=0.5 la EXP-0019. Exit status khong bi che.
PY=/home/linhnt/miniconda3/envs/ARC_torch/bin/python
cd "$(dirname "$0")/.." || exit 1
EXP=experiments/EXP-0020_b2_kappa_sensitivity
rc=0
for k in 0.3 0.7; do
  tag=k${k/./}
  $PY -u scripts/run_branch2.py --dataset b2_pendigits --out "$EXP/runs" --seeds 3 --jobs 20 \
      --variants ha_gauss ord2_gauss --no-refs --adr ADR-0017 --kappa "$k" --tag "$tag" >> "$EXP/runner.log" 2>&1 || { echo "FAIL kappa=$k" >&2; rc=1; }
done
exit $rc
