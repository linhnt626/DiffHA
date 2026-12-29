"""EXP-0027 analysis (ADR-0027, design section EXP-0027): shared-classifier G1'/G2' with the two-level bootstrap of analyze_branch3.
Per dataset and per classifier c in (ha, ord2): AUROC and set size for every F; contrasts F_HA vs F_Ord2, F_HA-width vs F_HA entropy, vs predictive entropy, vs base."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import analyze_branch3 as ab
ROOT = Path(__file__).resolve().parents[1]
X = next((ROOT / "experiments").glob("EXP-0027_*"))
FN = ("ha", "haw", "ord2", "ord2w", "ent")
for c in ("ha", "ord2"):
    ab.COMBO_ERR[f"{c}_base"] = c
    for f in FN: ab.COMBO_ERR[f"{c}_F{f}"] = c
ALPHAS = {"b3_uci_har": ("0.2",), "b3_mice_protein": ("0.1", "0.2")}
def main() -> None:
    rng = np.random.default_rng(0); res = {}
    for ds, als in ALPHAS.items():
        run = X / f"runs/{ds}_shared"
        if not (run / "tasks").exists(): continue
        splits, meta = ab.load(run); idx = lambda sp: np.arange(len(sp["z"]["y_test"]))
        r = {"n_splits": len(splits), "acc": {c: float(np.mean([m["acc"][c]["test"] for m in meta])) for c in ("ha", "ord2")}, "auroc": {}, "size": {}, "G1": {}, "G2": {}}
        for c in ("ha", "ord2"):
            for f in (None,) + FN:
                nm = f"{c}_base" if f is None else f"{c}_F{f}"
                r["auroc"][nm] = float(np.nanmean([ab.stat(sp, idx(sp), "auc", nm) for sp in splits]))
            for al in als:
                for m in [f"lac_{c}"] + [f"norm_{c}_{f}" for f in FN]:
                    r["size"][f"{m}|{al}"] = float(np.mean([sp["z"][f"size|{m}|{al}"].mean() for sp in splits]))
                    r["size"][f"{m}|{al}|cov"] = float(np.mean([ab.stat(sp, idx(sp), "cov", (m, al)) for sp in splits]))
            def g1(lab, a, b):
                p, ci = ab.boot(splits, [("auc", a, 1.0), ("auc", b, -1.0)], rng); r["G1"][f"{c}: {lab}"] = {"diff": p, "ci95": ci, "pass": bool(ci[0] > 0)}
            g1("F_HA - F_Ord2", f"{c}_Fha", f"{c}_Ford2"); g1("F_HA - predictive entropy", f"{c}_Fha", f"{c}_Fent"); g1("F_HA - base", f"{c}_Fha", f"{c}_base")
            g1("F_HAwidth - F_HA(entropy)", f"{c}_Fhaw", f"{c}_Fha"); g1("F_HAwidth - base", f"{c}_Fhaw", f"{c}_base")
            for al in als:
                def g2(lab, a, b):
                    p, ci = ab.boot(splits, [("size", (a, al), 1.0), ("size", (b, al), -1.0)], rng); r["G2"][f"{c}|{al}: {lab}"] = {"diff": p, "ci95": ci, "pass": bool(ci[1] < 0)}
                g2("norm_F_HA - LAC", f"norm_{c}_ha", f"lac_{c}"); g2("norm_F_HA - norm_F_Ord2", f"norm_{c}_ha", f"norm_{c}_ord2")
                g2("norm_F_HAwidth - norm_F_HA(entropy)", f"norm_{c}_haw", f"norm_{c}_ha"); g2("norm_F_HAwidth - LAC", f"norm_{c}_haw", f"lac_{c}")
        res[ds] = r; print(ds, json.dumps({k: r[k] for k in ("acc", "auroc", "G1")}, indent=1)[:1800], flush=True)
    out = X / "summary/experiment_summary.json"; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"protocol": "ADR-0027", "boot": ab.B, "results": res}, indent=1))
if __name__ == "__main__": main()
