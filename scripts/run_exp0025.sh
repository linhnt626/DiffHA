#!/bin/bash
# EXP-0025 (ADR-0027): ha_gauss + ord2_gauss, kappa in {2.0,2.5,3.0}, quantile scaler. Exit status not masked.
PY=${PY:-python}
cd "$(dirname "$0")/.." || exit 1
EXP=$(ls -d experiments/EXP-0025_*) || exit 1
rc=0
for k in 2.0 2.5 3.0; do
  tag=k${k/./}
  for key in b2_wdbc b2_diabetes b2_segment b2_page_blocks b2_waveform_5000 b2_spambase b2_wall_robot_navigation b2_satimage b2_pendigits b2_magictelescope; do
    $PY -u scripts/run_branch2.py --dataset "$key" --out "$EXP/runs" --seeds 3 --jobs 20 --variants ha_gauss ord2_gauss --no-refs \
        --adr ADR-0027 --kappa "$k" --tag "$tag" >> "$EXP/runner.log" 2>&1 || { echo "FAIL $key kappa=$k" >&2; rc=1; }
  done
done
touch "$EXP/ALLDONE_rc$rc"
exit $rc
