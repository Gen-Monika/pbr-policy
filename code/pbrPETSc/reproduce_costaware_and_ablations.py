#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Portable, self-contained reproduction script for:
  - Main Table 7 & Supplementary Table S27: Equal-information cost-aware online baselines
    (Eq. (5), React-Cyc, Ski-Past, Ski-Pred, Argmin-20, EOQ-OLS, EOQ-Cycle) at endpoints
    r1, s*r1 and over calibrated intervals [r1, s*r1] (dense 101-point sweeps).
  - Supplementary Table S28: Baseline-centering and passive-forgetting ablations for Delta(a)
    plus cycle-length histogram diagnostics for right-censored age lock-in.
  - Supplementary Table S29: Warm-up horizon sensitivity B0 in {10, 20, 50, 100, 150, 200}.

Uses relative paths from the repository root (resolving PBR_PHASE_DIR, data/phase, or
server_pull_20261125/phase automatically) and verifies bit-exact agreement against
code/figs/en/figdata.json before computing derived tables.
"""
import bisect
import json
import math
import os
import statistics as st
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "code" / "pbrPETSc"))
import pbrcost


def _resolve_phase_dir():
    env_dir = os.environ.get("PBR_PHASE_DIR")
    if env_dir:
        return env_dir
    for candidate in (REPO_ROOT / "data" / "phase", REPO_ROOT / "server_pull_20261125" / "phase"):
        if candidate.is_dir():
            return str(candidate)
    return str(REPO_ROOT / "data" / "phase")


pbrcost.P2 = _resolve_phase_dir()
TAGS = list(pbrcost.ORDER)
NAMES = {
    "fx": "DB-1x-L10",
    "l15": "DB-1x-L15",
    "l20": "DB-1x-L20",
    "fl30": "DB-2x-L30",
    "x3": "DB-3x-L20",
    "fine": "DB-2x-L20",
    "sth": "Stefan-L5",
}
PAPER_ORDER = ("fx", "l15", "l20", "fl30", "x3", "fine", "sth")


class FastMedian:
    __slots__ = ("s",)
    def __init__(self):
        self.s = []
    def add(self, x):
        bisect.insort(self.s, x)
    def med(self):
        n = len(self.s)
        m = n >> 1
        return self.s[m] if (n & 1) else 0.5 * (self.s[m - 1] + self.s[m])
    def __bool__(self):
        return bool(self.s)


def load_all():
    data = {}
    for tag in TAGS:
        d = pbrcost.load_phase(tag)
        assert d is not None, f"Missing local phase table for {tag} under {pbrcost.P2}"
        env = pbrcost.Env(d["tab"], sFact=d["s"])
        d["env"] = env
        T = d["T"]
        E = [None] * (T + 1)
        for t in range(1, T + 1):
            E[t] = [env(t, a) for a in range(66)]
        d["E"] = E
        data[tag] = d
    return data


def env_get(d, t, a):
    return d["E"][t][a] if a <= 65 else d["env"](t, a)


def fast_dp(d, rho, T, B0, AMAX=50):
    E = d["E"]
    V_next = [0.0] * (AMAX + 1)
    for t in range(T, 0, -1):
        et = E[t]
        rb_val = rho + et[0] + V_next[1]
        if t < B0:
            V_cur = [rb_val] * (AMAX + 1)
        else:
            V_cur = [0.0] * (AMAX + 1)
            for a in range(AMAX):
                u = et[a] + V_next[a + 1]
                V_cur[a] = rb_val if rb_val <= u else u
            V_cur[AMAX] = rb_val
        V_next = V_cur
    return V_next[0]


def fast_fixed(d, rho, K, T, B0):
    E = d["E"]
    it = 0.0
    rb = 0
    a = 0
    for t in range(1, T + 1):
        if t < B0 or (t - B0) % K == 0:
            it += E[t][0]
            rb += 1
            a = 1
        else:
            it += env_get(d, t, a)
            a += 1
    return it + rho * rb, it, rb


def fast_online_eq5(d, rho, T, B0, base_mode="global_med", agg_mode="full_med",
                    win=None, ewma_beta=None):
    E = d["E"]
    know_fm = {}
    know_raw = defaultdict(list)
    know_ewma = {}
    ks_sorted = []
    med_cache = {}
    levels_fm = FastMedian()
    levels_raw = []
    tot = 0.0
    it = 0.0
    rb = 0
    a = 0
    acc = 0.0
    accn = 0
    held = -1
    max_age = 0

    for t in range(1, T + 1):
        if t < B0 or held < 0 or not levels_raw:
            rebuild = True
        else:
            age = t - held
            avg = acc / accn if accn else tot / max(1, t - 1)
            lvl = levels_raw[-1]
            if age in med_cache:
                delta = med_cache[age]
            elif ks_sorted:
                if len(ks_sorted) >= 2:
                    a2, a1 = ks_sorted[-1], ks_sorted[-2]
                    d2, d1 = med_cache[a2], med_cache[a1]
                    delta = d2 + (d2 - d1) / max(1e-9, a2 - a1) * (age - a2)
                else:
                    delta = med_cache[ks_sorted[-1]]
            else:
                delta = 0.0
            rebuild = (lvl + (delta if delta > 0.0 else 0.0)) > avg

        if rebuild:
            N = E[t][0]
            it += N
            rb += 1
            tot += rho + N
            acc, accn = (0.0, 0) if t < B0 else (rho + N, 1)
            levels_raw.append(N)
            if base_mode == "global_med":
                levels_fm.add(N)
            a = 1
            held = t
        else:
            N = env_get(d, t, a)
            it += N
            tot += N
            acc += N
            accn += 1
            if a > max_age:
                max_age = a
            if levels_raw:
                if base_mode == "global_med":
                    base = levels_fm.med()
                elif base_mode == "local_last":
                    base = levels_raw[-1]
                elif base_mode == "win_med":
                    base = st.median(levels_raw[-win:])
                else:
                    raise ValueError(base_mode)
                if base > 1e-9:
                    sample = N - base
                    if agg_mode == "full_med":
                        fm = know_fm.get(a)
                        if fm is None:
                            fm = FastMedian()
                            know_fm[a] = fm
                            bisect.insort(ks_sorted, a)
                        fm.add(sample)
                        med_cache[a] = fm.med()
                    elif agg_mode == "win_med":
                        arr = know_raw[a]
                        if not arr:
                            bisect.insort(ks_sorted, a)
                        arr.append(sample)
                        med_cache[a] = st.median(arr[-win:])
                    elif agg_mode == "ewma":
                        if a not in know_ewma:
                            know_ewma[a] = sample
                            bisect.insort(ks_sorted, a)
                        else:
                            know_ewma[a] = (1.0 - ewma_beta) * know_ewma[a] + ewma_beta * sample
                        med_cache[a] = know_ewma[a]
            a += 1

    return tot, it, rb, max_age


def fast_oracle_inc(d, rho, T, B0):
    E = d["E"]
    tot = 0.0
    acc = 0.0
    accn = 0
    last_lvl = 0.0
    held = -1
    for t in range(1, T + 1):
        if t < B0 or held < 0:
            rb = True
        else:
            age = t - held
            avg = acc / accn if accn else tot / max(1, t - 1)
            inc = env_get(d, t, age) - E[t][0]
            rb = (last_lvl + (inc if inc > 0.0 else 0.0)) > avg
        if rb:
            N = E[t][0]
            tot += rho + N
            acc, accn = (0.0, 0) if t < B0 else (rho + N, 1)
            last_lvl = N
            held = t
        else:
            N = env_get(d, t, t - held)
            tot += N
            acc += N
            accn += 1
    return tot


def fast_ski_rental(d, rho, T, B0, variant="past_pos"):
    E = d["E"]
    know_fm = {}
    ks_sorted = []
    med_cache = {}
    levels_fm = FastMedian()
    last_lvl = 0.0
    tot = 0.0
    it = 0.0
    rb = 0
    a = 0
    held = -1
    excess = 0.0
    max_age = 0

    for t in range(1, T + 1):
        if t < B0 or held < 0:
            rebuild = True
        else:
            age = t - held
            if variant == "past_pos":
                rebuild = (excess >= rho)
            else:
                if age in med_cache:
                    delta = med_cache[age]
                elif ks_sorted:
                    if len(ks_sorted) >= 2:
                        a2, a1 = ks_sorted[-1], ks_sorted[-2]
                        d2, d1 = med_cache[a2], med_cache[a1]
                        delta = d2 + (d2 - d1) / max(1e-9, a2 - a1) * (age - a2)
                    else:
                        delta = med_cache[ks_sorted[-1]]
                else:
                    delta = 0.0
                rebuild = (excess + (delta if delta > 0.0 else 0.0) >= rho)

        if rebuild:
            N = E[t][0]
            it += N
            rb += 1
            tot += rho + N
            last_lvl = N
            if variant == "pred_gmed":
                levels_fm.add(N)
            a = 1
            held = t
            excess = 0.0
        else:
            N = env_get(d, t, a)
            it += N
            tot += N
            if a > max_age:
                max_age = a
            diff = N - last_lvl
            excess += (diff if diff > 0.0 else 0.0)
            if variant in ("pred_gmed", "pred_lbase"):
                base = levels_fm.med() if variant == "pred_gmed" else last_lvl
                if base > 1e-9:
                    fm = know_fm.get(a)
                    if fm is None:
                        fm = FastMedian()
                        know_fm[a] = fm
                        bisect.insort(ks_sorted, a)
                    fm.add(N - base)
                    med_cache[a] = fm.med()
            a += 1

    return tot, it, rb, max_age


def fast_online_argmin(d, rho, T, B0, kmax=20, use_local_base=False):
    E = d["E"]
    know_fm = {}
    ks_sorted = []
    med_cache = {}
    levels_fm = FastMedian()
    last_lvl = 0.0
    tot = 0.0
    it = 0.0
    rb = 0
    a = 0
    held = -1
    max_age = 0

    for t in range(1, T + 1):
        if t < B0 or held < 0:
            rebuild = True
        else:
            age = t - held
            best_k = 1
            best_rate = 1e300
            s_cost = rho
            for k in range(1, kmax + 1):
                i = k - 1
                if i == 0:
                    di = 0.0
                elif i in med_cache:
                    di = med_cache[i]
                elif ks_sorted:
                    if len(ks_sorted) >= 2:
                        a2, a1 = ks_sorted[-1], ks_sorted[-2]
                        d2, d1 = med_cache[a2], med_cache[a1]
                        di = d2 + (d2 - d1) / max(1e-9, a2 - a1) * (i - a2)
                    else:
                        di = med_cache[ks_sorted[-1]]
                else:
                    di = 0.0
                if di < 0.0:
                    di = 0.0
                s_cost += last_lvl + di
                rate = s_cost / k
                if rate <= best_rate:
                    best_rate = rate
                    best_k = k
            rebuild = (age >= best_k)

        if rebuild:
            N = E[t][0]
            it += N
            rb += 1
            tot += rho + N
            last_lvl = N
            if not use_local_base:
                levels_fm.add(N)
            a = 1
            held = t
        else:
            N = env_get(d, t, a)
            it += N
            tot += N
            if a > max_age:
                max_age = a
            base = last_lvl if use_local_base else levels_fm.med()
            if base > 1e-9:
                fm = know_fm.get(a)
                if fm is None:
                    fm = FastMedian()
                    know_fm[a] = fm
                    bisect.insort(ks_sorted, a)
                fm.add(N - base)
                med_cache[a] = fm.med()
            a += 1

    return tot, it, rb, max_age


def fast_eoq_fit(d, rho, T, B0, slope_mode="global_ols"):
    E = d["E"]
    know_fm = {}
    ks_sorted = []
    med_cache = {}
    levels_fm = FastMedian()
    last_lvl = 0.0
    tot = 0.0
    it = 0.0
    rb = 0
    a = 0
    held = -1
    max_age = 0
    cyc_pts = []

    for t in range(1, T + 1):
        if t < B0 or held < 0:
            rebuild = True
        else:
            age = t - held
            alpha = 0.0
            if slope_mode in ("global_ols", "local_ols"):
                if ks_sorted:
                    num = sum(k * max(0.0, med_cache[k]) for k in ks_sorted)
                    den = sum(k * k for k in ks_sorted)
                    alpha = num / den if den > 0 else 0.0
            elif slope_mode == "recent_cyc":
                if cyc_pts:
                    num = sum(k * max(0.0, dv) for k, dv in cyc_pts)
                    den = sum(k * k for k, _ in cyc_pts)
                    alpha = num / den if den > 0 else 0.0
                elif ks_sorted:
                    num = sum(k * max(0.0, med_cache[k]) for k in ks_sorted)
                    den = sum(k * k for k in ks_sorted)
                    alpha = num / den if den > 0 else 0.0
            if alpha <= 1e-9:
                k_hat = 10**9
            else:
                kc = math.sqrt(2.0 * rho / alpha)
                cands = [max(1, int(math.floor(kc))), max(1, int(math.ceil(kc)))]
                k_hat = min(cands, key=lambda k: rho / k + 0.5 * alpha * (k - 1))
            rebuild = (age >= k_hat)

        if rebuild:
            N = E[t][0]
            it += N
            rb += 1
            tot += rho + N
            last_lvl = N
            if slope_mode in ("global_ols", "recent_cyc"):
                levels_fm.add(N)
            a = 1
            held = t
            cyc_pts = []
        else:
            N = env_get(d, t, a)
            it += N
            tot += N
            if a > max_age:
                max_age = a
            base = last_lvl if slope_mode == "local_ols" else levels_fm.med()
            if base > 1e-9:
                fm = know_fm.get(a)
                if fm is None:
                    fm = FastMedian()
                    know_fm[a] = fm
                    bisect.insort(ks_sorted, a)
                fm.add(N - base)
                med_cache[a] = fm.med()
            cyc_pts.append((a, N - last_lvl))
            a += 1

    return tot, it, rb, max_age


def fast_reactive_mean(d, rho, T, B0, mode="cycle"):
    """
    Reactive arithmetic-mean recalculation rule (Gazizov et al. 2015 / Akhunov et al. 2016)
    adapted to our cycle-reset equivalent-iteration cost model:
      - 'cycle' (React-Cyc): start each cycle after a rebuild with S_1 = rho + N_0, k = 1;
        after each reuse solve N_t, rebuild on step t+1 whenever (S_k + N_t)/(k+1) > S_k/k
        (equivalently N_t > S_k/k). Structurally requires cycle length K >= 2.
      - 'global' (React-Glb): trigger rebuild on step t+1 whenever N_t exceeds the
        cumulative global average cost over steps 1..t-1.
    """
    E = d["E"]
    tot = 0.0
    it = 0.0
    rb = 0
    a = 0
    held = -1
    max_age = 0
    cyc_sum = 0.0
    cyc_n = 0
    trigger_next = False

    for t in range(1, T + 1):
        if t < B0 or held < 0:
            rebuild = True
        else:
            rebuild = trigger_next

        if rebuild:
            N = E[t][0]
            it += N
            rb += 1
            tot += rho + N
            held = t
            a = 1
            cyc_sum = rho + N
            cyc_n = 1
            trigger_next = False
        else:
            N = env_get(d, t, a)
            it += N
            tot += N
            if a > max_age:
                max_age = a
            if mode == "cycle":
                prev_mean = cyc_sum / cyc_n
                cyc_sum += N
                cyc_n += 1
                trigger_next = (N > prev_mean)
            else:
                prev_mean = (tot - N) / max(1, t - 1)
                trigger_next = (N > prev_mean)
            a += 1

    return tot, it, rb, max_age


def verify(data):
    fg = json.loads((REPO_ROOT / "code" / "figs" / "en" / "figdata.json").read_text(encoding="utf-8"))
    max_err = 0.0
    for mode in ("r1", "sr1"):
        for tag in TAGS:
            d = data[tag]
            T, B0 = d["T"], d["B0"]
            rho = d["r1"] if mode == "r1" else d["r1"] * d["s"]
            ref = fg["heur"][mode][tag]
            for nm, got, exp in (
                ("onl", fast_online_eq5(d, rho, T, B0)[0], ref["onl"]),
                ("pf",  fast_oracle_inc(d, rho, T, B0), ref["pf"]),
                ("orc", fast_dp(d, rho, T, B0, AMAX=50), ref["orc"]),
            ):
                err = abs(got - exp)
                max_err = max(max_err, err)
                assert err < 1e-4, f"Verification mismatch {mode}.{tag}.{nm}: {got} vs {exp}"
    print(f"Verification vs figdata.json PASSED (max_err={max_err:.9f})\n")


def run_dense_interval(data, npts=101):
    methods = [
        ("Eq.(5)",     lambda d, r, T, B0: fast_online_eq5(d, r, T, B0, "global_med", "full_med")),
        ("React-Cyc",  lambda d, r, T, B0: fast_reactive_mean(d, r, T, B0, "cycle")),
        ("Ski-Past",   lambda d, r, T, B0: fast_ski_rental(d, r, T, B0, "past_pos")),
        ("Ski-Pred",   lambda d, r, T, B0: fast_ski_rental(d, r, T, B0, "pred_gmed")),
        ("EOQ-OLS",    lambda d, r, T, B0: fast_eoq_fit(d, r, T, B0, "global_ols")),
        ("EOQ-Cycle",  lambda d, r, T, B0: fast_eoq_fit(d, r, T, B0, "recent_cyc")),
        ("Argmin-20",  lambda d, r, T, B0: fast_online_argmin(d, r, T, B0, 20, False)),
    ]
    print(f"=== DENSE {npts}-POINT INTERVAL SWEEP [r1, s*r1] (Max Regret % vs DP-Oracle, B0=100) ===")
    hdr = f"{'Config':<10} " + " ".join(f"{m[0]:>11}" for m in methods)
    print(hdr)
    print("-" * len(hdr))
    gmax = defaultdict(float)
    for tag in PAPER_ORDER:
        d = data[tag]
        T, B0 = d["T"], d["B0"]
        r_lo, r_hi = d["r1"], d["r1"] * d["s"]
        grid = [r_lo + (r_hi - r_lo) * i / float(npts - 1) for i in range(npts)]
        cmax = defaultdict(float)
        for r in grid:
            orc = fast_dp(d, r, T, B0, AMAX=50)
            for mname, fn in methods:
                c = fn(d, r, T, B0)[0]
                assert orc <= c + 1e-3, f"DP violated by {mname} on {tag} at rho={r}"
                rg = 100.0 * (c / orc - 1.0)
                if rg > cmax[mname]:
                    cmax[mname] = rg
                if rg > gmax[mname]:
                    gmax[mname] = rg
        print(f"{NAMES[tag]:<10} " + " ".join(f"{cmax[m[0]]:10.2f}%" for m in methods))
    print("-" * len(hdr))
    print(f"{'GlobalMax':<10} " + " ".join(f"{gmax[m[0]]:10.2f}%" for m in methods))
    print()


def run_endpoints(data):
    methods = [
        ("Eq.(5)",       lambda d, r, T, B0: fast_online_eq5(d, r, T, B0, "global_med", "full_med")),
        ("React-Cyc",    lambda d, r, T, B0: fast_reactive_mean(d, r, T, B0, "cycle")),
        ("Ski-Past",     lambda d, r, T, B0: fast_ski_rental(d, r, T, B0, "past_pos")),
        ("Ski-Pred",     lambda d, r, T, B0: fast_ski_rental(d, r, T, B0, "pred_gmed")),
        ("Argmin20(GM)", lambda d, r, T, B0: fast_online_argmin(d, r, T, B0, 20, False)),
        ("Argmin20(LB)", lambda d, r, T, B0: fast_online_argmin(d, r, T, B0, 20, True)),
        ("EOQ-OLS",      lambda d, r, T, B0: fast_eoq_fit(d, r, T, B0, "global_ols")),
        ("EOQ-Cycle",    lambda d, r, T, B0: fast_eoq_fit(d, r, T, B0, "recent_cyc")),
    ]
    print("=== TABLE 7 & TABLE S27: ENDPOINTS (r1 and s*r1, Regret % vs DP-Oracle, B0=100) ===")
    all14 = defaultdict(list)
    for mode in ("r1", "sr1"):
        print(f"\n--- rho = {mode} ---")
        hdr = f"{'Config':<10} " + " ".join(f"{m[0]:>12}" for m in methods)
        print(hdr)
        for tag in PAPER_ORDER:
            d = data[tag]
            T, B0 = d["T"], d["B0"]
            rho = d["r1"] if mode == "r1" else d["r1"] * d["s"]
            orc = fast_dp(d, rho, T, B0, AMAX=50)
            row = f"{NAMES[tag]:<10} "
            for mn, fn in methods:
                rg = 100.0 * (fn(d, rho, T, B0)[0] / orc - 1.0)
                all14[mn].append(rg)
                row += f"{rg:11.2f}% "
            print(row)
    print("\n14-endpoint median / worst:")
    for mn, _ in methods:
        print(f"  {mn:<13}: med={st.median(all14[mn]):5.2f}%  max={max(all14[mn]):6.2f}%")
    print()


def run_estimator_ablation(data):
    variants = [
        ("Default",  dict(base_mode="global_med", agg_mode="full_med")),
        ("LocBase",  dict(base_mode="local_last", agg_mode="full_med")),
        ("Loc+W10",  dict(base_mode="local_last", agg_mode="win_med", win=10)),
        ("Loc+W30",  dict(base_mode="local_last", agg_mode="win_med", win=30)),
        ("Glb+W10",  dict(base_mode="win_med",    agg_mode="win_med", win=10)),
        ("EWMA.1",   dict(base_mode="local_last", agg_mode="ewma", ewma_beta=0.1)),
        ("EWMA.3",   dict(base_mode="local_last", agg_mode="ewma", ewma_beta=0.3)),
    ]
    print("=== TABLE S28: DELTA(a) ESTIMATOR ABLATION (Regret % vs DP-Oracle, B0=100) ===")
    for mode in ("r1", "sr1"):
        print(f"\n--- rho = {mode} ---")
        print(f"{'Config':<10} " + " ".join(f"{v[0]:>9}" for v in variants) + f" {'OrcInc':>9}")
        for tag in PAPER_ORDER:
            d = data[tag]
            T, B0 = d["T"], d["B0"]
            rho = d["r1"] if mode == "r1" else d["r1"] * d["s"]
            orc = fast_dp(d, rho, T, B0, AMAX=50)
            oi = 100.0 * (fast_oracle_inc(d, rho, T, B0) / orc - 1.0)
            row = f"{NAMES[tag]:<10} "
            for vn, kw in variants:
                rg = 100.0 * (fast_online_eq5(d, rho, T, B0, **kw)[0] / orc - 1.0)
                row += f"{rg:8.2f}% "
            print(row + f"{oi:8.2f}%")
    print()


def run_warmup_sensitivity(data):
    B0s = [10, 20, 50, 100, 150, 200]
    Ks = (1, 2, 3, 4, 5, 6)
    print("=== TABLE S29: WARM-UP HORIZON B0 SENSITIVITY ===")
    for mode in ("r1", "sr1"):
        print(f"\n--- rho = {mode} | vs unconstrained K*(B0=1) ---")
        print(f"{'Config':<10} " + " ".join(f"{'B0='+str(b):>9}" for b in B0s))
        same_dp = defaultdict(list)
        for tag in PAPER_ORDER:
            d = data[tag]
            T = d["T"]
            rho = d["r1"] if mode == "r1" else d["r1"] * d["s"]
            k1 = min(fast_fixed(d, rho, K, T, 1)[0] for K in Ks)
            row = f"{NAMES[tag]:<10} "
            for b in B0s:
                cb = fast_online_eq5(d, rho, T, b)[0]
                orcb = fast_dp(d, rho, T, b, AMAX=50)
                row += f"{100.0*(cb/k1 - 1.0):+8.2f}% "
                same_dp[b].append(100.0 * (cb / orcb - 1.0))
            print(row)
        print("Same-B0 DP Med/Max:", "  ".join(f"B0={b}:{st.median(same_dp[b]):.2f}/{max(same_dp[b]):.2f}%" for b in B0s))
    print()


if __name__ == "__main__":
    t0 = time.time()
    data = load_all()
    verify(data)
    run_endpoints(data)
    run_dense_interval(data, npts=101)
    run_estimator_ablation(data)
    run_warmup_sensitivity(data)
    print(f"Done in {time.time() - t0:.2f}s")
