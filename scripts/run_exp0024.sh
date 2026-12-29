#!/bin/bash
# EXP-0024 (ADR-0027): scaler in {minmax,robust}, 10 Branch-2 datasets, ha/ord2/uniform/gauss. Exit status not masked.
PY=${PY:-python}
cd "$(dirname "$0")/.." || exit 1
EXP=$(ls -d experiments/EXP-0024_*) || exit 1
rc=0
for sc in minmax robust; do
  for key in b2_wdbc b2_diabetes b2_segment b2_page_blocks b2_waveform_5000 b2_spambase b2_wall_robot_navigation b2_satimage b2_pendigits b2_magictelescope; do
    $PY -u scripts/run_branch2.py --dataset "$key" --out "$EXP/runs" --seeds 3 --jobs 20 --variants ha ord2 uniform gauss --no-refs \
        --adr ADR-0027 --scaler "$sc" --tag "$sc" >> "$EXP/runner.log" 2>&1 || { echo "FAIL $key $sc" >&2; rc=1; }
  done
done
touch "$EXP/ALLDONE_rc$rc"
exit $rc
