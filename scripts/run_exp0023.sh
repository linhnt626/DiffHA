#!/bin/bash
# EXP-0023 (ADR-0023): positive control v2. Exit status not masked.
PY=/home/linhnt/miniconda3/envs/ARC_torch/bin/python
cd "$(dirname "$0")/.." || exit 1
EXP=$(ls -d experiments/EXP-0023_*) || exit 1
rc=0
$PY -I scripts/synth_b2_v2.py >> "$EXP/runner.log" 2>&1 || { echo "FAIL synth" >&2; exit 1; }
for fam in ha ord2; do for k in 0 1 2 3 4 5 6 7 8 9; do
  $PY -u scripts/run_branch2.py --dataset "c2_${fam}_${k}" --data-dir data/processed/synth_b2v2 --out "$EXP/runs" --seeds 3 --jobs 20 \
      --variants ha ord2 uniform --no-refs --save-anchors --adr ADR-0023 --tag c >> "$EXP/runner.log" 2>&1 || { echo "FAIL $fam $k" >&2; rc=1; }
done; done
touch "$EXP/ALLDONE_rc$rc"
exit $rc
