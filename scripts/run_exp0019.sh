#!/bin/bash
# EXP-0019 (ADR-0015): ha_gauss + ord2_gauss on the 10 Branch-2 datasets, same seeds/folds/grid. Exit status not masked.
PY=/home/linhnt/miniconda3/envs/ARC_torch/bin/python
cd "$(dirname "$0")/.." || exit 1
EXP=experiments/EXP-0019_b2_ha_gaussian
rc=0
for key in b2_wdbc b2_diabetes b2_segment b2_page_blocks b2_waveform_5000 b2_spambase b2_wall_robot_navigation b2_satimage b2_pendigits b2_magictelescope; do
  $PY -u scripts/run_branch2.py --dataset "$key" --out "$EXP/runs" --seeds 3 --jobs 20 \
      --variants ha_gauss ord2_gauss --no-refs --adr ADR-0015 >> "$EXP/runner.log" 2>&1 || { echo "FAIL $key" >&2; rc=1; }
done
exit $rc
