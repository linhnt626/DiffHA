"""M1 gate (stage 9 design, sections 6-7; ADR-0006 choices A and B) from the runs of EXP-0003 -> summary/experiment_summary.json."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from diffha import stats  # noqa: E402
from diffha.intervention import delta_area  # noqa: E402


def load(runs: Path, model: str, regime: str, seeds: int, smoke: bool) -> list[dict]:
    out = []
    for s in range(seeds):
        with np.load(runs / f"{model}_{regime}" / f"seed{s}_val.npz") as z:
            d = {k: z[k] for k in z.files}
        d["metrics"] = json.loads(str(d["metrics"]))
        fp = json.loads(str(d["fingerprint"]))
        if not smoke and (fp["trials"], fp["max_epochs"]) != (20, 200):
            raise SystemExit(f"{model}_{regime}: not a full run ({fp['trials']} trials, {fp['max_epochs']} epochs)")
        out.append(d)
    return out


def per_image(results: list[dict], fn) -> np.ndarray:
    return np.mean([fn(r) for r in results], axis=0)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", type=Path, required=True)
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--smoke", action="store_true", help="accept shortened runs (pipeline check only)")
    args = ap.parse_args()
    runs = args.exp / "runs"
    r = {(m, g): load(runs, m, g, args.seeds, args.smoke)
         for m, g in [("diffha", "bin"), ("soft", "bin"), ("diffha", "grad"), ("ub", "grad"),
                      ("hard", "grad"), ("ord2", "grad"), ("random", "bin")]}
    reference = r[("diffha", "bin")][0]["y"]
    assert all(np.array_equal(d["y"], reference) for v in r.values() for d in v), "runs differ in eval images"
    correct = lambda res: per_image(res, lambda d: d["correct"].astype(float))
    area = lambda kind: lambda d: delta_area(d[f"curve_rand_{kind}"])

    # Trapezoid area of the accuracy curve itself (not the gain over no intervention).
    total = lambda kind: lambda d: ((d[f"curve_rand_{kind}"][:, 1:].astype(float) + d[f"curve_rand_{kind}"][:, :-1]).sum(1)
                                    / (2 * (d[f"curve_rand_{kind}"].shape[1] - 1)))

    # P1: excess leakage over ground-truth concepts, same-dimension view. Decided on OIS only
    # (ADR-0006 A); NIS is computed and reported as secondary.
    leak = {}
    for score in ("ois", "nis"):
        excess = {m: np.array([d["metrics"][f"{score}_scalar"] - d["metrics"][f"{score}_oracle"]
                               for d in r[(m, "bin")]]) for m in ("diffha", "soft")}
        leak[score] = stats.relative_reduction_test(excess["diffha"], excess["soft"])
        leak[score]["excess"] = {m: v.tolist() for m, v in excess.items()}
        leak[score]["baseline_has_excess"] = bool(excess["soft"].mean() > 0)
    p1 = leak["ois"]["p"]
    p2 = stats.paired_bootstrap(correct(r[("diffha", "bin")]), correct(r[("soft", "bin")]), margin=0.03)
    p3a = stats.paired_bootstrap(per_image(r[("diffha", "grad")], area("graded")),
                                 per_image(r[("ub", "grad")], area("graded")))
    p3b = stats.paired_bootstrap(per_image(r[("diffha", "grad")], area("binary")),
                                 per_image(r[("hard", "grad")], area("binary")))
    # ADR-0006 B: a larger gain area is not enough, the absolute accuracy area must be higher too.
    p3a_abs = stats.paired_bootstrap(per_image(r[("diffha", "grad")], total("graded")),
                                     per_image(r[("ub", "grad")], total("graded")))
    p3b_abs = stats.paired_bootstrap(per_image(r[("diffha", "grad")], total("binary")),
                                     per_image(r[("hard", "grad")], total("binary")))
    p3 = max(p3a["p"], p3b["p"], p3a_abs["p"], p3b_abs["p"])
    adj = stats.holm({"P1": p1, "P2": p2["p"], "P3": p3})
    ok = {
        "P1": bool(adj["P1"] < 0.05 and leak["ois"]["baseline_has_excess"] and leak["ois"]["reduction"] >= 0.15
                   and leak["ois"]["ci95"][0] > 0),
        "P2": bool(adj["P2"] < 0.05),
        "P3": bool(adj["P3"] < 0.05),
    }
    # Reported next to P3/S1: the gain area alone favours a model that starts lower.
    absolute = {
        f"{m}_{kind}": {
            "curve": np.mean([d[f"curve_rand_{kind}"].mean(0) for d in r[(m, "grad")]], axis=0).tolist(),
            "area": float(np.mean([d[f"curve_rand_{kind}"].mean() for d in r[(m, "grad")]])),
        }
        for m, kind in [("diffha", "graded"), ("diffha", "binary"), ("ub", "graded"), ("hard", "binary"),
                        ("ord2", "graded")]
    }
    s1_area = stats.paired_bootstrap(per_image(r[("diffha", "grad")], area("graded")),
                                     per_image(r[("ord2", "grad")], area("graded")))
    s1_acc = float(correct(r[("diffha", "grad")]).mean() - correct(r[("ord2", "grad")]).mean())
    summary = {
        "split": "cub_val", "seeds": args.seeds,
        "accuracy": {f"{m}_{g}": [float(d["correct"].mean()) for d in v] for (m, g), v in r.items()},
        "P1": leak, "P2": p2, "P3": {"vs_ub_graded": p3a, "vs_hard_binary": p3b,
                             "vs_ub_graded_absolute": p3a_abs, "vs_hard_binary_absolute": p3b_abs},
        "p_holm": adj, "passed": ok, "absolute_intervention": absolute,
        "metrics": {f"{m}_{g}": [d["metrics"] for d in v] for (m, g), v in r.items()},
        "hparams": {f"{m}_{g}": json.loads(str(v[0]["hparams"])) for (m, g), v in r.items()},
        "S1": {"area": s1_area, "accuracy_diff": s1_acc,
               "passed": bool(s1_area["ci95"][0] > 0 and s1_acc >= -0.01)},
        "mcnemar_P2_per_seed": [stats.mcnemar(a["correct"], b["correct"])
                                for a, b in zip(r[("diffha", "bin")], r[("soft", "bin")])],
        "decision": "GO" if ok["P2"] and (ok["P1"] or ok["P3"]) else "PIVOT",
    }
    path = args.exp / "summary/experiment_summary.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(summary, indent=2))
    print(json.dumps({k: summary[k] for k in ("p_holm", "passed", "S1", "decision")}, indent=2))


if __name__ == "__main__":
    main()
