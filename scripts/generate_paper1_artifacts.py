#!/usr/bin/env python
"""Sinh Bang 1-4 (LaTeX) va Hinh 1-4 (PDF + SVG) cua bai bao 1 (audit) tu experiment_summary.json da dong bang.

- Moi con so doc truc tiep tu experiments/EXP-*/summary/experiment_summary.json; khong nhap tay.
- Chi chay khi cac EXP nguon da freeze (kiem tra frozen trong exp.yaml); ghi results/RESULTS_INDEX.yaml (sha256).
- Hinh 4 la minh hoa ly thuyet tinh tu dai so (khong co du lieu thi nghiem): exp = [] trong index.
Chay: python scripts/generate_paper1_artifacts.py
"""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
import numpy as np
import yaml
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
EXPD = ROOT / "experiments"
TAB, FIG = ROOT / "results" / "tables", ROOT / "results" / "figures"
SELF = "scripts/generate_paper1_artifacts.py"

B2 = {"wdbc": "EXP-0006_b2_wdbc", "diabetes": "EXP-0007_b2_diabetes", "segment": "EXP-0008_b2_segment",
      "page_blocks": "EXP-0009_b2_page_blocks", "waveform_5000": "EXP-0010_b2_waveform_5000",
      "spambase": "EXP-0011_b2_spambase", "wall_robot_navigation": "EXP-0012_b2_wall_robot_navigation",
      "satimage": "EXP-0013_b2_satimage", "pendigits": "EXP-0014_b2_pendigits",
      "magictelescope": "EXP-0015_b2_magictelescope"}
E1, E3, E4, E5 = "EXP-0001_ha_layer_unit", "EXP-0003_m1_gate_cub_val", "EXP-0004_diag_linear_head", "EXP-0005_diag_controls_linear"
E16, E17, E18, E19 = "EXP-0016_b3_uci_har", "EXP-0017_b3_uci_har_alt", "EXP-0018_b3_mice_protein", "EXP-0019_b2_ha_gaussian"
E20 = "EXP-0020_b2_kappa_sensitivity"
E21 = "EXP-0021_b2_kappa_wide"
E22 = "EXP-0022_b2_equivalence_sensitivity"
E23 = "EXP-0023_positive_control_v2"
E24, E25, E26, E27 = "EXP-0024_b2_scaler_robustness", "EXP-0025_b2_kappa_saturation", "EXP-0026_b2_mde_curve", "EXP-0027_b3_shared_classifier"
E28 = "EXP-0028_b2_mde_floor"
ALL_EXP = [E1, E3, E4, E5, *B2.values(), E16, E17, E18, E19, E20, E21, E22, E23, E24, E25, E26, E27, E28]
INTERV_X = [0, 7, 14, 21, 28]          # so nhom thuoc tinh duoc sua (29 diem: 0..28)

def load(e):
    return json.load(open(EXPD / e / "summary" / "experiment_summary.json"))

def frozen(e):
    return (EXPD / e / "exp.lock.yaml").exists()

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def f3(x): return f"{x:.3f}"
def pv(p): return "$<10^{-3}$" if p < 1e-3 else f"{p:.3f}"
def mark(b): return r"\checkmark" if b else r"$\times$"

def wtab(name, caption, label, body, cols):
    s = ("% Tu dong sinh boi scripts/generate_paper1_artifacts.py — khong sua tay.\n"
         "\\begin{table}[t]\n\\centering\\small\n"
         f"\\caption{{{caption}}}\\label{{{label}}}\n\\resizebox{{\\linewidth}}{{!}}{{%\n\\begin{{tabular}}{{{cols}}}\n\\toprule\n{body}\\bottomrule\n\\end{{tabular}}}}\n\\end{{table}}\n")
    (TAB / name).write_text(s)

# ---------------------------------------------------------------- Bang 1
def table1():
    e3, m2 = load(E3), None
    rows = []
    # M1 (EXP-0003)
    rows.append(("M1", "P1 OIS excess reduction vs Soft", f"{e3['P1']['ois']['reduction']*100:.1f}\\%", pv(e3["p_holm"]["P1"]), e3["passed"]["P1"]))
    rows.append(("M1", "P2 acc. DiffHA$-$Soft", f"{e3['P2']['diff']:+.3f}", pv(e3["p_holm"]["P2"]), e3["passed"]["P2"]))
    rows.append(("M1", "P3 vs UB / Hard", f"{e3['P3']['vs_ub_graded']['diff']:+.3f} / {e3['P3']['vs_hard_binary_absolute']['diff']:+.3f}", pv(e3["p_holm"]["P3"]), e3["passed"]["P3"]))
    # M2 (EXP-0006..0015, ghep cap theo tap)
    a = json.load(open(EXPD / "analysis_branch2" / "m2_analysis.json"))
    rows.append(("M2", "Q1 HA non-inferior to Gauss (margin 1.5 pt)", f"{a['Q1']['mean_diff_ha_minus_gauss']*100:+.2f} pt", pv(a["Q1"]["p_holm"]), a["Q1"]["pass"]))
    rows.append(("M2", "Q2 HA over Ord2 (acc. / noise drop)", f"{a['Q2']['mean_diff_acc_ha_minus_ord2']*100:+.2f} / {a['Q2']['mean_drop_ord2_minus_drop_ha_s0.1']*100:+.2f} pt", pv(a["Q2"]["p_holm"]), a["Q2"]["pass"]))
    rows.append(("M2", "Q3 HA more noise-robust than Gauss", f"{a['Q3']['mean_drop_gauss_minus_drop_ha_s0.1']*100:+.2f} pt", pv(a["Q3"]["p_holm"]), a["Q3"]["pass"]))
    # EXP-0019
    r = load(E19)
    rows.append(("EXP-0019", "R1 \\texttt{ha\\_gauss} over HA (noisy)", f"{r['R1']['mean_diff_noisy01_hagauss_minus_ha']*100:+.2f} pt", pv(r["R1"]["p_holm"]), r["R1"]["pass"]))
    rows.append(("EXP-0019", "R2 \\texttt{ha\\_gauss} over \\texttt{ord2\\_gauss}", f"{r['R2']['mean_diff_noisy01']*100:+.2f} pt", pv(r["R2"]["p_holm"]), r["R2"]["pass"]))
    rows.append(("EXP-0019", "R3 non-inferior to free Gauss (margin 1.5 pt)", f"{r['R3']['mean_diff_noisy01_hagauss_minus_gauss']*100:+.2f} pt", pv(r["R3"]["p_holm"]), r["R3"]["pass"]))
    # M3
    for e, nm in ((E16, "HAR"), (E18, "Mice")):
        an = load(e)["analysis"]
        g1 = an["G1"]["F_HA - F_Ord2(own classifier)"]
        rows.append(("M3", f"G1 {nm}: AUROC $F_{{HA}}$ vs $F_{{Ord2}}$", f"{g1['diff']:+.3f} [{g1['ci95'][0]:+.3f}, {g1['ci95'][1]:+.3f}]", "CI 95\\%", an["G1_pass"]))
        for al, g in an["G2"].items():
            a1, a2 = g["norm_HA - LAC_HA"], g["norm_HA - norm_Ord2"]
            rows.append(("M3", f"G2 {nm}, $\\alpha={al}$: set size vs LAC / vs Ord2", f"{a1['diff']:+.2f} / {a2['diff']:+.2f}", "CI 95\\%", g["pass"]))
    body = "Gate & Criterion & Result & $p$ (Holm) & Met \\\\\n\\midrule\n"
    last = None
    for g, c, v, p, ok in rows:
        if last and g != last: body += "\\midrule\n"
        body += f"{g if g != last else ''} & {c} & {v} & {p} & {mark(ok)} \\\\\n"
        last = g
    wtab("table1_gates.tex", "Pre-specified gates (M1, M2, M3) and the post-hoc EXP-0019. Only P1 (nominal) and Q1 are met; every other criterion fails.", "tab:gates", body, "llccc")
    return [E3, *B2.values(), E19, E16, E18]

# ---------------------------------------------------------------- Bang 2
def table2():
    e3, e4, e5 = load(E3), load(E4), load(E5)
    names3 = {"diffha_bin": "DiffHA (binary)", "soft_bin": "Soft-CBM (binary)", "diffha_grad": "DiffHA (graded)",
              "ub_grad": "Uniform (graded)", "hard_grad": "Hard-CBM (graded)", "ord2_grad": "Ord2 (graded)", "random_bin": "Random rules"}
    body = "Model & Acc. & Concept acc. & OIS & \\multicolumn{5}{c}{Acc. after correcting $k$ groups} \\\\\n"
    body += " & & & & " + " & ".join(str(k) for k in INTERV_X) + " \\\\\n\\midrule\n"
    body += "\\multicolumn{9}{l}{\\textit{EXP-0003 (rule head, 5 seeds)}} \\\\\n"
    for k, nm in names3.items():
        m = e3["metrics"][k]
        acc = np.mean([x["accuracy"] for x in m]); ca = np.mean([x["concept_accuracy"] for x in m]); ois = np.mean([x["ois_scalar"] for x in m])
        body += f"{nm} & {f3(acc)} & {f3(ca)} & {f3(ois)} & \\multicolumn{{5}}{{c}}{{—}} \\\\\n"
    body += "\\midrule\n\\multicolumn{9}{l}{\\textit{EXP-0004/0005 (linear head, diagnostic, 5 seeds)}} \\\\\n"
    for src, k, nm in ((e5, "soft", "Soft-CBM"), (e5, "ub_l", "Uniform"), (e5, "ord2_l", "Ord2"), (e4, "diffha_l", "DiffHA")):
        d = src[k]
        cur = np.asarray(d["curve_rand_binary"])
        body += (f"{nm} & {f3(np.mean(d['accuracy']))} & {f3(d['concept_accuracy'])} & {f3(d['ois_scalar'])} & "
                 + " & ".join(f3(cur[i]) for i in INTERV_X) + " \\\\\n")
    wtab("table2_branch1_cub.tex", "Branch 1, CUB val (5 seeds). OIS: intervention excess; the last five columns give accuracy after correcting $k$ random attribute groups (linear head).", "tab:b1", body, "lccccccc c".replace(" ", ""))
    return [E3, E4, E5]

# ---------------------------------------------------------------- Bang 3
def b2_rows():
    rows, gap = {}, []
    g19 = load(E19)["per_dataset"]
    for ds, e in B2.items():
        v = load(e)["variants"]
        r = {k: {"clean": v[k]["clean_mean"], "n01": v[k]["noisy_mean"]["0.1"], "cr": v[k]["crossings_mean"]} for k in ("ha", "ord2", "uniform", "gauss", "ordfull")}
        p = g19["b2_" + ds]["ha_gauss"]
        r["ha_gauss"] = {"clean": p["clean"], "n01": p["n01"], "cr": p["crossings"]}
        for k in ("ha", "ord2", "gauss"):    # kiem tra ghep cap: ban sao trong EXP-0019 phai trung
            assert abs(g19["b2_" + ds][k]["clean"] - r[k]["clean"]) < 1e-9 and abs(g19["b2_" + ds][k]["n01"] - r[k]["n01"]) < 1e-9, (ds, k)
        rows[ds] = r
    return rows

def table3():
    rows = b2_rows()
    ks = ("ha", "ord2", "uniform", "ordfull", "gauss", "ha_gauss")
    body = "Dataset & \\multicolumn{6}{c}{Clean acc.} & \\multicolumn{6}{c}{Noisy acc. ($\\sigma{=}0.1$)} & Crossing (Gauss) \\\\\n"
    body += " & HA & Ord2 & Unif. & Ord-f. & Gauss & HA-G & HA & Ord2 & Unif. & Ord-f. & Gauss & HA-G & \\\\\n\\midrule\n"
    for ds, r in rows.items():
        body += (ds.replace("_", "\\_") + " & " + " & ".join(f3(r[k]["clean"]) for k in ks) + " & "
                 + " & ".join(f3(r[k]["n01"]) for k in ks) + f" & {f3(r['gauss']['cr'])} \\\\\n")
    mean = lambda f: np.mean([f(r) for r in rows.values()])
    body += "\\midrule\nMean & " + " & ".join(f3(mean(lambda r, k=k: r[k]["clean"])) for k in ks) + " & " \
        + " & ".join(f3(mean(lambda r, k=k: r[k]["n01"])) for k in ks) + f" & {f3(mean(lambda r: r['gauss']['cr']))} \\\\\n"
    wtab("table3_branch2_openml.tex", "Branch 2, ten OpenML datasets (5 folds $\\times$ 3 seeds). Unif.\\ is the parameter-free equally spaced partition (the HA initialisation); Ord-f.\\ is the free ordered control with eight anchors per feature. HA-G is \\texttt{ha\\_gauss} (EXP-0019, post hoc). Last column: order-crossing rate of the free Gaussian; HA, Ord2, Ord-f. and HA-G are all 0.", "tab:b2", body, "lcccccccccccccc")
    return [*B2.values(), E19, E1]

def table3b():
    """Do phan tan: do lech chuan cua do chinh xac sach qua 15 lan chay (5 fold x 3 seed) moi tap, khong phai sai so chuan."""
    ks = ("ha", "ord2", "gauss")
    body = "Dataset & HA & Ord2 & Gauss \\\\\n\\midrule\n"
    allv = {k: [] for k in ks}
    for ds, e in B2.items():
        v = load(e)["variants"]
        body += ds.replace("_", "\\_") + " & " + " & ".join(f3(v[k]["clean_std"]) for k in ks) + " \\\\\n"
        for k in ks:
            allv[k].append(v[k]["clean_std"])
    body += "\\midrule\nMean & " + " & ".join(f3(np.mean(allv[k])) for k in ks) + " \\\\\n"
    wtab("table3b_branch2_std.tex", "Branch 2: standard deviation of clean test accuracy over the 15 runs (5 folds $\\times$ 3 seeds) of each dataset. Differences between methods in Table~\\ref{tab:b2} are mostly smaller than this spread; the audit's tests therefore use per-dataset means over ten datasets.", "tab:b2std", body, "lccc")
    return [*B2.values()]

# ---------------------------------------------------------------- Bang 4
def table4():
    body = "Data, $\\alpha$ & Base AUROC & $+F_{HA}$ & $+F_{Ord2}$ & Entropy & Size: HA-norm. & Size: LAC-HA & Size: Ord2-norm. & Cov. HA-norm. \\\\\n\\midrule\n"
    for e, nm, als in ((E16, "HAR", ["0.2"]), (E18, "Mice", ["0.1", "0.2"])):
        an = load(e)["analysis"]
        au = an["auroc"]
        for al in als:
            s = an["sets"][al]
            body += (f"{nm}, {al} & {f3(au['ha_base'])} & {f3(au['ha_F'])} & {f3(au['ord2_F'])} & {f3(au['ha_ent'])} & "
                     f"{s['norm_ha']['size']:.2f} & {s['lac_ha']['size']:.2f} & {s['norm_ord2']['size']:.2f} & {f3(s['norm_ha']['coverage_subject_mean'])} \\\\\n")
    wtab("table4_branch3.tex", "Branch 3, subject-disjoint splits (20 per dataset). Error-detection AUROC (G1) and prediction-set size (G2). $F_{Ord2}$ comes from the separate Ord2 classifier. Target coverage is $1-\\alpha$.", "tab:b3", body, "lcccccccc")
    return [E16, E18]

# ---------------------------------------------------------------- Hinh
def savefig(fig, name):
    for ext in ("pdf", "svg"):
        kw = {"metadata": {"CreationDate": None, "Creator": None, "Producer": None}} if ext == "pdf" else {"metadata": {"Date": None}}
        fig.savefig(FIG / f"{name}.{ext}", bbox_inches="tight", **kw)
    plt.close(fig)

def setup():
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "svg.hashsalt": "diffha", "svg.fonttype": "none",
                         "figure.dpi": 150, "axes.grid": True, "grid.alpha": 0.25})

def fig1():
    sw = load(E1)["eps_sweep_float64"]
    eps = np.array([d["eps"] for d in sw]); gap = np.array([d["min_gap"] for d in sw])
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    xs = np.geomspace(eps.min(), eps.max(), 50)
    ax.loglog(xs, xs ** 3, "--", color="0.5", label=r"bound $\epsilon^3$")
    ax.loglog(eps, gap, "o", color="C0", label="measured minimum gap")
    ax.set_xlabel(r"$\epsilon$ (margin of $\theta,\alpha$)"); ax.set_ylabel("minimum gap between anchors")
    ax.legend(frameon=False, fontsize=7)
    savefig(fig, "fig1_eps_bound")

def fig2():
    e4, e5 = load(E4), load(E5)
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    for src, k, nm, c in ((e5, "soft", "Soft-CBM", "k"), (e5, "ord2_l", "Ord2", "C2"), (e4, "diffha_l", "HA", "C0"), (e5, "ub_l", "uniform", "C1")):
        ax.plot(range(29), src[k]["curve_rand_binary"], color=c, label=nm)
    ax.set_xlabel("attribute groups corrected"); ax.set_ylabel("accuracy (CUB val)")
    ax.legend(frameon=False, fontsize=7)
    savefig(fig, "fig2_intervention")

def fig3():
    rows = b2_rows()
    ds = list(rows)
    x = np.arange(len(ds)); w = 0.2
    fig, ax = plt.subplots(figsize=(6.8, 2.6))
    for i, (k, nm, c) in enumerate((("gauss", "free Gaussian", "C3"), ("ha", "HA", "C0"), ("ord2", "Ord2", "C2"), ("ha_gauss", "HA-Gauss", "C1"))):
        ax.bar(x + (i - 1.5) * w, [rows[d][k]["cr"] for d in ds], w, label=nm, color=c)
    ax.set_xticks(x); ax.set_xticklabels([d.replace("_", " ") for d in ds], fontsize=6, rotation=25, ha="right")
    ax.set_ylabel("order-crossing rate"); ax.legend(frameon=False, fontsize=7, ncol=4)
    savefig(fig, "fig3_order_crossing")

def fig4():
    import torch
    from diffha.algebra import sqm_positions, triangular_membership
    pos = sqm_positions(torch.tensor([[0.5]], dtype=torch.float64), torch.tensor([[0.5]], dtype=torch.float64))[0]   # (1,7)
    s = torch.linspace(0, 1, 2001, dtype=torch.float64).unsqueeze(1)
    mu = triangular_membership(s, pos)[:, 0, :]
    H = -(mu.clamp_min(1e-12) * mu.clamp_min(1e-12).log()).sum(-1)
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    ax.plot(s[:, 0].numpy(), H.numpy(), color="C0")
    for v in pos[0].tolist(): ax.axvline(v, color="0.7", lw=0.6)
    ax.axhline(float(np.log(2)), ls="--", color="0.5", lw=0.8)
    ax.set_xlabel(r"$s$ ($\theta=\alpha=0.5$, 7 anchors)"); ax.set_ylabel("entropy of the Ruspini partition")
    savefig(fig, "fig4_partition_entropy")


# ---------------------------------------------------------------- numbers.tex (so trong van ban)
def numbers_tex():
    e1, e3, e4, e5, e19 = load(E1), load(E3), load(E4), load(E5), load(E19)
    a2 = json.load(open(EXPD / "analysis_branch2" / "m2_analysis.json"))
    L = {}
    pt = lambda x: f"{x*100:+.2f}".replace("-", "$-$")
    L["EpsRatioMin"] = f"{min(d['ratio_min_gap_over_eps3'] for d in e1['eps_sweep_float64']):.4f}"
    L["PytestN"] = str(e1["pytest"]["tests"])
    acc = lambda k: np.mean([x["accuracy"] for x in e3["metrics"][k]])
    L["AccDiffHAbin"], L["AccSoftbin"] = f3(acc("diffha_bin")), f3(acc("soft_bin"))
    L["OISred"] = f"{e3['P1']['ois']['reduction']*100:.1f}"
    L["PtwoDiff"] = f"{e3['P2']['diff']:+.3f}".replace("-", "$-$")
    for nm, src, k in (("DiffHAlin", e4, "diffha_l"), ("OrdTwoLin", e5, "ord2_l"), ("UniLin", e5, "ub_l"), ("SoftLin", e5, "soft")):
        L["Acc" + nm] = f3(np.mean(src[k]["accuracy"]))
        L["End" + nm] = f3(src[k]["curve_rand_binary"][28])
        L["OIS" + nm] = f3(src[k]["ois_scalar"])
    L["GapEndOrdHA"] = f"{e5['ord2_l']['curve_rand_binary'][28] - e4['diffha_l']['curve_rand_binary'][28]:.2f}"
    L["QoneDiff"], L["QonePholm"] = pt(a2["Q1"]["mean_diff_ha_minus_gauss"]), f3(a2["Q1"]["p_holm"])
    L["QtwoPholm"], L["QtwoNoise"] = f3(a2["Q2"]["p_holm"]), pt(a2["Q2"]["mean_drop_ord2_minus_drop_ha_s0.1"])
    L["QthreePholm"] = f3(a2["Q3"]["p_holm"])
    L["CrossGauss"] = f"{a2['mean_crossings_gauss']*100:.1f}"
    for k, nm in (("ha", "HA"), ("ord2", "OrdTwo"), ("gauss", "Gauss"), ("ha_gauss", "HAG"), ("ord2_gauss", "OrdTwoG")):
        L["Clean" + nm], L["Noisy" + nm] = f3(e19["mean_clean"][k]), f3(e19["mean_noisy01"][k])
    L["RoneDiff"], L["RtwoDiff"], L["RtwoPholm"], L["RthreeDiff"] = (pt(e19["R1"]["mean_diff_noisy01_hagauss_minus_ha"]), pt(e19["R2"]["mean_diff_noisy01"]),
        f3(e19["R2"]["p_holm"]), pt(e19["R3"]["mean_diff_noisy01_hagauss_minus_gauss"]))
    L["RtwoPraw"] = f3(e19["R2"]["p"])
    L["GuardClean"] = pt(e19["guard_clean_hagauss_minus_ha"]["mean"])
    for e, nm in ((E16, "Har"), (E18, "Mice")):
        an = load(e)["analysis"]
        g = an["G1"]["F_HA - F_Ord2(own classifier)"]
        L["GoneOrd" + nm] = f"{g['diff']:+.3f}".replace("-", "$-$")
        L["GoneOrdLo" + nm], L["GoneOrdHi" + nm] = (f"{g['ci95'][0]:+.3f}".replace("-", "$-$"), f"{g['ci95'][1]:+.3f}".replace("-", "$-$"))
        for al, gg in an["G2"].items():
            tag = {"0.1": "A", "0.2": "B"}[al]
            L[f"GtwoLac{nm}{tag}"] = f"{gg['norm_HA - LAC_HA']['diff']:+.2f}".replace("-", "$-$")
            L[f"GtwoOrd{nm}{tag}"] = f"{gg['norm_HA - norm_Ord2']['diff']:+.2f}".replace("-", "$-$")
            _c = gg['norm_HA - norm_Ord2']['ci95']
            L[f"GtwoOrdLo{nm}{tag}"], L[f"GtwoOrdHi{nm}{tag}"] = (f"{_c[0]:+.2f}".replace("-", "$-$"), f"{_c[1]:+.2f}".replace("-", "$-$"))
    e20 = load(E20)
    for kk, tag in (("0.3", "A"), ("0.5", "B"), ("0.7", "C")):
        for mf, nm in (("ha_gauss", "HAG"), ("ord2_gauss", "OrdTwoG")):
            L[f"KappaNoisy{nm}{tag}"] = f3(e20["kappa"][kk][mf]["n01"][0])
    L["PenNoisyHA"], L["PenNoisyGauss"] = f3(e20["reference"]["ha"]["n01"][0]), f3(e20["reference"]["gauss"]["n01"][0])
    L["KappaGainVsHA"] = f"{(e20['kappa']['0.7']['ha_gauss']['n01'][0] - e20['reference']['ha']['n01'][0])*100:+.1f}"
    L["KappaGapGauss"] = f"{(e20['reference']['gauss']['n01'][0] - e20['kappa']['0.7']['ha_gauss']['n01'][0])*100:.1f}"
    e21 = load(E21)
    T21 = {t["id"]: t for t in e21["tests"]}
    for kk, tag in (("0.7", "A"), ("1.0", "B"), ("1.5", "C")):
        L[f"KwideHAG{tag}"] = f3(e21["mean_noisy01"][kk]["ha_gauss"])
        L[f"KwideOrdG{tag}"] = f3(e21["mean_noisy01"][kk]["ord2_gauss"])
        L[f"KwideNdiff{tag}"] = f"{T21['N('+kk+')']['mean_diff_noisy01']*100:+.1f}".replace("-", "$-$")
        L[f"KwideNp{tag}"] = f"{T21['N('+kk+')']['p_holm']:.3f}"
        L[f"KwideSdiff{tag}"] = f"{T21['S('+kk+')']['mean_diff_noisy01']*100:+.1f}".replace("-", "$-$")
        L[f"KwideSp{tag}"] = f"{T21['S('+kk+')']['p_holm']:.3f}"
    pf = [e19["R1"]["p"], e19["R2"]["p"], e19["R3"]["p"]] + [T21[k]["p"] for k in ("N(0.7)", "N(1.0)", "N(1.5)", "S(0.7)", "S(1.0)", "S(1.5)")]
    order = sorted(range(len(pf)), key=lambda i: pf[i]); adj, run = [0.0] * len(pf), 0.0
    for rk, i in enumerate(order):
        run = max(run, (len(pf) - rk) * pf[i]); adj[i] = min(1.0, run)
    for j, tag in ((6, "A"), (7, "B"), (8, "C")):
        L[f"KwideSfam{tag}"] = f"{adj[j]:.3f}"
    for j, tag in ((3, "A"), (4, "B"), (5, "C")):
        L[f"KwideNfam{tag}"] = f"{adj[j]:.3f}"
    gains = sorted(((v["1.5"]["ha_gauss"]["n01"] - v["ref"]["ha"]["n01"], k) for k, v in e21["per_dataset"].items()), reverse=True)[:3]
    L["KwideTopSets"] = ", ".join(k[3:].replace("_", r"\_") for _, k in gains)
    L["KwideRefHA"], L["KwideRefGauss"] = f3(e21["mean_noisy01"]["ref"]["ha"]), f3(e21["mean_noisy01"]["ref"]["gauss"])
    e22 = load(E22)
    Bq, Cq, As = e22["B"], e22["C"], e22["A_summary"]
    L["EqClMean"], L["EqClLo"], L["EqClHi"], L["EqClPholm"] = pt(Bq["B1_clean"]["mean"]), pt(Bq["B1_clean"]["ci95"][0]), pt(Bq["B1_clean"]["ci95"][1]), f3(Bq["B1_clean"]["p_holm"])
    L["EqNoMean"], L["EqNoLo"], L["EqNoHi"], L["EqNoPholm"] = pt(Bq["B2_noisy01"]["mean"]), pt(Bq["B2_noisy01"]["ci95"][0]), pt(Bq["B2_noisy01"]["ci95"][1]), f3(Bq["B2_noisy01"]["p_holm"])
    _u = Bq["desc_HA_minus_Uniform"]
    L["UniClMean"], L["UniClLo"], L["UniClHi"] = pt(_u["clean_mean"]), pt(_u["clean_ci95"][0]), pt(_u["clean_ci95"][1])
    L["UniNoMean"], L["UniNoLo"], L["UniNoHi"] = pt(_u["noisy01_mean"]), pt(_u["noisy01_ci95"][0]), pt(_u["noisy01_ci95"][1])
    _rows = b2_rows()
    L["OrdFullClean"], L["OrdFullNoisy"] = f3(np.mean([r["ordfull"]["clean"] for r in _rows.values()])), f3(np.mean([r["ordfull"]["n01"] for r in _rows.values()]))
    L["UniClean"], L["UniNoisy"] = f3(np.mean([r["uniform"]["clean"] for r in _rows.values()])), f3(np.mean([r["uniform"]["n01"] for r in _rows.values()]))
    L["EqNoMax"] = f"{Bq['B2_noisy01']['max_abs_d']*100:.2f}"
    L["EqClMax"] = f"{Bq['B1_clean']['max_abs_d']*100:.2f}"
    L["AncDisp"], L["RepHaOrd"], L["RepOrdHa"], L["AnaSup"] = f3(As["disp_med_ha"]), f3(As["rep_ha_to_ord2_med"]), f3(As["rep_ord2_to_ha_med"]), f3(As["analytic_ha_to_ord2_sup"])
    L["CtlHAdiff"], L["CtlOrdDiff"] = pt(Cq["C1_ha_true"]["mean"]), pt(Cq["C2_ord2_true"]["mean"])
    L["CtlAccHA"], L["CtlAccOrdOnHA"], L["CtlCeil"] = f3(Cq["recovery"]["ha"]["acc_ha"]), f3(Cq["recovery"]["ha"]["acc_ord2"]), f3(Cq["bayes_ceiling"])
    L["CtlRecHA"], L["CtlRecOrd"] = f3(Cq["recovery"]["ha"]["anchor_rms_to_truth_ha_med"]), f3(Cq["recovery"]["ha"]["anchor_rms_to_truth_ord2_med"])
    L["CtlGapA"], L["CtlGapB"] = f3(Cq["truth_gap_ha_to_ord2_family"]), f3(Cq["truth_gap_ord2_to_ha_family"])
    e23 = load(E23)
    P1, P2, Pv, Pd = e23["C"]["C1_ha_true"], e23["C"]["C2_ord2_true"], e23["V"], e23["desc"]
    L["PcHaDiff"], L["PcHaLo"], L["PcHaHi"], L["PcHaPholm"], L["PcHaMin"] = pt(P1["mean"]), pt(P1["ci95"][0]), pt(P1["ci95"][1]), f3(P1["p_holm"]), pt(P1["min_dataset_diff"])
    L["PcOrdDiff"], L["PcOrdLo"], L["PcOrdHi"], L["PcOrdPholm"], L["PcOrdMin"] = pt(P2["mean"]), pt(P2["ci95"][0]), pt(P2["ci95"][1]), f3(P2["p_holm"]), pt(P2["min_dataset_diff"])
    L["PcOrdAbs"], L["PcOrdMinAbs"] = f"{abs(P2['mean'])*100:.1f}", f"{abs(P2['min_dataset_diff'])*100:.1f}"
    L["PcValHA"], L["PcValOrd"], L["PcValThr"], L["PcCeil"] = f3(Pv["ha_true_right_family_mean"]), f3(Pv["ord2_true_right_family_mean"]), f3(Pv["threshold"]), f3(Pv["bayes_ceiling"])
    L["PcAccOrdOnHA"], L["PcAccHAOnOrd"] = f3(Pd["acc_means"]["ha"]["ord2"]), f3(Pd["acc_means"]["ord2"]["ha"])
    L["PcRmsRight"] = f3((Pd["anchor_rms_med"]["ha"]["ha"] + Pd["anchor_rms_med"]["ord2"]["ord2"]) / 2)
    L["PcRmsWrongOrd"], L["PcRmsWrongHA"] = f3(Pd["anchor_rms_med"]["ha"]["ord2"]), f3(Pd["anchor_rms_med"]["ord2"]["ha"])
    L["PcUniHa"], L["PcUniOrd"] = pt(np.mean(Pd["ha_minus_uniform_on_ha_true"])), pt(np.mean(Pd["ha_minus_uniform_on_ord2_true"]))

    # ---- EXP-0024..0027 (ADR-0027, post hoc; TMLR additions)
    e24, e25, e26, e27 = load(E24), load(E25), load(E26), load(E27)
    e28 = load(E28)
    for sc, tag in (("minmax", "Mm"), ("robust", "Rb")):
        for m, mt in (("clean", "Cl"), ("n01", "No")):
            q = e24["tost"][f"{sc}|{m}"]
            L[f"Sc{tag}{mt}Diff"], L[f"Sc{tag}{mt}Lo"], L[f"Sc{tag}{mt}Hi"] = pt(q["mean"]), pt(q["ci95"][0]), pt(q["ci95"][1])
            L[f"Sc{tag}{mt}Ph"], L[f"Sc{tag}{mt}Max"] = f3(q["p_tost_holm"]), f"{q['max_abs_d']*100:.1f}"
        L[f"Sc{tag}UniNo"] = pt(e24["desc"][sc]["ha_minus_uniform"]["n01"][0])
        L[f"Sc{tag}UniNoLo"], L[f"Sc{tag}UniNoHi"] = pt(e24["desc"][sc]["ha_minus_uniform"]["n01"][1][0]), pt(e24["desc"][sc]["ha_minus_uniform"]["n01"][1][1])
        L[f"Sc{tag}MinSup"] = f3(min(e24["superiority"][f"{sc}|{m}"]["p_holm"] for m in ("clean", "n01")))
    kc = e25["curve"]
    for kv, tag in (("2.0", "TwoZero"), ("2.5", "TwoFive"), ("3.0", "ThreeZero")):
        L["KapNo" + tag] = f"{kc[kv]['ha_gauss']['n01']*100:.2f}"
    L["KapDelta"] = f"{(kc['3.0']['ha_gauss']['n01'] - kc['2.0']['ha_gauss']['n01'])*100:.2f}"
    for key, nm in (("ha_gauss_minus_gauss_n01", "KapGauss"), ("ha_gauss_minus_ord2_gauss_n01", "KapOrd")):
        v = e25[key]; L[nm + "Diff"], L[nm + "Lo"], L[nm + "Hi"], L[nm + "Ph"] = pt(v["mean"]), pt(v["ci95"][0]), pt(v["ci95"][1]), f3(v["p_holm"])
    for lvl, tag in zip(("0.02", "0.04", "0.06", "0.08"), ("A", "B", "C", "D")):
        r = e26["levels"][lvl]
        L["Mde" + tag + "Rms"], L["Mde" + tag + "Diff"], L["Mde" + tag + "Lo"], L["Mde" + tag + "Hi"] = lvl, pt(r["diff_mean"]), pt(r["diff_ci95"][0]), pt(r["diff_ci95"][1])
        L["Mde" + tag + "Abs"], L["Mde" + tag + "Pow"], L["Mde" + tag + "Ph"] = f"{r['diff_mean']*100:.2f}", f"{int(round(r['power_sets']*10))}", f3(r["p_holm"])
    L["MdeVal"] = f3(e26["levels"]["0.02"]["ha_mean"])
    for g, tag in (("g0", "OrdT"), ("g1", "FloorA"), ("g2", "FloorB"), ("g3", "UniT")):
        r = e28["groups"][g]
        L["Fl" + tag + "Diff"], L["Fl" + tag + "Lo"], L["Fl" + tag + "Hi"] = [s.replace("-", "$-$") for s in (f"{r['diff_mean']*100:+.2f}", f"{r['diff_ci95'][0]*100:+.2f}", f"{r['diff_ci95'][1]*100:+.2f}")]
        L["Fl" + tag + "Ph"], L["Fl" + tag + "Fav"] = f3(r["p_holm_ha_gt"]), f"{r['n_sets_ha_better']}"
        L["Fl" + tag + "Pord"] = f3(r["p_ord2_gt_ha"])
    L["Mde" + "DOrd"], L["MdeCOrd"] = f"{e26['levels']['0.08']['ord2_mean']:.3f}", f"{e26['levels']['0.06']['ord2_mean']:.3f}"
    L["MdeDHa"], L["MdeCHa"] = f"{e26['levels']['0.08']['ha_mean']:.3f}", f"{e26['levels']['0.06']['ha_mean']:.3f}"
    rh = json.loads((ROOT / "results" / "exp0028_rms_to_ha.json").read_text())
    for g, tag in (("g0", "OrdT"), ("g1", "FloorA"), ("g2", "FloorB"), ("g3", "UniT")):
        L["Fl" + tag + "RmsHa"], L["Fl" + tag + "RmsOrd"] = f"{rh[g]['rms_to_ha']:.3f}", f"{rh[g]['rms_to_ord2']:.3f}"
    sg = lambda x, d=3: f"{x:+.{d}f}".replace("-", "$-$")
    for ds, dn in (("b3_uci_har", "Har"), ("b3_mice_protein", "Mice")):
        r = e27["results"][ds]
        for c, cn in (("ha", "H"), ("ord2", "O")):
            for key, nm in ((f"{c}: F_HA - F_Ord2", "AucOrd"), (f"{c}: F_HA - predictive entropy", "AucEnt")):
                g = r["G1"][key]; L[f"Sh{dn}{cn}{nm}"], L[f"Sh{dn}{cn}{nm}Lo"], L[f"Sh{dn}{cn}{nm}Hi"] = sg(g["diff"]), sg(g["ci95"][0]), sg(g["ci95"][1])
            for al in (("0.2",) if dn == "Har" else ("0.1", "0.2")):
                at = {"0.1": "ZeroOne", "0.2": "ZeroTwo"}[al]
                for key, nm in ((f"{c}|{al}: norm_F_HA - LAC", "SzLac"), (f"{c}|{al}: norm_F_HA - norm_F_Ord2", "SzOrd"), (f"{c}|{al}: norm_F_HAwidth - norm_F_HA(entropy)", "SzWid"), (f"{c}|{al}: norm_F_HAwidth - LAC", "SzWidLac")):
                    g = r["G2"][key]; L[f"Sh{dn}{cn}{nm}{at}"], L[f"Sh{dn}{cn}{nm}{at}Lo"], L[f"Sh{dn}{cn}{nm}{at}Hi"] = sg(g["diff"], 2), sg(g["ci95"][0], 2), sg(g["ci95"][1], 2)
    txt = "% Tu dong sinh boi scripts/generate_paper1_artifacts.py — khong sua tay.\n"
    txt += "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in L.items())
    (ROOT / "results" / "numbers.tex").write_text(txt)
    return [E1, E3, E4, E5, *B2.values(), E16, E18, E19, E20, E21, E22, E23, E24, E25, E26, E27, E28]


# ---------------------------------------------------------------- Bang 5-6 (EXP-0026, EXP-0025)
def table5():
    e = load(E26); rows = ""
    for lvl in ("0.02", "0.04", "0.06", "0.08"):
        r = e["levels"][lvl]
        rows += f"{lvl} & {r['alpha']:.3f} & {r['diff_mean']*100:+.2f} [{r['diff_ci95'][0]*100:+.2f}, {r['diff_ci95'][1]*100:+.2f}] & {int(round(r['power_sets']*10))}/10 & {pv(r['p_holm'])} \\\\\n".replace("-", "$-$")
    wtab("table5_mde.tex", "Detection curve of the audit (EXP-0026, synthetic, HA truth). RMS: smallest distance between the HA anchors and the best \\texttt{Ord2} anchors. Difference: HA minus \\texttt{Ord2}, clean accuracy in points, mean over 10 datasets with 95\\% bootstrap interval. Sets: datasets in which HA wins on its own (seed-paired one-sided Wilcoxon, $p<0.05$). Holm: one-sided Wilcoxon over datasets, adjusted over four levels.", "tab:mde", rows,
         "cccrr".replace("cccrr", "ccccc") if False else "ccccc")
    (TAB / "table5_mde.tex").write_text((TAB / "table5_mde.tex").read_text().replace("\\toprule\n", "\\toprule\nRMS & $\\alpha$ & HA $-$ \\texttt{Ord2} [95\\% CI] & Sets & Holm $p$ \\\\\n\\midrule\n", 1))
    return [E26]

def table6():
    e = load(E25); rows = ""
    for kv in ("0.7", "1.0", "1.5", "2.0", "2.5", "3.0"):
        c = e["curve"][kv]
        rows += f"{kv} & {c['ha_gauss']['n01']*100:.2f} & {c['ord2_gauss']['n01']*100:.2f} & {c['ha_gauss']['clean']*100:.2f} & {c['ord2_gauss']['clean']*100:.2f} \\\\\n"
    wtab("table6_kappa.tex", "Width of the locked Gaussian ($\\kappa$): mean accuracy over ten datasets (\\%). $\\kappa\\le1.5$ from EXP-0021, $\\kappa\\ge2.0$ from EXP-0025. Noisy: $\\sigma=0.1$.", "tab:kappa", rows, "ccccc")
    (TAB / "table6_kappa.tex").write_text((TAB / "table6_kappa.tex").read_text().replace("\\toprule\n", "\\toprule\n$\\kappa$ & HA-Gauss noisy & Ord2-Gauss noisy & HA-Gauss clean & Ord2-Gauss clean \\\\\n\\midrule\n", 1))
    return [E21, E25]

# ---------------------------------------------------------------- Chinh
def main():
    for e in ALL_EXP:
        if not frozen(e): sys.exit(f"{e} chưa freeze — dừng (số liệu paper chỉ từ thí nghiệm đã đóng băng)")
    TAB.mkdir(parents=True, exist_ok=True); FIG.mkdir(parents=True, exist_ok=True)
    setup()
    items = [("T1", "tables/table1_gates.tex", table1()), ("T2", "tables/table2_branch1_cub.tex", table2()),
             ("T3", "tables/table3_branch2_openml.tex", table3()), ("T3b", "tables/table3b_branch2_std.tex", table3b()), ("T4", "tables/table4_branch3.tex", table4()),
             ("T5", "tables/table5_mde.tex", table5()), ("T6", "tables/table6_kappa.tex", table6())]
    fig1(); fig2(); fig3(); fig4()
    items.append(("N1", "numbers.tex", numbers_tex()))
    items += [("F1", "figures/fig1_eps_bound.pdf", [E1]), ("F2", "figures/fig2_intervention.pdf", [E4, E5]),
              ("F3", "figures/fig3_order_crossing.pdf", [*B2.values(), E19]), ("F4", "figures/fig4_partition_entropy.pdf", [])]
    res = []
    for rid, path, exps in items:
        res.append({"id": rid, "path": "results/" + path, "exp": sorted({x.split("_")[0] for x in exps}), "produced_by": SELF, "sha256": sha(ROOT / "results" / path)})
        if path.endswith(".pdf"):
            svg = path[:-4] + ".svg"
            res.append({"id": rid + "s", "path": "results/" + svg, "exp": sorted({x.split("_")[0] for x in exps}), "produced_by": SELF, "sha256": sha(ROOT / "results" / svg)})
    # nguon so lieu phu tro (khong phai bang/hinh): dang ky de truy duoc
    res.append({"id": "D1", "path": "results/exp0028_rms_to_ha.json", "exp": ["EXP-0028"], "produced_by": "scripts/exp0028_rms_to_ha.py", "sha256": sha(ROOT / "results" / "exp0028_rms_to_ha.json")})
    res.append({"id": "D2", "path": "experiments/analysis_branch2/m2_analysis.json", "exp": [f"EXP-{i:04d}" for i in range(6, 16)], "produced_by": "scripts/analyze_branch2.py", "sha256": sha(ROOT / "experiments" / "analysis_branch2" / "m2_analysis.json")})
    (ROOT / "results" / "RESULTS_INDEX.yaml").write_text(
        "# Mỗi bảng/hình dùng trong paper. Tự sinh bởi scripts/generate_paper1_artifacts.py (sha256 tính từ file).\n"
        "# F4 là minh họa lý thuyết từ công thức SQM (exp rỗng), không phải kết quả thí nghiệm.\n"
        + yaml.safe_dump({"results": res}, sort_keys=False, allow_unicode=True))
    print(f"ok: {len(res)} mục trong RESULTS_INDEX.yaml")

if __name__ == "__main__":
    main()
