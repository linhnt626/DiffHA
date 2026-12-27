#!/bin/bash
# EXP-0022 (ADR-0021): part A (ha/ord2 re-run with anchors on 10 Branch-2 datasets) + part C (synthetic positive control). Exit status not masked.
PY=/home/linhnt/miniconda3/envs/ARC_torch/bin/python
cd "$(dirname "$0")/.." || exit 1
EXP=$(ls -d experiments/EXP-0022_*) || exit 1
rc=0
$PY -I scripts/synth_b2.py >> "$EXP/runner.log" 2>&1 || { echo "FAIL synth" >&2; exit 1; }
for key in b2_wdbc b2_diabetes b2_segment b2_page_blocks b2_waveform_5000 b2_spambase b2_wall_robot_navigation b2_satimage b2_pendigits b2_magictelescope; do
  $PY -u scripts/run_branch2.py --dataset "$key" --out "$EXP/runs" --seeds 3 --jobs 20 --variants ha ord2 --no-refs --save-anchors \
      --adr ADR-0021 --tag a >> "$EXP/runner.log" 2>&1 || { echo "FAIL A $key" >&2; rc=1; }
done
for fam in ha ord2; do for sd in 0 1 2 3 4 5 6 7 8 9; do
  $PY -u scripts/run_branch2.py --dataset "c_${fam}_${sd}" --data-dir data/processed/synth_b2 --out "$EXP/runs" --seeds 3 --jobs 20 \
      --variants ha ord2 --no-refs --save-anchors --adr ADR-0021 --tag c >> "$EXP/runner.log" 2>&1 || { echo "FAIL C $fam $sd" >&2; rc=1; }
done; done
exit $rc
