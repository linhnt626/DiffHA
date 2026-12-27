"""EXP-0020 (ADR-0017): do nhay kappa cua ha_gauss/ord2_gauss tren pendigits. Chi mo ta (khong kiem dinh, khong Holm).
kappa=0.5 tu EXP-0019; ha/ord2/gauss tu EXP-0014 (ghep cap theo seed, fold)."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
E = ROOT / "experiments"
NOISE = ["0.05", "0.1", "0.2"]


def runs(path):
    return {(r["seed"], r["fold"]): r for r in json.loads(Path(path).read_text())["runs"]}


def stat(rs, mf):
    def col(f): return np.array([f(rs[i][mf]) for i in sorted(rs)])
    out = {"n": len(rs), "clean": [col(lambda x: x["clean"]).mean(), col(lambda x: x["clean"]).std(ddof=1)]}
    for s in NOISE:
        c = col(lambda x: x["noisy"][s]); out["n" + s.replace(".", "")] = [c.mean(), c.std(ddof=1)]
    out["crossings"] = col(lambda x: x["crossings"]).mean()
    return out


def main() -> None:
    old = runs(next((E / "EXP-0014_b2_pendigits/runs").glob("*/results.json")))
    k5 = runs(E / "EXP-0019_b2_ha_gaussian/runs/b2_pendigits_main/results.json")
    k3 = runs(E / "EXP-0020_b2_kappa_sensitivity/runs/b2_pendigits_k03/results.json")
    k7 = runs(E / "EXP-0020_b2_kappa_sensitivity/runs/b2_pendigits_k07/results.json")
    for name, rs in (("k5", k5), ("k3", k3), ("k7", k7)):
        assert set(rs) == set(old) and len(rs) == 15, name
        assert all(rs[i]["n_test"] == old[i]["n_test"] for i in rs), name
    out = {"protocol": "ADR-0017", "dataset": "b2_pendigits", "exploratory": True,
           "reference": {mf: stat(old, mf) for mf in ("ha", "ord2", "gauss")},
           "kappa": {str(k): {mf: stat(rs, mf) for mf in ("ha_gauss", "ord2_gauss")} for k, rs in ((0.3, k3), (0.5, k5), (0.7, k7))}}
    d = E / "EXP-0020_b2_kappa_sensitivity" / "summary"; d.mkdir(exist_ok=True)
    (d / "experiment_summary.json").write_text(json.dumps(out, indent=1))
    f = lambda v: f"{v[0]:.3f}±{v[1]:.3f}"
    print("noise 0.1 acc (clean):")
    for mf in ("ha", "ord2", "gauss"):
        s = out["reference"][mf]; print(f"  {mf:11s} {f(s['n01'])} ({f(s['clean'])})")
    for k, v in out["kappa"].items():
        for mf, s in v.items():
            print(f"  {mf:10s} k={k} {f(s['n01'])} ({f(s['clean'])}) cross={s['crossings']:.2f}")


if __name__ == "__main__":
    main()
