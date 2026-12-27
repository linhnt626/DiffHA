# DiffHA: a pre-specified audit of a differentiable hedge-algebra layer

Code, decision records and frozen experiment summaries for the paper
"Does a hedge-algebra front end help? A pre-specified empirical audit of a differentiable hedge-algebra layer in concept bottlenecks, neuro-fuzzy classifiers and conformal prediction"
(T.-L. Nguyen, T.-D. Nguyen; under review).

## Layout
- `src/diffha/` differentiable hedge-algebra layer, rule head, audit utilities; `tests/` unit tests (gradcheck, anchor-gap bound).
- `scripts/` entry points: `run_branch2.py`, `run_branch3.py`, `run_cbm.py`, per-experiment `run_exp*.sh` and `analyze_*.py`, `generate_paper1_artifacts.py` (tables, figures and number macros from frozen summaries; run `python scripts/generate_paper1_artifacts.py`).
- `experiments/EXP-NNNN_*/` 23 experiments (`exp.yaml`, `exp.lock.yaml` with file hashes, `summary/experiment_summary.json`, per-run results). Frozen experiments are not edited; a changed setting is a new experiment.
- `docs/decisions/` architecture decision records (go/kill rules and results, written before and after the runs); `docs/design/` design notes frozen at gate 9; `docs/proofs/` anchor-gap bound.
- `data/DATA_MANIFEST.yaml` dataset sources, licences and splits. Raw data are not redistributed; fetch them from the sources listed (UCI/OpenML, CUB-200-2011, UCI HAR, Mice Protein). The Pima Indians Diabetes set has no authoritative licence statement (`docs/licenses/`).
- `results/` generated tables, figures and `numbers.tex`.

## Environment
Python 3.12.0, PyTorch 2.5.1, scikit-learn 1.8.0, XGBoost 3.2.0 (`environment.lock.txt`). All runs used a 40-core CPU.

## Notes
The experiments were run in an internal git repository; commit hashes recorded in some run metadata refer to that history, which is not published. Earlier experiments have partial provenance, as stated in the paper.

## Licence
MIT (see `LICENSE`). Datasets keep their own licences.

Scripts read the interpreter from the `PY` environment variable (default `python`). The frozen experiment folders keep their original logs and code snapshots unchanged so that their recorded file hashes stay valid; these contain absolute paths of the machine where they were run.
