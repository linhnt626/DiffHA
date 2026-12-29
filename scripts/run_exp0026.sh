#!/bin/bash
# EXP-0026 (ADR-0027): MDE curve, HA truth at 4 anchor-separation levels. Exit status not masked.
PY=${PY:-python}
cd "$(dirname "$0")/.." || exit 1
EXP=$(ls -d experiments/EXP-0026_*) || exit 1
rc=0
$PY -I scripts/synth_b2_v3.py >> "$EXP/runner.log" 2>&1 || { echo "FAIL synth" >&2; exit 1; }
for lv in 0 1 2 3; do for k in 0 1 2 3 4 5 6 7 8 9; do
  [ -f "data/processed/synth_b2v3/m${lv}_${k}.csv" ] || continue
  $PY -u scripts/run_branch2.py --dataset "m${lv}_${k}" --data-dir data/processed/synth_b2v3 --out "$EXP/runs" --seeds 3 --jobs 20 \
      --variants ha ord2 uniform --no-refs --save-anchors --adr ADR-0027 --tag m >> "$EXP/runner.log" 2>&1 || { echo "FAIL $lv $k" >&2; rc=1; }
done; done
touch "$EXP/ALLDONE_rc$rc"
exit $rc
