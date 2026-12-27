#!/bin/bash
# args: EXPDIR:dataset ... run sequentially; failures are reported and reflected in the exit code
PY=/home/linhnt/miniconda3/envs/ARC_torch/bin/python
cd "$(dirname "$0")/.." || exit 1
rc=0
for spec in "$@"; do
  exp=${spec%%:*}; key=${spec##*:}
  $PY -u scripts/run_branch3.py --dataset "$key" --out "experiments/$exp/runs" --splits 20 --jobs 14 > "experiments/$exp/runner.log" 2>&1 || { echo "FAIL $exp" >&2; rc=1; }
done
exit $rc
