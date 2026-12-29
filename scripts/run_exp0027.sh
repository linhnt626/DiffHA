#!/bin/bash
# EXP-0027 (ADR-0027): Branch 3 on a shared classifier. Exit status not masked.
PY=${PY:-python}
cd "$(dirname "$0")/.." || exit 1
EXP=$(ls -d experiments/EXP-0027_*) || exit 1
rc=0
for key in b3_mice_protein b3_uci_har; do
  $PY -u scripts/run_branch3_shared.py --dataset "$key" --out "$EXP/runs" --splits 20 --jobs 14 >> "$EXP/runner.log" 2>&1 || { echo "FAIL $key" >&2; rc=1; }
done
touch "$EXP/ALLDONE_rc$rc"
exit $rc
