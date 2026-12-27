#!/bin/bash
# Run Branch-2 EXPs listed as args "EXPDIR:datasetkey" sequentially. Exit status of the last python is not masked.
PY=/home/linhnt/miniconda3/envs/ARC_torch/bin/python
cd "$(dirname "$0")/.." || exit 1
rc=0
for spec in "$@"; do
  exp=${spec%%:*}; key=${spec##*:}
  $PY -u scripts/run_branch2.py --dataset "$key" --out "experiments/$exp/runs" --seeds 3 --jobs 15 > "experiments/$exp/runner.log" 2>&1 || { echo "FAIL $exp" >&2; rc=1; }
done
exit $rc
