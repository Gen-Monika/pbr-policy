#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vector figure generator for the manuscript (main and supplementary vector PDF/SVG).

Data sources (read-only, versioned):
  - code/figs/en/figdata.json
  - code/figs/en/aspect_its.json

Outputs (override via MAIN_OUT, SUPP_OUT, PREVIEWOUT env vars):
  - 10 main data figures (PDF + SVG) -> code/figs/en_v2/out/figs/
  -  5 supplementary figures (PDF + SVG) -> code/figs/en_v2/out/supp_figs/

All internal script identifiers are mapped to the standardized benchmark naming
scheme used in the manuscript:
  fx -> DB-1x-L10, l15 -> DB-1x-L15, l20 -> DB-1x-L20, fl30 -> DB-2x-L30,
  x3 -> DB-3x-L20, fine -> DB-2x-L20, sth -> Stefan-L5;
  Kajler -> Base-Mult, REAC(120) -> Iter-Cap (120), 20% rule -> Rel-20%,
  Oracle -> Oracle-Inc.
"""
import json, os
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial"],
    "mathtext.fontset": "dejavusans",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
    "axes.unicode_minus": False,
    "font.size": 11.5,
    "axes.titlesize": 12.2,
    "axes.labelsize": 11.8,
    "xtick.labelsize": 10.2,
    "ytick.labelsize": 10.2,
    "legend.fontsize": 10.0,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "axes.axisbelow": True,
    "savefig.bbox": "tight",
})

# Cohesive academic palette
C_MAIN   = "#1B4965"   # Deep navy: proposed online policy
C_BEST   = "#1E7F6D"   # Emerald/teal: optimal / savings
C_DANGER = "#C0392B"   # Crimson: failure / Base-Mult blowup
C_WARN   = "#D97706"   # Warm amber: Iter-Cap / upper bound / learning lag
C_NEUT   = "#5FA8D3"   # Sky blue: secondary / interval bar
C_SAFE   = "#64748B"   # Slate gray: K=1 baseline / Rel-20%
C_LIGHT  = "#94A3B8"   # Muted slate

ROOT = Path(__file__).resolve().parents[3]
FIGDATA = Path(os.environ.get("FIGDATA", ROOT / "code" / "figs" / "en" / "figdata.json"))
ASPECT_DATA = Path(os.environ.get("ASPECT_DATA", ROOT / "code" / "figs" / "en" / "aspect_its.json"))
_DEFAULT_BASE = (ROOT / "paper" / "draft_cpc_v2") if (ROOT / "paper" / "draft_cpc_v2").is_dir() else (ROOT / "code" / "figs" / "en_v2" / "out")
MAIN_OUT = Path(os.environ.get("MAIN_OUT", _DEFAULT_BASE / "figs"))
SUPP_OUT = Path(os.environ.get("SUPP_OUT", _DEFAULT_BASE / "supp_figs"))
PREV_OUT = Path(os.environ["PREVIEWOUT"]) if os.environ.get("PREVIEWOUT") else None

MAIN_OUT.mkdir(parents=True, exist_ok=True)
SUPP_OUT.mkdir(parents=True, exist_ok=True)
if PREV_OUT is not None:
    PREV_OUT.mkdir(parents=True, exist_ok=True)

D = json.load(open(FIGDATA, encoding="utf-8"))
DA = json.load(open(ASPECT_DATA, encoding="utf-8"))

MAIN = ["fx", "l15", "l20", "fl30"]
SIDE = ["x3", "fine"]
BOUND = ["sth"]
ALL7 = MAIN + SIDE + BOUND

LABEL = {
    "fx": "DB-1x-L10",
    "l15": "DB-1x-L15",
    "l20": "DB-1x-L20",
    "fl30": "DB-2x-L30",
    "x3": "DB-3x-L20",
    "fine": "DB-2x-L20",
    "sth": "Stefan-L5",
}


def lbls(keys):
    return [LABEL[k] for k in keys]


def save_vec(fig, stem, dest_dir, preview=False):
    for ext in ("pdf", "svg"):
        fig.savefig(os.path.join(dest_dir, f"{stem}.{ext}"))
    if preview and PREV_OUT is not None:
        fig.savefig(os.path.join(PREV_OUT, f"{stem}_preview.png"), dpi=200)
    plt.close(fig)
    print(f"  saved {stem}.pdf/.svg -> {os.path.basename(dest_dir)}/")


def ann(ax, x, y, s, color="black", **kw):
    ax.annotate(
        s, (x, y), fontsize=9.8, color=color,
        ha=kw.pop("ha", "center"), va=kw.pop("va", "bottom"),
        bbox=dict(boxstyle="round,pad=0.28", fc="white", ec=color, lw=0.9, alpha=0.94),
        **kw,
    )


# -------------------------------------------------------------------------
# MAIN FIG 2: Calibrated rho intervals [r1, s*r1]
# -------------------------------------------------------------------------
def make_fig10_rho_interval():
    onl = D["online"]
    fig, ax = plt.subplots(figsize=(9.2, 4.4))
    for i, t in enumerate(ALL7):
        r1 = onl[t]["rho"]
        s = onl[t]["s"]
        ax.plot([r1, r1 * s], [i, i], lw=7.5, color=C_NEUT, alpha=0.60, solid_capstyle="round")
        ax.plot([r1], [i], "o", color=C_MAIN, ms=7.5, zorder=4)
        ax.plot([r1 * s], [i], "D", color=C_WARN, ms=6.5, zorder=4)
        ax.text(r1 * 0.87, i, f"{r1:.0f}", fontsize=9.2, va="center", ha="right",
                color=C_MAIN, fontweight="bold")
        ax.text(r1 * s * 1.07, i, f"$s={s:.0f}$", fontsize=9.0, va="center", color="#475569")
    ax.set_yticks(range(len(ALL7)))
    ax.set_yticklabels(lbls(ALL7))
    ax.set_xlabel(r"Setup-to-iteration cost ratio $\rho$")
    ax.set_xscale("log")
    ax.set_xlim(9, 1350)
    ax.plot([], [], "o-", color=C_MAIN, lw=2.0, label=r"Lower endpoint $r_1$ (single-setup accounting)")
    ax.plot([], [], "D-", color=C_WARN, lw=2.0, label=r"Upper endpoint $s\,r_1$ (full-step accounting)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=2, frameon=False)
    fig.tight_layout()
    save_vec(fig, "fig10_rho_interval", MAIN_OUT)


# -------------------------------------------------------------------------
# MAIN FIG 3: Aging phase transition
# -------------------------------------------------------------------------
def make_fig02_aging():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.4))
    a = D["aging"]["col"]["a"]
    N = D["aging"]["col"]["N"]
    ax1.plot(a[:6], N[:6], "o-", color=C_NEUT, lw=2.2, ms=7, label=r"Gradual growth ($a \in [0,7]$)")
    ax1.plot(a[4:], N[4:], "o-", color=C_DANGER, lw=2.5, ms=7.5, label=r"Post-transition ($a \geq 8$)")
    k = (N[4] - N[0]) / (a[4] - a[0])
    ax1.plot(a[:5], [N[0] + k * (x - a[0]) for x in a[:5]], ":", color="#64748B",
             lw=1.8, label=f"Mean slope for $a\\leq 7$ ({k:.2f} iter/step)")
    ax1.axvline(7.5, color=C_DANGER, ls="-.", lw=1.4, alpha=0.75)
    ann(ax1, 8.2, N[5] * 0.42, "3.7-fold jump\n382 $\\rightarrow$ 1413", C_DANGER, ha="left")
    ax1.set_xlabel(r"Preconditioner reuse age $a$ (steps)")
    ax1.set_ylabel(r"Linear iterations per step, $N_{\mathrm{step}}(a)$")
    ax1.set_title("(a) Phase-transition jump (DB-1x-L10, measured)")
    ax1.set_yscale("log")
    ax1.legend(loc="upper left", framealpha=0.94)

    d = D["aging"]["diag"]["N"]
    ax2.semilogy(range(len(d)), d, "s-", color=C_WARN, lw=2.2, ms=7)
    ax2.set_xlabel("Steps after preconditioner rebuild")
    ax2.set_ylabel("Linear iteration count")
    ax2.set_title("(b) Diagonal preconditioner escalation (62 $\\rightarrow$ 9575)")
    ann(ax2, 3.0, d[3] * 0.24, r"$\approx 2.2\times$ per step", C_WARN)
    fig.tight_layout()
    save_vec(fig, "fig02_aging_phase_transition", MAIN_OUT)


# -------------------------------------------------------------------------
# MAIN FIG 4: Cost vs fixed period K (unimodality + blind-K risk)
# -------------------------------------------------------------------------
def make_fig04_cost_vs_K():
    cfgs = ["fx", "l15", "l20", "fl30", "x3", "fine"]
    fig, axes = plt.subplots(2, 3, figsize=(12.2, 6.4))
    for ax, t in zip(axes.ravel(), cfgs):
        cc = D["cost_curve"][t]
        ax.plot(cc["r1"]["K"], cc["r1"]["rel"], "o-", color=C_MAIN, lw=2.0,
                ms=5.8, label=r"$\rho = r_1$")
        ax.plot(cc["sr1"]["K"], cc["sr1"]["rel"], "s--", color=C_WARN, lw=1.8,
                ms=5.2, label=r"$\rho = s\,r_1$")
        ax.axhline(0, color=C_BEST, ls="-.", lw=1.4)
        ax.scatter([1, 1], [cc["r1"]["rel"][0], cc["sr1"]["rel"][0]], marker="*",
                   s=140, color=C_SAFE, zorder=5, edgecolor="white", lw=0.7)
        ax.set_title(LABEL[t], fontweight="bold")
        ax.set_xlabel(r"Fixed period $K$")
        ax.set_ylabel(r"Cost vs. optimal $K^*$ (%)")
        ax.set_xticks([1, 2, 3, 4, 5, 6])
        if t == cfgs[0]:
            ax.legend(loc="upper left", framealpha=0.94)
    fig.tight_layout()
    save_vec(fig, "fig04_cost_vs_K", MAIN_OUT)


# -------------------------------------------------------------------------
# MAIN FIG 5: Non-identifiability of K* under wall-clock timing noise
# -------------------------------------------------------------------------
def make_fig06_kstar():
    kr = D["kstar_rounds"]
    cfgs = kr["cfg"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 4.6),
                                   gridspec_kw={"width_ratios": [1.22, 1.0]})
    kmap = {"K1": 1, "K2": 2, "K3": 3, "K4": 4, "K5": 5, "K6": 6}
    x = np.arange(len(cfgs))
    w = 0.25
    for j, (r, col) in enumerate(zip(["r1", "r2", "r3"], [C_NEUT, C_WARN, C_DANGER])):
        ys = [kmap[kr[r][i]] for i in range(len(cfgs))]
        ax1.bar(x + (j - 1) * w, ys, w, color=col, label=f"Round {j + 1}")
    ax1.set_xticks(x)
    ax1.set_xticklabels(lbls(cfgs), rotation=15, ha="right")
    ax1.set_ylabel(r"Wall-clock optimal $K$ in each round")
    ax1.set_yticks([1, 2, 3, 4, 5])
    ax1.set_yticklabels(["$K=1$", "$K=2$", "$K=3$", "$K=4$", "$K=5$"])
    ax1.set_ylim(0, 6.4)
    ax1.set_title("(a) Per-round wall-clock optimum shifts on 5/5 cases")
    ax1.legend(ncol=3, loc="upper center", framealpha=0.94)

    ax2.axis("off")
    txt = (
        "Summary of wall-clock near-ties across rounds\n"
        "----------------------------------------------------\n"
        "Single-round winners fluctuate across K=3, 4, 5:\n\n"
        "  • DB-2x-L20 (round 2):\n"
        "      K=4: 167,811 ms  vs.  K=5: 167,865 ms\n"
        "      difference = 54 ms (0.03%)\n\n"
        "  • DB-3x-L20 (round 2):\n"
        "      K=3: 670,003 ms  vs.  K=4: 670,228 ms\n"
        "      difference = 225 ms (0.03%)\n\n"
        "Adjacent candidate periods lie inside normal timing\n"
        "noise, whereas K=1 is slower in all three rounds in\n"
        "18 of 20 configuration-period comparisons."
    )
    ax2.text(
        0.02, 0.96, txt, transform=ax2.transAxes, fontsize=9.8, va="top", ha="left",
        linespacing=1.42, color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.65", fc="#F8FAFC", ec="#CBD5E1", lw=1.1),
    )
    fig.tight_layout()
    save_vec(fig, "fig06_kstar_unidentifiable", MAIN_OUT, preview=True)


# -------------------------------------------------------------------------
# MAIN FIG 6: Online policy performance at rho = r1
# -------------------------------------------------------------------------
def make_fig07_online():
    onl = D["online"]
    cfgs = ALL7
    gap = [100 * (onl[t]["onl"] / onl[t]["fix"] - 1) for t in cfgs]
    save1 = [100 * (onl[t]["onl"] / onl[t]["K1"] - 1) for t in cfgs]
    x = np.arange(len(cfgs))
    w = 0.37
    fig, ax = plt.subplots(figsize=(11.0, 4.9))
    ax.bar(x - w / 2, gap, w, color=C_MAIN,
           label=r"Gap to hindsight-optimal $K^*$ (positive = higher cost)")
    ax.bar(x + w / 2, save1, w, color=C_BEST,
           label=r"Change relative to per-step rebuild $K=1$ (negative = savings)")
    ax.axhline(0, color="#334155", lw=1.1)
    for i in range(len(cfgs)):
        g_lbl = f"{gap[i]:+.2f}%" if abs(gap[i]) < 0.1 else f"{gap[i]:+.1f}%"
        ax.text(i - w / 2, gap[i] + 0.55, g_lbl, ha="center",
                fontsize=9.2, color=C_MAIN, fontweight="bold")
        ax.text(i + w / 2, save1[i] - 0.9, f"{save1[i]:.1f}%", ha="center", va="top",
                fontsize=9.0, color=C_BEST, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(lbls(cfgs), rotation=12, ha="right")
    for i, t in enumerate(cfgs):
        lab = "primary" if t in MAIN else ("supporting" if t in SIDE else "boundary")
        col = C_MAIN if t in MAIN else (C_WARN if t in SIDE else C_SAFE)
        ax.annotate(lab, xy=(i, 0), xycoords=("data", "axes fraction"),
                    xytext=(0, -40), textcoords="offset points",
                    ha="center", fontsize=8.8, color=col, fontweight="bold")
    ax.set_ylabel("Relative equivalent cost (%)")
    ax.set_ylim(-44, 10)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=2, frameon=False)
    fig.subplots_adjust(bottom=0.23, top=0.86)
    save_vec(fig, "fig07_online_performance", MAIN_OUT, preview=True)


# -------------------------------------------------------------------------
# MAIN FIG 7: Headline two-endpoint heuristic comparison (ranking reversal)
# -------------------------------------------------------------------------
def make_fig11_heuristics():
    H = D["heur"]
    cfgs = ALL7
    names = [
        ("onl", "Online (proposed)", C_MAIN),
        ("ch", "Base-Mult ($f=2.0$)", C_DANGER),
        ("re", "Iter-Cap ($\\tau=120$)", C_WARN),
        ("ra", "Rel-20%", C_LIGHT),
    ]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 4.9), sharey=True)
    for ax, mode, ttl in [(ax1, "r1", r"(a) Single-setup endpoint ($\rho = r_1$)"),
                          (ax2, "sr1", r"(b) Full-step endpoint ($\rho = s\,r_1$)")]:
        x = np.arange(len(cfgs))
        w = 0.20
        for j, (key, lab, col) in enumerate(names):
            ys = [100 * (H[mode][t][key] / H[mode][t]["orc"] - 1) for t in cfgs]
            ax.bar(x + (j - 1.5) * w, ys, w, color=col, label=lab)
        ax.set_xticks(x)
        ax.set_xticklabels(lbls(cfgs), rotation=18, ha="right", fontsize=9.6)
        ax.axhline(0, color="#334155", lw=1.0)
        ax.set_title(ttl)
        ax.set_yscale("symlog", linthresh=10)
        ax.set_ylim(-5, 420)
    ax1.set_ylabel("Regret vs. DP-Oracle (%, symlog)")
    ax1.text(0.03, 0.96, "Online wins: Iter-Cap 7/7,\nBase-Mult 2/7, Rel-20% 2/7\n(max online regret 7.04%)",
             transform=ax1.transAxes, fontsize=9.2, color=C_DANGER, va="top",
             bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=C_DANGER, alpha=0.94))
    ax2.text(0.03, 0.96, "Online wins: Base-Mult 6/7,\nRel-20% 7/7, Iter-Cap 2/7\n(max online regret 8.21%)",
             transform=ax2.transAxes, fontsize=9.2, color=C_BEST, va="top",
             bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=C_BEST, alpha=0.94))
    h, l = ax1.get_legend_handles_labels()
    fig.legend(h, l, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.01), frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    save_vec(fig, "fig11_heuristic_comparison", MAIN_OUT, preview=True)


# -------------------------------------------------------------------------
# MAIN FIG 8: Parameter sensitivity of Base-Mult and Iter-Cap
# -------------------------------------------------------------------------
def make_fig15_sensitivity():
    S = D["sens"]
    cfgs = ALL7
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 4.9))
    cmap = plt.get_cmap("tab10")
    for i, t in enumerate(cfgs):
        ax1.plot(S["fac"], S["ch"][t], "o-", ms=4.2, lw=1.7, color=cmap(i % 10), label=LABEL[t])
        fs = D["heur"]["r1"][t]["fs"]
        j = S["fac"].index(fs)
        ax1.plot([fs], [S["ch"][t][j]], "*", ms=15, color=cmap(i % 10),
                 markeredgecolor="white", zorder=5)
    ax1.axvline(2.0, color=C_DANGER, ls="--", lw=1.8)
    ax1.text(2.12, 76, "Default $f=2.0$\n(optimal for 0/7 cases)",
             color=C_DANGER, fontsize=9.6, va="top", fontweight="bold")
    ax1.set_xlabel(r"Base-Mult threshold multiplier $f$")
    ax1.set_ylabel("Regret vs. DP-Oracle (%)")
    ax1.set_ylim(-3, 98)
    ax1.set_xscale("log")
    ax1.set_xticks([1.05, 1.5, 2, 3, 4, 6, 10])
    ax1.get_xaxis().set_major_formatter(mticker.ScalarFormatter())
    ax1.set_title(r"(a) Base-Mult: stars mark per-case optimal $f^*$")

    for i, t in enumerate(cfgs):
        ax2.plot(S["reac"], S["re"][t], "o-", ms=4.2, lw=1.7, color=cmap(i % 10), label=LABEL[t])
        rs = D["heur"]["r1"][t]["restar"]
        if rs in S["reac"]:
            j = S["reac"].index(rs)
            ax2.plot([rs], [S["re"][t][j]], "*", ms=15, color=cmap(i % 10),
                     markeredgecolor="white", zorder=5)
    ax2.axvline(120, color=C_DANGER, ls="--", lw=1.8)
    ax2.text(125, 2.5, r"Uniform $\tau=120$", color=C_DANGER, fontsize=9.6, fontweight="bold",
             ha="left", va="center",
             bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.90))
    ax2.axvspan(40, 60, color=C_BEST, alpha=0.14)
    ax2.text(50, 290, "Dam-break optima\ncluster in 40–60", color=C_BEST, fontsize=9.2,
             ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=C_BEST, alpha=0.94))
    ax2.set_xlabel(r"Iter-Cap absolute iteration threshold $\tau$")
    ax2.set_ylabel("Regret vs. DP-Oracle (%)")
    ax2.set_yscale("symlog", linthresh=1)
    ax2.set_ylim(-0.6, 560)
    ax2.set_title(r"(b) Iter-Cap: optimal $\tau^*$ shifts to 20 on Stefan-L5")

    h, l = ax1.get_legend_handles_labels()
    fig.legend(h, l, ncol=7, loc="lower center", bbox_to_anchor=(0.5, -0.02),
               frameon=False, fontsize=9.3)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    save_vec(fig, "fig15_sensitivity", MAIN_OUT, preview=True)


# -------------------------------------------------------------------------
# MAIN FIG 9 (COMBINED 2-PANEL): Online learning overhead + Oracle-Inc 7/7 win
# -------------------------------------------------------------------------
def make_fig09_ablation_oracle():
    onl = D["online"]
    H = D["heur"]["r1"]
    cfgs = ALL7
    exp = [100 * (onl[t]["onl"] - H[t]["pf"]) / H[t]["pf"] for t in cfgs]
    gap = [100 * (onl[t]["onl"] / onl[t]["fix"] - 1) for t in cfgs]

    pfk = [100 * (H[t]["pf"] / H[t]["fix"] - 1) for t in cfgs]
    pfch2 = [100 * (H[t]["pf"] / H[t]["ch"] - 1) for t in cfgs]
    pfch = [100 * (H[t]["pf"] / H[t]["cs"] - 1) for t in cfgs]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 4.9))
    x = np.arange(len(cfgs))

    # Panel (a): Online learning overhead
    w1 = 0.38
    ax1.bar(x - w1 / 2, gap, w1, color=C_MAIN, label=r"Online gap to $K^*$")
    ax1.bar(x + w1 / 2, exp, w1, color=C_WARN, label="Online learning cost (Online $-$ Oracle-Inc)")
    for i in range(len(cfgs)):
        ax1.text(i - w1 / 2, gap[i] + 0.14, f"{gap[i]:+.2f}", ha="center",
                 fontsize=7.6, color=C_MAIN, fontweight="bold")
        ax1.text(i + w1 / 2, exp[i] + 0.14, f"{exp[i]:+.2f}", ha="center",
                 fontsize=7.6, color=C_WARN, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(lbls(cfgs), rotation=18, ha="right", fontsize=9.5)
    ax1.set_ylabel("Relative cost difference (%)")
    ax1.set_ylim(0, 8.6)
    ax1.set_title(r"(a) Endogenous online calibration overhead ($\rho = r_1$)")
    ax1.legend(loc="upper left", framealpha=0.94, fontsize=9.3)

    # Panel (b): Oracle-Inc counterfactual 7/7 win
    w2 = 0.27
    ax2.bar(x - w2, pfk, w2, color=C_BEST, label=r"vs. optimal fixed $K^*$")
    ax2.bar(x, pfch2, w2, color=C_DANGER, label=r"vs. Base-Mult ($f=2.0$)")
    ax2.bar(x + w2, pfch, w2, color=C_WARN, label=r"vs. Base-Mult (per-case optimal $f^*$)")
    ax2.axhline(0, color="#334155", lw=1.2)
    for i in range(len(cfgs)):
        for off, val, col in [(-w2, pfk[i], C_BEST), (0, pfch2[i], C_DANGER), (w2, pfch[i], C_WARN)]:
            ax2.text(i + off, val - 0.18, f"{val:.1f}", ha="center", va="top",
                     fontsize=7.2, color=col, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(lbls(cfgs), rotation=18, ha="right", fontsize=9.5)
    ax2.set_ylabel("Oracle-Inc relative cost (%) (negative = better)")
    ax2.set_ylim(-8.8, 1.3)
    ax2.set_title(r"(b) Oracle-Inc ablation beats all baselines on 7/7 cases")
    ax2.legend(loc="lower left", framealpha=0.94, fontsize=9.0)

    fig.tight_layout()
    save_vec(fig, "fig09_ablation_oracle", MAIN_OUT, preview=True)


# -------------------------------------------------------------------------
# MAIN FIG 10: ASPECT Blankenbach external validation (vector)
# -------------------------------------------------------------------------
def make_fig17_aspect():
    B = 100
    def binned(v):
        v = np.asarray(v, float)
        n = len(v) // B
        return np.arange(n) * B + B / 2, v[: n * B].reshape(n, B).mean(1)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11.2, 6.4), sharex=True,
                                   gridspec_kw={"height_ratios": [2.0, 1.15]})
    style = {
        "K1":     ("Official default $K=1$ (per-step rebuild)", C_SAFE, "-", 2.0),
        "K25":    ("Fixed period $K=25$ (near hindsight optimum)", C_BEST, "--", 1.9),
        "NEVER":  ("Never rebuild", C_DANGER, ":", 2.3),
        "ONLINE": ("Online policy (proposed, calibration-free)", C_MAIN, "-", 2.5),
    }
    for k, (lab, c, ls, lw) in style.items():
        x, y = binned(DA[k])
        ax1.plot(x, y, ls, color=c, lw=lw, label=lab, marker="o", ms=3.8)
    ax1.set_ylabel("Mean GMRES iterations\nper Stokes solve")
    ax1.set_title("(a) Mean Stokes GMRES iterations per 100 time steps")
    ax1.legend(loc="upper right", framealpha=0.94)

    rb = [s for s in DA["online_rebuild_steps"] if s >= 100]
    ax2.axvspan(0, 100, color=C_WARN, alpha=0.18, lw=0)
    ax2.annotate("Warm-up\n(100 solves)", xy=(82, 0.36), xytext=(155, 0.36),
                 ha="left", va="center", fontsize=9.5, color=C_WARN, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=C_WARN, lw=1.2),
                 bbox=dict(boxstyle="round,pad=0.28", fc="white", ec=C_WARN, alpha=0.94))
    ax2.vlines(rb, 0, 0.90, color=C_MAIN, lw=1.8)
    for a, b in zip(rb, rb[1:]):
        w = b - a
        if w >= 55:
            ax2.annotate("", (b, 0.72), (a, 0.72),
                         arrowprops=dict(arrowstyle="<->", color="#475569", lw=0.9))
            ax2.text((a + b) / 2, 0.80, str(w), ha="center", va="bottom",
                     fontsize=9.0, color="#1E293B")
        else:
            ax2.plot([a, b], [0.72, 0.72], color="#64748B", lw=0.8)
            ax2.text((a + b) / 2, 0.97, str(w), ha="center", va="bottom",
                     fontsize=8.4, color="#1E293B", rotation=90)
    ax2.set_ylim(0, 1.48)
    ax2.set_yticks([])
    ax2.set_xlabel("Time step")
    ax2.set_title("(b) Online rebuild instants and intervals after warm-up (round 1)")
    ax2.set_xlim(0, len(DA["K1"]))
    fig.tight_layout()
    save_vec(fig, "fig17_aspect_blankenbach", MAIN_OUT, preview=True)


# -------------------------------------------------------------------------
# MAIN FIG 11: Last-segment aging rate (scope indicator)
# -------------------------------------------------------------------------
def make_fig09_scope():
    de = D["delta_end"]
    cfgs = de["cfg"]
    fig, ax = plt.subplots(figsize=(9.4, 4.4))
    cols = [C_MAIN if i else C_DANGER for i in de["in_scope"]]
    ax.scatter(range(len(cfgs)), de["rate"], s=180, c=cols, zorder=4,
               edgecolor="white", lw=1.5)
    for i, r in enumerate(de["rate"]):
        dy = -20 if i == len(de["rate"]) - 1 else 12
        ax.annotate(f"{r:.1f}%", (i, r), textcoords="offset points",
                    xytext=(0, dy), ha="center", fontsize=9.8, fontweight="bold",
                    color=cols[i])
    ax.annotate(r"Stefan-L5: aging saturates beyond $a \approx 6$",
                xy=(6, 5.6), xytext=(3.1, 21), fontsize=10.0, color=C_DANGER,
                ha="center", va="center",
                arrowprops=dict(arrowstyle="->", color=C_DANGER, lw=1.3),
                bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=C_DANGER, alpha=0.94))
    ax.set_xticks(range(len(cfgs)))
    ax.set_xticklabels(lbls(cfgs), rotation=12, ha="right")
    ax.set_ylabel("Local relative increment at $t=200$,\n" + r"ages $5 \rightarrow 6$ (%)")
    ax.set_ylim(0, 68)
    fig.tight_layout()
    save_vec(fig, "fig09_scope_criterion", MAIN_OUT)


# -------------------------------------------------------------------------
# SUPP FIG S1: Never-rebuild cost multiples
# -------------------------------------------------------------------------
def make_supp_fig03():
    nr = D["never_rebuild"]
    x = np.arange(len(nr["cfg"]))
    fig, ax = plt.subplots(figsize=(9.8, 4.5))
    ax.bar(x - 0.19, nr["lower"], 0.36, color=C_MAIN,
           label="Age-effect frozen (physical-time drift retained)")
    ax.bar(x + 0.19, nr["upper"], 0.36, color=C_LIGHT, label="Archived linear-tail scenario")
    ax.set_yscale("log")
    ax.axhline(1.0, color=C_BEST, ls="--", lw=1.6, label=r"Optimal fixed period $K^* = 1\times$")
    for i, (lo, up) in enumerate(zip(nr["lower"], nr["upper"])):
        ax.text(i - 0.19, lo * 1.12, f"{lo:.1f}$\\times$", ha="center", fontsize=9.3,
                color=C_MAIN, fontweight="bold")
        ax.text(i + 0.19, up * 1.14, f"{up:.0f}$\\times$", ha="center", fontsize=9.0, color="#475569")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{LABEL[c]}\n(age {e})" for c, e in zip(nr["cfg"], nr["extrap"])])
    ax.set_ylabel("Never-rebuild cost / optimal $K^*$ (log scale)")
    ax.set_ylim(0.45, 1600)
    ax.legend(loc="upper left", framealpha=0.94)
    fig.tight_layout()
    save_vec(fig, "fig03_never_rebuild_cost", SUPP_OUT)


# -------------------------------------------------------------------------
# SUPP FIG S2: Offline scan wall-clock cost
# -------------------------------------------------------------------------
def make_supp_fig05():
    sc = D["scan_cost"]
    x = np.arange(len(sc["cfg"]))
    fig, ax = plt.subplots(figsize=(9.0, 4.4))
    ax.bar(x - 0.2, sc["solve"], 0.4, color=C_SAFE, label="Single full simulation run")
    ax.bar(x + 0.2, sc["scan"], 0.4, color=C_DANGER, label=r"Offline period sweep (5 candidate periods $\times$ 3 rounds)")
    ax.set_yscale("log")
    for i, r in enumerate(sc["ratio"]):
        ax.text(i + 0.2, sc["scan"][i] * 1.18, f"{r:.1f}$\\times$", ha="center",
                fontsize=10.0, color=C_DANGER, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(lbls(sc["cfg"]))
    ax.set_ylabel("Wall-clock time (s, log scale)")
    ax.set_ylim(5, 9500)
    ax.legend(framealpha=0.94)
    fig.tight_layout()
    save_vec(fig, "fig05_scan_cost", SUPP_OUT)


# -------------------------------------------------------------------------
# SUPP FIG S3: Live C++ vs phase-table decision barcode (100% pure vector)
# -------------------------------------------------------------------------
def make_supp_fig08():
    cfgs = ["l20", "fl30", "fx", "l15", "x3"]
    fig, axes = plt.subplots(len(cfgs), 1, figsize=(11.6, 6.4))
    for ax, t in zip(axes, cfgs):
        v = D["fig8"][t]
        mod_steps = np.flatnonzero(np.asarray(v["model"]) > 0.5) + 1
        cpp_steps = np.flatnonzero(np.asarray(v["cpp"]) > 0.5) + 1
        ax.vlines(mod_steps, 1.05, 1.95, color=C_MAIN, lw=0.9)
        ax.vlines(cpp_steps, 0.05, 0.95, color=C_NEUT, lw=0.9)
        ax.axhline(1.0, color="#CBD5E1", lw=0.6)
        ax.set_xlim(1, v["n"])
        ax.set_ylim(0, 2)
        ax.set_yticks([0.5, 1.5])
        ax.set_yticklabels(["C++", "Model"], fontsize=9.0)
        ax.set_ylabel(LABEL[t], fontsize=9.8, fontweight="bold")
        ax.grid(False)
    axes[-1].set_xlabel("Physical time step (vertical mark = rebuild)")
    fig.tight_layout()
    save_vec(fig, "fig08_decision_sequence", SUPP_OUT)


# -------------------------------------------------------------------------
# SUPP FIG S4: Low agreement vs tiny same-table cost difference (pure vector)
# -------------------------------------------------------------------------
def make_supp_fig16():
    fig, axes = plt.subplots(2, 2, figsize=(12.6, 5.8), gridspec_kw={"height_ratios": [1, 1.15]})
    for col, t in enumerate(["fine", "sth"]):
        v, bb = D["fig8"][t], D["boundary"][t]
        model, cpp = np.asarray(v["model"]), np.asarray(v["cpp"])
        first = int(np.flatnonzero(model != cpp)[0]) + 1
        for row, (lo, hi) in enumerate([(1, v["n"]), (244, 272) if t == "fine" else (98, 154)]):
            ax = axes[row, col]
            ms = np.flatnonzero(model[lo - 1 : hi] > 0.5) + lo
            cs = np.flatnonzero(cpp[lo - 1 : hi] > 0.5) + lo
            lw = 0.8 if row == 0 else 3.2
            ax.vlines(ms, 1.05, 1.95, color=C_MAIN, lw=lw)
            ax.vlines(cs, 0.05, 0.95, color=C_NEUT, lw=lw)
            ax.axhline(1.0, color="#CBD5E1", lw=0.6)
            ax.axvline(first, color=C_DANGER, ls="--", lw=1.2)
            ax.set_xlim(lo - 0.5, hi + 0.5)
            ax.set_ylim(0, 2)
            ax.set_yticks([0.5, 1.5])
            ax.set_yticklabels(["C++ live", "Model"], fontsize=9.2)
            ax.grid(False)
            ax.set_xlabel("Time step $t$ (vertical mark = rebuild)")
            if row == 0:
                ax.set_title(f"{LABEL[t]}: agreement {v['agree']:.2f}%, same-table diff {bb['price_diff']:.2f}%")
            else:
                ax.set_title(f"Local detail around first divergence ($t={lo}$--${hi}$)")
    fig.tight_layout()
    save_vec(fig, "fig16_agreement_misleading", SUPP_OUT)


# -------------------------------------------------------------------------
# SUPP FIG S5: Common DP denominator attribution (updated naming)
# -------------------------------------------------------------------------
def make_supp_fig13():
    onl = D["online"]
    H = D["heur"]["r1"]
    cfgs = ALL7
    exp = np.array([100 * (onl[t]["onl"] - H[t]["pf"]) / H[t]["orc"] for t in cfgs])
    dch = np.array([100 * (onl[t]["onl"] - H[t]["ch"]) / H[t]["orc"] for t in cfgs])
    resid = np.array([100 * (H[t]["pf"] - H[t]["ch"]) / H[t]["orc"] for t in cfgs])
    x = np.arange(len(cfgs))
    w = 0.26
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13.2, 4.9),
                                  gridspec_kw={"width_ratios": [1.45, 1.0]})
    ax.bar(x - w, dch, w, color=C_DANGER, label="Gap to Base-Mult (Online $-$ Base-Mult)")
    ax.bar(x, exp, w, color=C_WARN, label="Learning cost (Online $-$ Oracle-Inc)")
    ax.bar(x + w, resid, w, color=C_BEST, label="Residual gap (Oracle-Inc $-$ Base-Mult)")
    ax.axhline(0, color="#334155", lw=1.0)
    ax.annotate("Learning cost > gap\n(5/5 configurations trailed)", xy=(1.28, 5.0), xytext=(2.2, 9.2),
                fontsize=9.6, color="#334155", ha="center", va="top",
                arrowprops=dict(arrowstyle="->", color="#334155", lw=1.1),
                bbox=dict(boxstyle="round,pad=0.32", fc="white", ec="#94A3B8", alpha=0.95))
    ax.set_xticks(x)
    ax.set_xticklabels(lbls(cfgs), rotation=18, ha="right", fontsize=9.4)
    ax.set_ylabel("Cost difference / DP-Oracle (pp)")
    ax.set_ylim(-7.8, 9.8)
    ax.set_title("(a) Per-configuration decomposition")
    ax.legend(fontsize=8.6, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.22), frameon=False)

    ax2.scatter(dch[dch > 0], exp[dch > 0], s=115, c=C_DANGER, zorder=4, edgecolor="white",
                lw=1.2, label="Online trailed Base-Mult (5)")
    ax2.scatter(dch[dch <= 0], exp[dch <= 0], s=125, c=C_BEST, zorder=4, marker="^",
                edgecolor="white", lw=1.2, label="Online beat Base-Mult (2)")
    lim = np.linspace(-6, 9, 50)
    ax2.plot(lim, lim, "--", color="#64748B", lw=1.5, label="$y=x$")
    ax2.fill_between(lim, lim, 9.6, color=C_WARN, alpha=0.10)
    ax2.text(-5.8, 9.1, "Region where\nlearning cost > gap", fontsize=9.3, color="#92400E",
             ha="left", va="top")
    off = {"fx": (6, 6), "l15": (6, 4), "l20": (6, 4), "x3": (6, 4),
           "fine": (6, -12), "fl30": (6, -13), "sth": (-46, 7)}
    for i, t in enumerate(cfgs):
        ax2.annotate(LABEL[t], (dch[i], exp[i]), textcoords="offset points",
                     xytext=off.get(t, (6, 4)), fontsize=8.4)
    ax2.set_xlabel("Gap to Base-Mult / DP-Oracle (pp)")
    ax2.set_ylabel("Learning cost / DP-Oracle (pp)")
    ax2.set_xlim(-6.5, 9.5)
    ax2.set_ylim(-0.2, 9.6)
    ax2.set_title("(b) 5/5 trailed cases lie above $y=x$")
    ax2.legend(fontsize=8.6, loc="lower right", framealpha=0.94)
    fig.tight_layout()
    save_vec(fig, "fig13_attribution", SUPP_OUT)


if __name__ == "__main__":
    funcs = [
        make_fig10_rho_interval,
        make_fig02_aging,
        make_fig04_cost_vs_K,
        make_fig06_kstar,
        make_fig07_online,
        make_fig11_heuristics,
        make_fig15_sensitivity,
        make_fig09_ablation_oracle,
        make_fig17_aspect,
        make_fig09_scope,
        make_supp_fig03,
        make_supp_fig05,
        make_supp_fig08,
        make_supp_fig16,
        make_supp_fig13,
    ]
    bad = 0
    for fn in funcs:
        try:
            fn()
        except Exception as e:
            import traceback
            bad += 1
            print(f"FAIL {fn.__name__}: {e}")
            traceback.print_exc()
    print(f"Completed {len(funcs) - bad}/{len(funcs)} vector figure pairs (PDF + SVG).")
    assert bad == 0
