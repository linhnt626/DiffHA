#!/usr/bin/env bash
# Tai lap bai bao 1 tu cac thi nghiem da dong bang: sinh bang/hinh/so, build PDF, validate.
# Chay: bash scripts/reproduce_paper1.sh   (can env ARC_torch va TinyTeX trong PATH)
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-/home/linhnt/miniconda3/envs/ARC_torch/bin/python}
VALIDATE=${VALIDATE:-../../scripts/arc_project.py}
export PATH="$HOME/.local/bin:$PATH"
"$PY" -I scripts/generate_paper1_artifacts.py
( cd paper/n1/draft
  pdflatex -interaction=nonstopmode -halt-on-error main.tex >build.log 2>&1
  bibtex main >>build.log 2>&1
  pdflatex -interaction=nonstopmode -halt-on-error main.tex >>build.log 2>&1
  pdflatex -interaction=nonstopmode -halt-on-error main.tex >build_last.log 2>&1
  cat build_last.log >>build.log
  if grep -q "undefined" build_last.log; then echo "LOI: tham chieu/trich dan chua dinh nghia (xem paper/n1/draft/build_last.log)" >&2; exit 1; fi )
"$PY" "$VALIDATE" validate .
echo "reproduce_paper1: OK"
