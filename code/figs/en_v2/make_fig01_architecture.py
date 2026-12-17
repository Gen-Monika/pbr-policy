#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Figure 1 (v3): Publication-grade scientific schematic of the calibration-free
online preconditioner rebuild framework on a pure white canvas.
  (a) Continuously drifting operator sequence A_t x_t = b_t and renewal trade-off
  (b) Online spatiotemporal decoupling (refreshed baseline l_t + learned aging
      increment Delta(a)) feeding the endogenous marginal-vs-average crossing
      criterion (Eq. 5), including automatic right-shift under larger rho_hat.

Outputs pure vector PDF + SVG (plus optional PNG preview via PREVIEWOUT env).
"""
import os
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial"],
    "mathtext.fontset": "dejavusans",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
    "axes.unicode_minus": False,
})

REPO_ROOT = Path(__file__).resolve().parents[3]
_DEFAULT_OUT = (REPO_ROOT / "paper" / "draft_cpc_v2" / "figs") if (REPO_ROOT / "paper" / "draft_cpc_v2").is_dir() else (REPO_ROOT / "code" / "figs" / "en_v2" / "out" / "figs")
OUT_DIR = Path(os.environ.get("FIGOUT", _DEFAULT_OUT))
PREVIEW_DIR = Path(os.environ["PREVIEWOUT"]) if os.environ.get("PREVIEWOUT") else None
OUT_DIR.mkdir(parents=True, exist_ok=True)
if PREVIEW_DIR is not None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

C_NAVY   = "#1B4965"
C_BLUE   = "#2B6CB0"
C_SKY    = "#8AB6D6"
C_TEAL   = "#1E7F6D"
C_AMBER  = "#C86D14"
C_CORAL  = "#E2955A"
C_RED    = "#B83B3B"
C_INK    = "#1E293B"
C_MUTED  = "#64748B"
C_GRID   = "#E2E8F0"
C_REUSE  = "#EAF4F8"
C_REBLD  = "#FDF0EC"


def rbox(ax, x, y, w, h, fc="#FFFFFF", ec="#334155", lw=1.0, r=0.06, z=2, ls="-"):
    p = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=z,
    )
    ax.add_patch(p)
    return p


def arrow(ax, p1, p2, color=C_INK, lw=1.25, rad=0.0, style="-|>", ms=10, z=5, ls="-"):
    a = FancyArrowPatch(
        p1, p2,
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle=style,
        mutation_scale=ms,
        color=color, linewidth=lw, linestyle=ls, zorder=z,
    )
    ax.add_patch(a)
    return a


def style_axis(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#475569")
    ax.spines["bottom"].set_color("#475569")
    ax.spines["left"].set_linewidth(0.95)
    ax.spines["bottom"].set_linewidth(0.95)
    ax.tick_params(colors="#334155", labelsize=8.3, width=0.9, length=3.5)
    ax.set_facecolor("white")


def build_fig01():
    fig = plt.figure(figsize=(11.8, 7.35), facecolor="white")

    # =========================================================================
    # PANEL (a): Top timeline on crisp pure white background
    # =========================================================================
    ax_a = fig.add_axes([0.022, 0.635, 0.956, 0.340])
    ax_a.set_xlim(0, 12.0)
    ax_a.set_ylim(0, 3.05)
    ax_a.axis("off")

    ax_a.text(
        0.06, 2.86,
        "(a) Continuously drifting operator sequence $A_t x_t = b_t$ and renewal trade-off",
        fontsize=11.0, fontweight="bold", color=C_NAVY, va="center", ha="left",
    )

    leg_items = [
        (7.20, C_AMBER, "#8C4A0A", r"Setup $\rho$"),
        (8.30, C_TEAL,  "#135E50", r"Fresh $N(t,0)$"),
        (9.64, C_SKY,   C_NAVY,    r"Reuse $N(t,a)$"),
        (10.95, C_CORAL, C_RED,    r"Aged step"),
    ]
    ly = 2.86
    for bx, fc, ec, lab in leg_items:
        rbox(ax_a, bx, ly - 0.08, 0.19, 0.16, fc=fc, ec=ec, lw=0.8, r=0.025, z=3)
        ax_a.text(bx + 0.24, ly, lab, ha="left", va="center", fontsize=8.3, color=C_INK)

    ax_a.plot([0.06, 11.94], [2.62, 2.62], color=C_GRID, lw=0.9)

    n_steps = 11
    x0 = 0.24
    step_w = 0.82
    gap = 0.23
    bar_y = 0.72

    rebuilds = {0, 4, 8}
    ages = [0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2]
    heights = [0.46, 0.58, 0.78, 1.04, 0.49, 0.62, 0.84, 1.12, 0.47, 0.60, 0.78]
    labels = [
        "$A_1$", "$A_2$", "$A_3$", "$A_4$",
        "$A_5$", "$A_6$", "$A_7$", "$A_8$",
        "$A_9$", "$A_{10}$", "$A_{11}$",
    ]

    c2_x1 = x0 + 4 * (step_w + gap) - 0.09
    c2_x2 = x0 + 8 * (step_w + gap) + step_w + 0.09
    rbox(ax_a, c2_x1, 0.56, c2_x2 - c2_x1, 1.98, fc="#F8FAFC", ec="#CBD5E1", lw=0.9, ls="--", r=0.08, z=0)

    for i in range(n_steps):
        xi = x0 + i * (step_w + gap)
        drift = i / (n_steps - 1)
        is_rb = i in rebuilds
        tile_fc = (0.91 - 0.28 * drift, 0.95 - 0.18 * drift, 0.98 - 0.08 * drift)
        rbox(ax_a, xi, bar_y, step_w, 0.40, fc=tile_fc, ec=C_NAVY if is_rb else "#64748B",
             lw=1.25 if is_rb else 0.85, r=0.05, z=3)
        ax_a.text(xi + step_w / 2, bar_y + 0.20, labels[i],
                  ha="center", va="center", fontsize=9.4,
                  fontweight="bold" if is_rb else "normal", color="#0F172A", zorder=4)

        h = heights[i]
        bar_fc = C_TEAL if is_rb else (C_CORAL if ages[i] == 3 else C_SKY)
        if is_rb:
            h_iter = h
            h_rho = 0.36
            rbox(ax_a, xi + 0.15, bar_y + 0.46, step_w - 0.30, h_iter,
                 fc=C_TEAL, ec="#135E50", lw=0.85, r=0.03, z=3)
            rbox(ax_a, xi + 0.15, bar_y + 0.46 + h_iter + 0.03, step_w - 0.30, h_rho,
                 fc=C_AMBER, ec="#8C4A0A", lw=0.85, r=0.03, z=3)
            if i == 0:
                ax_a.text(xi + step_w / 2, bar_y + 0.46 + h_iter + 0.03 + h_rho / 2,
                          r"$\rho$", ha="center", va="center", fontsize=8.8,
                          fontweight="bold", color="white", zorder=5)
                ax_a.text(xi + step_w / 2, bar_y + 0.46 + h_iter / 2,
                          r"$N_0$", ha="center", va="center", fontsize=7.8,
                          color="white", zorder=5)
            top_y = bar_y + 0.46 + h_iter + 0.03 + h_rho + 0.06
            ax_a.text(xi + step_w / 2, top_y, "rebuild\n($a{=}0$)", ha="center", va="bottom",
                      fontsize=7.7, color=C_TEAL, fontweight="bold", linespacing=1.06, zorder=4)
        else:
            rbox(ax_a, xi + 0.15, bar_y + 0.46, step_w - 0.30, h,
                 fc=bar_fc, ec=C_NAVY if ages[i] < 3 else C_RED, lw=0.85, r=0.03, z=3)
            top_y = bar_y + 0.46 + h + 0.06
            ax_a.text(xi + step_w / 2, top_y, f"$a{{=}}{ages[i]}$", ha="center", va="bottom",
                      fontsize=8.3, color=C_RED if ages[i] == 3 else C_MUTED,
                      fontweight="bold" if ages[i] == 3 else "normal", zorder=4)

    arrow(ax_a, (0.24, 0.28), (3.85, 0.28), color=C_MUTED, lw=1.25, ms=9)
    ax_a.text(2.05, 0.37, "Physical time $t$ (darker = drifted $A_t$)",
              ha="center", va="bottom", fontsize=8.5, color=C_MUTED)

    b_x1 = x0 + 4 * (step_w + gap)
    b_x2 = x0 + 8 * (step_w + gap) + step_w
    ax_a.plot([b_x1, b_x1, b_x2, b_x2], [0.52, 0.40, 0.40, 0.52], color=C_NAVY, lw=1.15)
    ax_a.text((b_x1 + b_x2) / 2, 0.17,
              r"One renewal cycle: setup $\rho$ amortized over $a=0,\dots,K{-}1$, then trigger at $A_9$",
              ha="center", va="center", fontsize=8.7, color=C_NAVY)

    fig.add_artist(plt.Line2D([0.028, 0.972], [0.616, 0.616], color="#CBD5E1", lw=0.9))

    fig.text(
        0.028, 0.588,
        "(b) Online spatiotemporal decoupling and marginal-versus-average rebuild mechanism (Eq. 5)",
        fontsize=11.0, fontweight="bold", color=C_NAVY, va="center", ha="left",
    )

    # =========================================================================
    # PANEL (b) LEFT: Two decoupled coordinate plots
    # =========================================================================
    l_t = 40.0
    rho_hat = 140.0
    rho_hi = 205.0
    deltas_c = np.array([0.0, 12.0, 28.0, 48.0, 68.0, 92.0])
    ages_full = np.array([0, 1, 2, 3, 4, 5])
    n_pred = l_t + deltas_c
    a_eval = np.array([1, 2, 3, 4, 5])
    c_bar = np.array([(rho_hat + np.sum(n_pred[:a])) / a for a in a_eval])
    c_bar_hi = np.array([(rho_hi + np.sum(n_pred[:a])) / a for a in a_eval])

    # (b-1) Physical-time baseline drift -> refreshed l_t
    ax_b1 = fig.add_axes([0.075, 0.355, 0.295, 0.172])
    style_axis(ax_b1)
    t_grid = np.linspace(1, 120, 120)
    base_curve = (38 + 19 * np.exp(-((t_grid - 46) / 22.0) ** 2)
                  - 8 * np.exp(-((t_grid - 95) / 18.0) ** 2)
                  + 2.0 * np.sin(t_grid / 7.5))
    ax_b1.plot(t_grid, base_curve, color="#94A3B8", lw=1.35)
    rb_ts = np.array([15, 32, 48, 63, 79, 94, 110])
    rb_vals = np.interp(rb_ts, t_grid, base_curve)
    ax_b1.scatter(rb_ts[:-1], rb_vals[:-1], s=24, facecolor="white", edgecolor=C_TEAL, lw=1.25, zorder=4)
    ax_b1.scatter([rb_ts[-1]], [rb_vals[-1]], s=46, facecolor=C_TEAL, edgecolor="white", lw=0.8, zorder=5)
    ax_b1.hlines(rb_vals[-1], rb_ts[-1], 124, colors=C_TEAL, linestyles="--", lw=1.15, zorder=3)

    ax_b1.annotate(
        r"re-observed $\ell_t$",
        xy=(rb_ts[-1], rb_vals[-1]), xytext=(68, 55),
        fontsize=8.3, fontweight="bold", color=C_TEAL,
        arrowprops=dict(arrowstyle="-|>", color=C_TEAL, lw=1.0, connectionstyle="arc3,rad=-0.16"),
    )
    ax_b1.text(3.5, 60.0, r"No temporal model for $N(t,0)$", fontsize=7.8, color=C_MUTED, style="italic")

    ax_b1.set_xlim(0, 124)
    ax_b1.set_ylim(24, 66)
    ax_b1.set_xticks([0, 40, 80, 120])
    ax_b1.set_yticks([30, 45, 60])
    ax_b1.set_xlabel("Physical step $t$", fontsize=8.4, color=C_INK, labelpad=2)
    ax_b1.set_ylabel("Fresh iters", fontsize=8.4, color=C_INK, labelpad=2)
    ax_b1.set_title(r"1. Refreshed baseline $\ell_t$ (physical drift)", fontsize=9.0,
                    fontweight="bold", color=C_TEAL, loc="left", pad=5)

    # (b-2) Learned aging increment Delta(a)
    ax_b2 = fig.add_axes([0.075, 0.078, 0.295, 0.172])
    style_axis(ax_b2)
    ages_obs2 = np.array([0, 1, 2, 3])
    rng = np.random.default_rng(7)
    for a_i, d_i in zip(ages_obs2[1:], deltas_c[1:4]):
        ax_b2.scatter(a_i + rng.normal(0, 0.055, size=7), d_i + rng.normal(0, 3.0, size=7),
                      s=13, color=C_SKY, alpha=0.65, edgecolors="none", zorder=2)
    ax_b2.plot(ages_obs2, deltas_c[:4], "-o", color=C_BLUE, lw=1.7, ms=5.0,
               markerfacecolor=C_BLUE, markeredgecolor="white", markeredgewidth=0.7, zorder=4)
    ax_b2.plot([3, 4], [deltas_c[3], deltas_c[4]], "--o", color=C_BLUE, lw=1.45, ms=5.0,
               markerfacecolor="white", markeredgecolor=C_BLUE, markeredgewidth=1.3, zorder=4)
    ax_b2.annotate(
        "online median\nby age $a$",
        xy=(2, deltas_c[2]), xytext=(0.10, 46),
        fontsize=7.8, color=C_BLUE, fontweight="bold", linespacing=1.12,
        arrowprops=dict(arrowstyle="-|>", color=C_BLUE, lw=0.95, connectionstyle="arc3,rad=0.14"),
    )
    ax_b2.annotate(
        "secant\n(unseen $a$)",
        xy=(3.84, 65.5), xytext=(2.20, 67),
        fontsize=7.7, color=C_MUTED, style="italic", linespacing=1.08, ha="center", va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_MUTED, lw=0.9),
    )
    ax_b2.set_xlim(-0.2, 4.35)
    ax_b2.set_ylim(-5, 82)
    ax_b2.set_xticks([0, 1, 2, 3, 4])
    ax_b2.set_yticks([0, 30, 60])
    ax_b2.set_xlabel("Reuse age $a$", fontsize=8.4, color=C_INK, labelpad=2)
    ax_b2.set_ylabel(r"Increment $\Delta(a)$", fontsize=8.4, color=C_INK, labelpad=2)
    ax_b2.set_title(r"2. Learned aging increment $\Delta(a)$",
                    fontsize=9.0, fontweight="bold", color=C_BLUE, loc="left", pad=5)

    # Clean gutter connector arrows (zero overlap with Panel 3 y-axis)
    ax_g = fig.add_axes([0.372, 0.078, 0.062, 0.450])
    ax_g.set_xlim(0, 1)
    ax_g.set_ylim(0, 1)
    ax_g.axis("off")

    arrow(ax_g, (0.04, 0.72), (0.86, 0.56), color=C_TEAL, lw=1.45, rad=-0.12, ms=10)
    ax_g.text(0.46, 0.68, r"$\ell_t$", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color=C_TEAL)

    arrow(ax_g, (0.04, 0.24), (0.86, 0.40), color=C_BLUE, lw=1.45, rad=0.12, ms=10)
    ax_g.text(0.46, 0.26, r"$\Delta(a)$", ha="center", va="top", fontsize=9.0, fontweight="bold", color=C_BLUE)

    # =========================================================================
    # PANEL (b) RIGHT: Endogenous Marginal-vs-Average Crossing Geometry
    # =========================================================================
    ax_c = fig.add_axes([0.485, 0.078, 0.485, 0.388])
    style_axis(ax_c)

    x_cross = 3.0 + (c_bar[2] - n_pred[3]) / ((n_pred[4] - n_pred[3]) - (c_bar[3] - c_bar[2]))

    ax_c.axvspan(0.65, x_cross, color=C_REUSE, alpha=0.55, zorder=0)
    ax_c.axvspan(x_cross, 5.25, color=C_REBLD, alpha=0.55, zorder=0)
    ax_c.axvline(x_cross, color=C_RED, lw=0.95, ls=":", alpha=0.75, zorder=1)

    ax_c.axhline(l_t, color=C_TEAL, lw=1.1, ls="--", alpha=0.75, zorder=1)
    ax_c.text(5.20, l_t + 2.5, r"refreshed baseline $\ell_t$", ha="right", va="bottom",
              fontsize=7.9, color=C_TEAL, fontweight="bold")

    ax_c.annotate(
        "", xy=(1.0, c_bar[0]), xytext=(1.0, l_t),
        arrowprops=dict(arrowstyle="<->", color=C_AMBER, lw=1.25), zorder=3,
    )
    ax_c.text(1.07, 0.50 * (l_t + c_bar[0]) - 6.0,
              r"live $\hat{\rho} =$" + "\n" + r"$\mathrm{med}(t_{\mathrm{setup}}/t_{\mathrm{iter}})$",
              ha="left", va="center", fontsize=7.5, fontweight="bold", color=C_AMBER,
              linespacing=1.18, zorder=4)

    ax_c.plot(a_eval[:4], c_bar[:4], "-s", color=C_AMBER, lw=2.3, ms=5.8,
              markerfacecolor=C_AMBER, markeredgecolor="white", markeredgewidth=0.8,
              label=r"Running average $\bar{c}_t(\hat{\rho})$", zorder=4)
    ax_c.plot(a_eval[3:], c_bar[3:], ":s", color=C_AMBER, lw=1.3, ms=4.2,
              markerfacecolor="white", markeredgecolor=C_AMBER, alpha=0.7, zorder=3)

    ax_c.plot(ages_full[:5], n_pred[:5], "-o", color=C_NAVY, lw=2.3, ms=5.8,
              markerfacecolor=C_NAVY, markeredgecolor="white", markeredgewidth=0.8,
              label=r"Predicted next step $\ell_t{+}\max(0,\Delta(a))$", zorder=4)
    ax_c.plot(ages_full[4:], n_pred[4:], ":o", color=C_NAVY, lw=1.3, ms=4.2,
              markerfacecolor="white", markeredgecolor=C_NAVY, alpha=0.65, zorder=3)

    ax_c.plot(a_eval, c_bar_hi, "--s", color="#94A3B8", lw=1.25, ms=4.0,
              markerfacecolor="white", markeredgecolor="#64748B",
              label=r"Larger $\hat{\rho}$ (crossing shifts right)", zorder=2)
    ax_c.annotate(
        r"larger $\hat{\rho} \Rightarrow$ longer cycle",
        xy=(2.75, np.interp(2.75, a_eval, c_bar_hi)), xytext=(1.75, 194),
        fontsize=7.9, color="#475569", style="italic",
        arrowprops=dict(arrowstyle="-|>", color="#64748B", lw=0.95, connectionstyle="arc3,rad=0.16"),
        zorder=5,
    )

    ax_c.scatter([4], [n_pred[4]], s=150, facecolor="none", edgecolor=C_RED, lw=2.0, zorder=6)
    ax_c.plot([4, 4], [c_bar[3], n_pred[4]], color=C_RED, lw=1.8, zorder=5)

    ax_c.text(2.15, 254, "REUSE", ha="center", va="top", fontsize=9.0, fontweight="bold", color=C_NAVY)
    ax_c.text(2.15, 236, r"$\ell_t{+}\max(0,\Delta(a)) \leq \bar{c}_t(\hat{\rho})$" + "\n(pulls average down)",
              ha="center", va="top", fontsize=7.4, color="#334155", linespacing=1.18)

    ax_c.text(4.42, 254, "REBUILD", ha="center", va="top", fontsize=9.0, fontweight="bold", color=C_RED)
    ax_c.text(4.42, 236, r"$\ell_t{+}\max(0,\Delta(a)) > \bar{c}_t(\hat{\rho})$" + "\n(would raise average)",
              ha="center", va="top", fontsize=7.4, color=C_RED, linespacing=1.18)

    ax_c.annotate(
        "Trigger at $a{=}4$\n" + r"(reset $a \leftarrow 0$, refresh $\ell_t$)",
        xy=(4.0, n_pred[4] + 5), xytext=(4.38, 174),
        ha="center", va="center", fontsize=7.8, fontweight="bold", color=C_RED, linespacing=1.15,
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=C_RED, lw=0.9),
        arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=1.25, connectionstyle="arc3,rad=0.14"),
        zorder=7,
    )

    ax_c.legend(
        loc="lower left", bbox_to_anchor=(-0.01, 1.01), ncol=2,
        frameon=False, fontsize=7.9, columnspacing=1.0, handlelength=2.0,
        handletextpad=0.45, borderaxespad=0.0,
    )

    ax_c.set_xlim(0.55, 5.25)
    ax_c.set_ylim(20, 264)
    ax_c.set_xticks([1, 2, 3, 4, 5])
    ax_c.set_xticklabels(["$a{=}1$", "$a{=}2$", "$a{=}3$", "$a{=}4$", "$a{=}5$"])
    ax_c.set_yticks([50, 100, 150, 200, 250])
    ax_c.set_xlabel("Candidate reuse age $a$ within current cycle", fontsize=8.6, color=C_INK, labelpad=3)
    ax_c.set_ylabel("Equivalent step cost (iterations)", fontsize=8.6, color=C_INK, labelpad=3)
    ax_c.set_title("3. Endogenous crossing criterion (no preset trigger threshold)",
                   fontsize=9.0, fontweight="bold", color=C_NAVY, loc="left", pad=38)

    for ext in ("pdf", "svg"):
        p = OUT_DIR / f"fig01_architecture.{ext}"
        fig.savefig(p, bbox_inches="tight", facecolor="white")
        print("Saved:", p)
    if PREVIEW_DIR is not None:
        prev = PREVIEW_DIR / "fig01_architecture_preview.png"
        fig.savefig(prev, dpi=220, bbox_inches="tight", facecolor="white")
        print("Preview:", prev)
    plt.close(fig)


if __name__ == "__main__":
    build_fig01()
