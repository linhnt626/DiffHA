"""Tune (val) then train 5 seeds of one model; save per-image results for the gate analysis.

    python scripts/run_cbm.py --model diffha --regime bin --out experiments/EXP-0003_*/runs
The CUB test split is only touched with --eval test (EXP-0004), never for the M1 gate.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from dataclasses import asdict
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import f1_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from diffha import data as D  # noqa: E402
from diffha.intervention import intervention_curve  # noqa: E402
from diffha.leakage import niche_impurity, oracle_impurity, purity_matrix  # noqa: E402
from diffha.train import HParams, Spec, evaluate, fit, sample_hparams, select  # noqa: E402
from runmeta import sha256_file, write_run_meta  # noqa: E402

N_CLASSES = 200
MODELS = {
    "diffha": Spec("diffha", "ha", "rules"),
    "diffha_l": Spec("diffha_l", "ha", "linear"),
    "ub": Spec("ub", "uniform", "rules"),
    "ub_l": Spec("ub_l", "uniform", "linear"),
    "ord2": Spec("ord2", "ord2", "rules"),
    "ord2_l": Spec("ord2_l", "ord2", "linear"),
    "soft": Spec("soft", "soft"),
    "hard": Spec("hard", "hard"),
    "random": Spec("random", "ha", "rules"),  # DiffHA trained on random class codes
    "blackbox": Spec("blackbox", "blackbox"),
    "blackbox_mlp": Spec("blackbox_mlp", "blackbox", hidden=512),
}


def fingerprint(args) -> dict:
    """Everything that must be unchanged for earlier results in the same folder to be reused."""
    code = hashlib.sha256()
    for f in sorted((ROOT / "src/diffha").glob("*.py")) + [Path(__file__)]:
        code.update(f.read_bytes())
    return {"trials": args.trials, "max_epochs": args.max_epochs, "leakage": not args.no_leakage,
            "code": code.hexdigest(),
            "data": [sha256_file(ROOT / "data/processed" / n) for n in ("cub_concepts.npz", "cub_resnet50.npz")]}


def require_same(stored: str | dict, current: dict, path: Path) -> None:
    stored = json.loads(stored) if isinstance(stored, str) else stored
    if stored != current:
        raise SystemExit(f"{path} was produced with other code, data or arguments; use a new --out folder")


def write_atomic(path: Path, writer) -> None:
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "wb") as f:
        writer(f)
    os.replace(tmp, path)


@torch.no_grad()
def representations(model, split) -> dict[str, np.ndarray]:
    """Concept representations for the two leakage views of the design (section 5)."""
    model.eval()
    out = model(split.x)
    tier = model.cfg.tier
    if tier in ("soft", "hard"):
        views = {"head": out["rep"], "scalar": out["rep"]}
        if tier == "soft":
            views["scalar_q7"] = ((out["s"] * 7).floor().clamp(0, 6) + 0.5) / 7
    else:
        views = {"head": out["rep"], "scalar": (out["rep"] * out["v"]).sum(-1)}
    return {k: v.float().cpu().numpy() for k, v in views.items()}


def leakage(model, split, device: str, seed: int) -> dict[str, float]:
    c = split.binary.cpu().numpy()
    oracle = purity_matrix(c, c, seed=seed, device=device)
    res = {"nis_oracle": niche_impurity(c, c, seed=seed), "ois_oracle": 0.0}
    for view, rep in representations(model, split).items():
        res[f"ois_{view}"] = oracle_impurity(rep, c, oracle=oracle, seed=seed, device=device)
        res[f"nis_{view}"] = niche_impurity(rep, c, seed=seed)
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=sorted(MODELS))
    ap.add_argument("--regime", required=True, choices=["bin", "grad"])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--eval", default="val", choices=["val", "test"])
    ap.add_argument("--trials", type=int, default=20)
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--max-epochs", type=int, default=200)
    ap.add_argument("--no-leakage", action="store_true")
    args = ap.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    splits, groups = D.load_cub(ROOT, args.regime)
    splits = {k: v.to(device) for k, v in splits.items()}
    if args.model == "random":
        splits = D.random_concepts(splits, N_CLASSES, seed=0)
    spec = MODELS[args.model]
    run = args.out / f"{args.model}_{args.regime}"
    run.mkdir(parents=True, exist_ok=True)

    fp = fingerprint(args)
    # ARC layout wants both files per run directory (per-seed run_meta is written below).
    write_run_meta(run, repo_dir=ROOT)
    (run / "config.snapshot.yaml").write_text(json.dumps({"run": run.name, "eval": args.eval, "fingerprint": fp}, indent=2))
    tune_file = run / "tune.json"
    if tune_file.exists():
        tune = json.loads(tune_file.read_text())
        require_same(tune.get("fingerprint", {}), fp, tune_file)
    else:
        trials = []
        for i, hp in enumerate(sample_hparams(args.trials)):
            _, m = fit(spec, splits, N_CLASSES, hp, seed=0, max_epochs=args.max_epochs)
            trials.append({**asdict(hp), **m})
            print(f"trial {i}: {m}", flush=True)
        tune = {"trials": trials, "selected": select(trials), "fingerprint": fp}
        write_atomic(tune_file, lambda f: f.write(json.dumps(tune, indent=1).encode()))
    best = tune["trials"][tune["selected"]]
    hp = HParams(**{k: best[k] for k in asdict(HParams())})

    target = splits[args.eval]
    for seed in range(args.seeds):
        result = run / f"seed{seed}_{args.eval}.npz"
        if result.exists():
            with np.load(result) as z:
                require_same(str(z["fingerprint"]), fp, result)
            continue
        write_run_meta(run / f"seed{seed}_{args.eval}", seed=seed, repo_dir=ROOT)
        model, _ = fit(spec, splits, N_CLASSES, hp, seed=seed, max_epochs=args.max_epochs)
        metrics = evaluate(model, target)
        with torch.no_grad():
            model.eval()
            pred = model(target.x)["logits"].argmax(-1)
        arrays = {"correct": (pred == target.y).cpu().numpy(), "pred": pred.cpu().numpy(),
                  "y": target.y.cpu().numpy()}
        if spec.tier != "blackbox":
            for policy in ("rand", "ucp"):
                for kind in ("binary",) if spec.tier == "hard" else ("binary", "graded"):
                    arrays[f"curve_{policy}_{kind}"] = intervention_curve(
                        model, target, groups, policy, kind, seed=seed)
            if not args.no_leakage:
                metrics.update(leakage(model, target, device, seed))
        metrics["macro_f1"] = float(f1_score(arrays["y"], arrays["pred"], average="macro"))
        if spec.head == "rules":
            with torch.no_grad():
                out = model(target.x)
                active = out["w"] > 0
                metrics["active_rules"] = active.sum(1).float().mean().item()
                length = (out["pi"] > 0).sum(1).float()
                metrics["rule_length"] = ((active.float() @ length) / active.sum(1)).mean().item()
        if spec.tier in ("ha", "uniform", "ord2"):
            with torch.no_grad():
                arrays["term_share"] = model(target.x)["rep"].mean((0, 1)).cpu().numpy()
        arrays["metrics"] = np.array(json.dumps(metrics))
        arrays["fingerprint"] = np.array(json.dumps(fp))
        arrays["hparams"] = np.array(json.dumps(asdict(hp)))
        write_atomic(result, lambda f: np.savez_compressed(f, **arrays))
        print(f"seed {seed}: {metrics}", flush=True)


if __name__ == "__main__":
    main()
