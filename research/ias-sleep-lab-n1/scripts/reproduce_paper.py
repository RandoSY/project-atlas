"""Deterministic reproducibility capsule for IAS Sleep Lab 366-day N-of-1 study.

Reads ONLY the de-identified public CSV files in ../data/ and reproduces:
  - outputs/reproduced_tables.json
  - outputs/reproduced_tables.md
  - outputs/fig1_longitudinal_changepoint.png (300 DPI)
  - outputs/fig2_regime_distributions.png (300 DPI)
  - outputs/fig3_bootstrap_forest_autopsy.png (300 DPI)

Zero external statistical libraries required beyond NumPy, Pandas, and Matplotlib.
Fixed seed: 2026.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

SEED = 2026
BLOCK_LEN = 7
N_BOOT = 5000

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Pure-Python / NumPy exact statistical helpers (zero scipy dependency)
# ---------------------------------------------------------------------------

def _betacf(a: float, b: float, x: float) -> float:
    """Continued fraction for regularized incomplete beta I_x(a, b) (Lentz)."""
    max_iter = 300
    eps = 3.0e-12
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbeta = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
    front = math.exp(a * math.log(x) + b * math.log(1.0 - x) - lbeta)
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def student_t_two_tailed_p(t_stat: float, df: float) -> float:
    if not np.isfinite(t_stat) or df <= 0:
        return float("nan")
    x = df / (df + t_stat * t_stat)
    return float(min(1.0, max(0.0, betainc(0.5 * df, 0.5, x))))


def rankdata_avg(arr: np.ndarray) -> np.ndarray:
    """Exact average-tie ranks via C-speed NumPy binary search."""
    s = np.sort(arr)
    lo = np.searchsorted(s, arr, side="left")
    hi = np.searchsorted(s, arr, side="right")
    return 0.5 * (lo + hi + 1.0)


def spearman_rho(x: np.ndarray, y: np.ndarray) -> float:
    rx = rankdata_avg(x)
    ry = rankdata_avg(y)
    rx = rx - rx.mean()
    ry = ry - ry.mean()
    denom = math.sqrt(float(np.dot(rx, rx) * np.dot(ry, ry)))
    if denom == 0.0:
        return float("nan")
    return float(np.dot(rx, ry) / denom)


def spearman_naive_p(rho: float, n: int) -> float:
    if not np.isfinite(rho) or n < 3:
        return float("nan")
    if abs(rho) >= 1.0:
        return 0.0
    t_stat = rho * math.sqrt((n - 2.0) / (1.0 - rho * rho))
    return student_t_two_tailed_p(t_stat, n - 2.0)


def mann_whitney_u(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    """Two-sided Mann-Whitney U with tie-corrected normal approximation."""
    n1, n2 = len(a), len(b)
    combined = np.concatenate([a, b])
    ranks = rankdata_avg(combined)
    r1 = float(ranks[:n1].sum())
    u1 = r1 - n1 * (n1 + 1) / 2.0
    mu = n1 * n2 / 2.0
    # Tie correction
    _, counts = np.unique(combined, return_counts=True)
    n_tot = n1 + n2
    tie_term = float(np.sum(counts**3 - counts)) / (n_tot * (n_tot - 1))
    sigma = math.sqrt(max(1e-12, (n1 * n2 / 12.0) * (n_tot + 1.0 - tie_term)))
    z = (abs(u1 - mu) - 0.5) / sigma
    p = math.erfc(max(0.0, z) / math.sqrt(2.0))
    return float(u1), float(p)


def benjamini_hochberg(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    q = [1.0] * m
    prev = 1.0
    for rank_rev, idx in enumerate(reversed(order)):
        rank = m - rank_rev
        val = min(prev, pvals[idx] * m / rank)
        q[idx] = val
        prev = val
    return q


def block_indices_bootstrap(n: int, block_len: int, rng: np.random.Generator) -> np.ndarray:
    """Circular moving-block bootstrap index draw of length n."""
    n_blocks = math.ceil(n / block_len)
    starts = rng.integers(0, n, size=n_blocks)
    idx = ((starts[:, None] + np.arange(block_len)[None, :]) % n).ravel()
    return idx[:n]


def block_permute(arr: np.ndarray, block_len: int, rng: np.random.Generator) -> np.ndarray:
    """Randomly permute contiguous blocks of length block_len (preserving within-block ACF)."""
    n = len(arr)
    blocks = [arr[i : i + block_len] for i in range(0, n, block_len)]
    order = rng.permutation(len(blocks))
    return np.concatenate([blocks[k] for k in order])


def spearman_block_inference(
    x: np.ndarray,
    y: np.ndarray,
    rng: np.random.Generator,
    block_len: int = BLOCK_LEN,
    n_boot: int = N_BOOT,
) -> dict:
    n = len(x)
    rho = spearman_rho(x, y)
    p_naive = spearman_naive_p(rho, n)

    # Precompute ranks once for permutation test; re-rank inside bootstrap because ties vary
    boot_rhos = np.empty(n_boot, dtype=float)
    perm_rhos = np.empty(n_boot, dtype=float)
    rx = rankdata_avg(x)
    ry = rankdata_avg(y)
    rx_c = rx - rx.mean()
    ry_c = ry - ry.mean()
    denom_xy = math.sqrt(float(np.dot(rx_c, rx_c) * np.dot(ry_c, ry_c)))

    for b in range(n_boot):
        idx = block_indices_bootstrap(n, block_len, rng)
        boot_rhos[b] = spearman_rho(x[idx], y[idx])
        ry_p = block_permute(ry_c, block_len, rng)
        ry_p = ry_p - ry_p.mean()
        d = math.sqrt(float(np.dot(rx_c, rx_c) * np.dot(ry_p, ry_p)))
        perm_rhos[b] = float(np.dot(rx_c, ry_p) / d) if d > 0 else 0.0

    valid_boot = boot_rhos[np.isfinite(boot_rhos)]
    ci_lo, ci_hi = np.quantile(valid_boot, [0.025, 0.975])
    # Plus-one Monte Carlo p-value
    p_block = float((np.sum(np.abs(perm_rhos) >= abs(rho) - 1e-12) + 1) / (n_boot + 1))

    return {
        "n": int(n),
        "rho": round(rho, 3),
        "p_naive": p_naive,
        "boot_ci_lo": round(float(ci_lo), 3),
        "boot_ci_hi": round(float(ci_hi), 3),
        "p_block_perm": p_block,
        "denom_check": round(denom_xy, 1),
    }


def pettitt_test(values: np.ndarray, day_indices: np.ndarray) -> dict:
    """Exact Pettitt (1979) non-parametric single change-point test."""
    n = len(values)
    # Vectorized sign matrix: S[i, j] = sgn(x[i] - x[j])
    diff = values[:, None] - values[None, :]
    sgn = np.sign(diff)
    # U_t = sum_{i<=t} sum_{j>t} sgn(x_i - x_j)
    row_sums = sgn.sum(axis=1)
    # Note: for i<=t, sum_{j<=t} sgn(x_i - x_j) = 0 by skew-symmetry!
    u = np.cumsum(row_sums)[:-1]
    idx_star = int(np.argmax(np.abs(u)))
    kt = float(abs(u[idx_star]))
    p_approx = float(min(1.0, 2.0 * math.exp(-6.0 * (kt**2) / (n**3 + n**2))))
    return {
        "n": int(n),
        "split_pos": idx_star + 1,  # number of observations in Regime 1 (indices 0..idx_star)
        "cp_day_index": int(day_indices[idx_star + 1]),  # first day of Regime 2
        "K_T": round(kt, 1),
        "p_pettitt": p_approx,
        "direction": "increase" if u[idx_star] < 0 else "decrease",
        "u_series": [round(float(v), 1) for v in u],
    }


def cusum_block_perm_test(
    values: np.ndarray,
    rng: np.random.Generator,
    block_len: int = BLOCK_LEN,
    n_perm: int = N_BOOT,
) -> dict:
    """Standardized CUSUM max-abs statistic with circular block permutation."""
    z = (values - values.mean()) / (values.std(ddof=1) + 1e-12)
    n = len(z)
    cs = np.cumsum(z) / math.sqrt(n)
    m_obs = float(np.max(np.abs(cs)))
    exceed = 0
    for _ in range(n_perm):
        zp = block_permute(z, block_len, rng)
        csp = np.cumsum(zp) / math.sqrt(n)
        if float(np.max(np.abs(csp))) >= m_obs - 1e-12:
            exceed += 1
    p_val = float((exceed + 1) / (n_perm + 1))
    return {
        "cusum_max": round(m_obs, 3),
        "p_cusum_block": p_val,
        "cusum_series": [round(float(v), 3) for v in cs],
    }


def calendar_acf(df_full: pd.DataFrame, col: str, max_lag: int = 7) -> list[dict]:
    """Lag-k autocorrelation computed ONLY over true calendar day_index gaps of k."""
    s = df_full.set_index("day_index")[col]
    out = []
    for lag in range(1, max_lag + 1):
        paired = pd.DataFrame({"x": s, "y": s.shift(lag)}).dropna()
        r = float(np.corrcoef(paired["x"], paired["y"])[0, 1]) if len(paired) >= 14 else float("nan")
        se = 1.0 / math.sqrt(len(paired)) if len(paired) > 0 else float("nan")
        out.append({"lag": lag, "n_pairs": int(len(paired)), "r": round(r, 3), "approx_2se": round(2.0 * se, 3)})
    return out


def summarize_regime(sub: pd.DataFrame) -> dict:
    eff = sub["efficiency_pct"].dropna()
    asleep = sub["asleep_min"].dropna()
    awake = sub["awake_min"].dropna()
    tib = sub["tib_min"].dropna()
    bed = sub["bed_hr_rel"].dropna()
    wake = sub["wake_hr_rel"].dropna()
    bshift = sub["bedtime_shift_hr"].dropna()
    bouts = sub["bouts"].dropna()
    return {
        "n": int(len(sub)),
        "asleep_med": round(float(asleep.median()), 1),
        "asleep_iqr": [round(float(asleep.quantile(0.25)), 1), round(float(asleep.quantile(0.75)), 1)],
        "asleep_mean": round(float(asleep.mean()), 1),
        "awake_med": round(float(awake.median()), 1),
        "awake_iqr": [round(float(awake.quantile(0.25)), 1), round(float(awake.quantile(0.75)), 1)],
        "awake_mean": round(float(awake.mean()), 1),
        "tib_med": round(float(tib.median()), 1),
        "eff_med": round(float(eff.median()), 1),
        "eff_iqr": [round(float(eff.quantile(0.25)), 1), round(float(eff.quantile(0.75)), 1)],
        "eff_mean": round(float(eff.mean()), 1),
        "bouts_med": round(float(bouts.median()), 1),
        "bed_hr_med": round(float(bed.median()), 2),
        "wake_hr_med": round(float(wake.median()), 2),
        "bed_shift_med": round(float(bshift.median()), 2) if len(bshift) else None,
        "pct_asleep_lt_6h": round(100.0 * float((asleep < 360).mean()), 1),
        "pct_asleep_ge_7h": round(100.0 * float((asleep >= 420).mean()), 1),
        "pct_awake_ge_120": round(100.0 * float((awake >= 120).mean()), 1),
        "pct_awake_ge_180": round(100.0 * float((awake >= 180).mean()), 1),
        "pct_eff_lt_75": round(100.0 * float((eff < 75).mean()), 1),
        "pct_eff_ge_85": round(100.0 * float((eff >= 85).mean()), 1),
        "pct_tib_ge_9h": round(100.0 * float((tib >= 540).mean()), 1),
    }


def fmt_hr(hr: float) -> str:
    """Format relative decimal hour around midnight as HH:MM (24h)."""
    total_min = int(round((hr % 24.0) * 60.0)) % 1440
    return f"{total_min // 60:02d}:{total_min % 60:02d}"


def fmt_p(p: float) -> str:
    if p < 1e-4:
        return f"{p:.1e}"
    return f"{p:.4f}"


# ---------------------------------------------------------------------------
# Publication Figures (300 DPI, clean academic styling)
# ---------------------------------------------------------------------------

def plot_fig1(ok: pd.DataFrame, cp_awake: dict, cusum_awake: dict):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5})
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(10.2, 6.2), sharex=True,
        gridspec_kw={"height_ratios": [2.2, 1.0], "hspace": 0.14},
    )

    days = ok["day_index"].to_numpy()
    awake = ok["awake_min"].to_numpy()
    roll_med = pd.Series(awake).rolling(14, center=True, min_periods=7).median().to_numpy()
    cp_day = cp_awake["cp_day_index"]

    r1 = ok[ok["day_index"] < cp_day]["awake_min"]
    r2 = ok[ok["day_index"] >= cp_day]["awake_min"]

    ax1.axvspan(days.min(), cp_day, color="#e8f3f1", alpha=0.55, zorder=0, label=f"Regime 1 (Days 1–{cp_day-1}, med {r1.median():.0f} m)")
    ax1.axvspan(cp_day, days.max(), color="#fbecec", alpha=0.55, zorder=0, label=f"Regime 2 (Days {cp_day}–366, med {r2.median():.0f} m)")
    ax1.scatter(days, awake, s=15, alpha=0.45, color="#335c67", edgecolors="none", label="Nightly reported awake (min)")
    ax1.plot(days, roll_med, color="#0d3345", lw=2.1, label="14-night rolling median")
    ax1.axhline(120, color="#c0392b", lw=1.0, ls=":", alpha=0.75, label="120-min threshold")
    ax1.axvline(cp_day, color="#b91c1c", lw=2.0, ls="--", label=f"Pettitt change-point (Day {cp_day}, p = {cp_awake['p_pettitt']:.1e})")

    ax1.set_ylabel("Reported Awake Duration (min)", fontweight="bold")
    ax1.set_title("A. Longitudinal Trajectory of Wearable Awake Duration & Data-Driven Regime Shift", loc="left", fontsize=11, fontweight="bold", color="#0d3345", pad=8)
    ax1.set_ylim(0, max(480, awake.max() + 25))
    ax1.grid(axis="y", color="#cfd8dc", lw=0.6, alpha=0.7)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.legend(loc="upper left", ncol=2, frameon=True, facecolor="white", edgecolor="#cfd8dc", fontsize=8.1)

    cs = np.array(cusum_awake["cusum_series"])
    ax2.fill_between(days, 0, cs, where=(cs >= 0), color="#c0392b", alpha=0.22)
    ax2.fill_between(days, 0, cs, where=(cs < 0), color="#14675e", alpha=0.22)
    ax2.plot(days, cs, color="#183a48", lw=1.8)
    ax2.axvline(cp_day, color="#b91c1c", lw=2.0, ls="--")
    ax2.axhline(0, color="#607d8b", lw=0.8)
    ax2.set_ylabel("Std. CUSUM", fontweight="bold")
    ax2.set_xlabel("De-Identified Activity Day Index (Day 1–366)", fontweight="bold")
    ax2.set_title(
        f"B. Standardized CUSUM Statistic (max |CUSUM| = {cusum_awake['cusum_max']:.2f}, 7-day block-permutation p = {cusum_awake['p_cusum_block']:.4f})",
        loc="left", fontsize=10, fontweight="bold", color="#0d3345", pad=6,
    )
    ax2.grid(axis="y", color="#cfd8dc", lw=0.6, alpha=0.7)
    ax2.spines[["top", "right"]].set_visible(False)

    fig.subplots_adjust(left=0.08, right=0.98, top=0.92, bottom=0.10)
    out = OUT_DIR / "fig1_longitudinal_changepoint.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)


def plot_fig2(r1: pd.DataFrame, r2: pd.DataFrame, cp_day: int, tests: dict):
    fig, axes = plt.subplots(1, 3, figsize=(10.8, 4.1))
    teal, red, ink = "#14675e", "#b91c1c", "#183a48"

    # Panel A: Awake distribution box + strip
    ax = axes[0]
    bp = ax.boxplot(
        [r1["awake_min"].dropna(), r2["awake_min"].dropna()],
        widths=0.52, patch_artist=True, showfliers=False,
        medianprops={"color": "white", "lw": 2.0},
    )
    bp["boxes"][0].set(facecolor=teal, alpha=0.82, edgecolor=ink)
    bp["boxes"][1].set(facecolor=red, alpha=0.82, edgecolor=ink)
    rng = np.random.default_rng(SEED)
    for pos, series, col in [(1, r1["awake_min"].dropna(), teal), (2, r2["awake_min"].dropna(), red)]:
        jit = rng.normal(0, 0.08, size=len(series))
        ax.scatter(pos + jit, series, s=9, alpha=0.28, color=col, edgecolors="none")
    ax.set_xticks([1, 2], [f"Regime 1\n(Days 1–{cp_day-1})", f"Regime 2\n(Days {cp_day}–366)"])
    ax.set_ylabel("Minutes")
    ax.set_title(f"A. Awake Duration\np = {tests['awake_min']['p_mw']:.1e}", fontweight="bold", color=ink, fontsize=10)
    ax.grid(axis="y", color="#cfd8dc", lw=0.6)
    ax.spines[["top", "right"]].set_visible(False)

    # Panel B: Efficiency bands stacked %
    ax = axes[1]
    def eff_bands(df):
        e = df["efficiency_pct"].dropna()
        return [100 * (e < 75).mean(), 100 * ((e >= 75) & (e < 85)).mean(), 100 * (e >= 85).mean()]
    b1, b2 = eff_bands(r1), eff_bands(r2)
    cats = ["<75%\n(Fragmented)", "75–84.9%", ">=85%\n(Consolidated)"]
    x = np.arange(3)
    w = 0.36
    bars1 = ax.bar(x - w / 2, b1, w, color=teal, alpha=0.88, label="Regime 1")
    bars2 = ax.bar(x + w / 2, b2, w, color=red, alpha=0.88, label="Regime 2")
    for bars in (bars1, bars2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 1.4, f"{h:.0f}%", ha="center", va="bottom", fontsize=7.8, color=ink)
    ax.set_xticks(x, cats, fontsize=8.3)
    ax.set_ylabel("Share of Nights (%)")
    ax.set_ylim(0, 72)
    ax.set_title(f"B. Sleep Efficiency Bands\np = {tests['efficiency_pct']['p_mw']:.1e}", fontweight="bold", color=ink, fontsize=10)
    ax.legend(frameon=False, fontsize=8.2)
    ax.grid(axis="y", color="#cfd8dc", lw=0.6)
    ax.spines[["top", "right"]].set_visible(False)

    # Panel C: Wake time shift
    ax = axes[2]
    bp2 = ax.boxplot(
        [r1["wake_hr_rel"].dropna(), r2["wake_hr_rel"].dropna()],
        widths=0.52, patch_artist=True, showfliers=False,
        medianprops={"color": "white", "lw": 2.0},
    )
    bp2["boxes"][0].set(facecolor=teal, alpha=0.82, edgecolor=ink)
    bp2["boxes"][1].set(facecolor=red, alpha=0.82, edgecolor=ink)
    for pos, series, col in [(1, r1["wake_hr_rel"].dropna(), teal), (2, r2["wake_hr_rel"].dropna(), red)]:
        jit = rng.normal(0, 0.08, size=len(series))
        ax.scatter(pos + jit, series, s=9, alpha=0.28, color=col, edgecolors="none")
    ax.set_xticks([1, 2], [f"Regime 1\n(med {fmt_hr(r1['wake_hr_rel'].median())})", f"Regime 2\n(med {fmt_hr(r2['wake_hr_rel'].median())})"])
    ax.set_ylabel("Wake Hour (local)")
    ax.set_yticks([4, 6, 8, 10, 12, 14], ["04:00", "06:00", "08:00", "10:00", "12:00", "14:00"])
    ax.set_title(f"C. Wake Clock Time\np = {tests['wake_hr_rel']['p_mw']:.1e}", fontweight="bold", color=ink, fontsize=10)
    ax.grid(axis="y", color="#cfd8dc", lw=0.6)
    ax.spines[["top", "right"]].set_visible(False)

    fig.suptitle(f"Pre- vs. Post-Change-Point Sleep Architecture (Pettitt Split at Day {cp_day})", fontsize=11.5, fontweight="bold", color=ink, y=0.98)
    fig.subplots_adjust(left=0.07, right=0.98, top=0.82, bottom=0.16, wspace=0.28)
    fig.savefig(OUT_DIR / "fig2_regime_distributions.png", dpi=300)
    plt.close(fig)


def plot_fig3(forest_rows: list[dict], hourly_df: pd.DataFrame):
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.2, 4.9),
        gridspec_kw={"width_ratios": [1.32, 1.0], "wspace": 0.27},
    )
    ink = "#183a48"

    # Left: Forest plot with 7-day circular block bootstrap 95% CIs
    rows = list(reversed(forest_rows))
    y_pos = np.arange(len(rows))
    colors = {
        "Timing / Persistence": "#14675e",
        "Activity (null)": "#546e7a",
        "Sparse mirage": "#d97706",
    }
    ax1.axvline(0, color="#263238", lw=1.0, ls="--", alpha=0.8)
    for i, r in enumerate(rows):
        c = colors[r["group"]]
        ax1.plot([r["boot_ci_lo"], r["boot_ci_hi"]], [i, i], color=c, lw=2.3)
        ax1.scatter([r["rho"]], [i], color=c, s=50, zorder=3, edgecolors="white", linewidths=0.7)
        tag = f"  ρ={r['rho']:+.2f}"
        if r["group"] == "Sparse mirage":
            tag += " (4/351 nz)"
        ax1.text(max(r["boot_ci_hi"], r["rho"]) + 0.025, i, tag, va="center", fontsize=7.5, color=ink)

    ax1.set_yticks(y_pos, [r["label"] for r in rows], fontsize=8.3)
    ax1.set_xlim(-0.55, 0.90)
    ax1.set_xlabel("Spearman ρ (7-day circular block bootstrap 95% CI)", fontweight="bold")
    ax1.set_title("A. Autocorrelation-Robust Effect Sizes", loc="left", fontweight="bold", color=ink, fontsize=10.5)
    ax1.grid(axis="x", color="#cfd8dc", lw=0.6)
    ax1.spines[["top", "right"]].set_visible(False)
    from matplotlib.lines import Line2D
    handles = [
        Line2D([0], [0], marker="o", color="#14675e", lw=2, markersize=6, label="Timing / persistence"),
        Line2D([0], [0], marker="o", color="#546e7a", lw=2, markersize=6, label="Daytime activity (null)"),
        Line2D([0], [0], marker="o", color="#d97706", lw=2, markersize=6, label="Sparse-data mirage"),
    ]
    ax1.legend(handles=handles, loc="lower right", frameon=True, facecolor="white", edgecolor="#cfd8dc", fontsize=7.6)

    # Right: Mode A (quiet wake) vs Mode B (late-evening arousal) hourly BPM
    mode_a = ["Case Night #1", "Case Night #5"]
    mode_b = ["Case Night #2", "Case Night #3", "Case Night #4"]
    sub_a = hourly_df[hourly_df["case_night"].isin(mode_a)]
    sub_b = hourly_df[hourly_df["case_night"].isin(mode_b)]

    for cn in mode_a:
        s = sub_a[sub_a["case_night"] == cn].sort_values("rel_hour")
        ax2.plot(s["rel_hour"], s["bpm"], color="#225c91", lw=1.2, alpha=0.45)
    for cn in mode_b:
        s = sub_b[sub_b["case_night"] == cn].sort_values("rel_hour")
        ax2.plot(s["rel_hour"], s["bpm"], color="#b91c1c", lw=1.2, alpha=0.45)

    mean_a = sub_a.groupby("rel_hour")["bpm"].mean()
    mean_b = sub_b.groupby("rel_hour")["bpm"].mean()
    ax2.plot(mean_a.index, mean_a.values, color="#225c91", lw=2.6, label="Mode A: Quiet wake (#1, #5)")
    ax2.plot(mean_b.index, mean_b.values, color="#b91c1c", lw=2.6, label="Mode B: Late arousal (#2–#4)")
    ax2.axvspan(-4, 0, color="#fff3cd", alpha=0.5, label="Pre-midnight window")
    ax2.set_xticks([-6, -3, 0, 3, 6, 9, 12], ["18:00", "21:00", "00:00", "03:00", "06:00", "09:00", "12:00"], fontsize=8.0)
    ax2.set_xlabel("Relative Local Hour Around Wake Midnight", fontweight="bold")
    ax2.set_ylabel("Hourly Mean Heart Rate (bpm)", fontweight="bold")
    ax2.set_title("B. Extreme WASO Autopsy (Top 5 Nights)", loc="left", fontweight="bold", color=ink, fontsize=10.5)
    ax2.set_ylim(50, 82)
    ax2.grid(axis="y", color="#cfd8dc", lw=0.6)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#cfd8dc", fontsize=7.5)

    fig.subplots_adjust(left=0.22, right=0.98, top=0.89, bottom=0.14)
    fig.savefig(OUT_DIR / "fig3_bootstrap_forest_autopsy.png", dpi=300)
    plt.close(fig)


def main():
    rng = np.random.default_rng(SEED)
    df = pd.read_csv(DATA_DIR / "n1_366day_deidentified.csv")
    hourly = pd.read_csv(DATA_DIR / "case_nights_hourly_deidentified.csv")

    ok = df[df["sleep_status"] == "ok"].copy().sort_values("day_index").reset_index(drop=True)
    # Build lag-1 consecutive-day awake column
    awake_map = ok.set_index("day_index")["awake_min"].to_dict()
    ok["prev_awake_min"] = ok["day_index"].map(lambda d: awake_map.get(d - 1, np.nan))

    # 1. Status counts & overall descriptives
    status_counts = {k: int(v) for k, v in df["sleep_status"].value_counts().items()}
    overall_stats = summarize_regime(ok)

    # 2. Formal Change-Point Analysis (Pettitt + CUSUM block permutation)
    cp_results = {}
    for col in ["awake_min", "efficiency_pct", "wake_hr_rel", "bed_hr_rel", "asleep_min"]:
        sub = ok[["day_index", col]].dropna()
        pt = pettitt_test(sub[col].to_numpy(dtype=float), sub["day_index"].to_numpy(dtype=int))
        cs = cusum_block_perm_test(sub[col].to_numpy(dtype=float), rng)
        cp_results[col] = {
            "n": pt["n"],
            "cp_day_index": pt["cp_day_index"],
            "K_T": pt["K_T"],
            "p_pettitt": pt["p_pettitt"],
            "direction": pt["direction"],
            "cusum_max": cs["cusum_max"],
            "p_cusum_block": cs["p_cusum_block"],
        }
        if col == "awake_min":
            cp_awake_full = pt
            cusum_awake_full = cs

    primary_cp = cp_results["awake_min"]["cp_day_index"]
    reg1 = ok[ok["day_index"] < primary_cp].copy()
    reg2 = ok[ok["day_index"] >= primary_cp].copy()
    reg1_stats = summarize_regime(reg1)
    reg2_stats = summarize_regime(reg2)

    regime_tests = {}
    for col in ["asleep_min", "awake_min", "efficiency_pct", "tib_min", "bed_hr_rel", "wake_hr_rel", "bedtime_shift_hr"]:
        a = reg1[col].dropna().to_numpy(dtype=float)
        b = reg2[col].dropna().to_numpy(dtype=float)
        u, p = mann_whitney_u(a, b)
        regime_tests[col] = {
            "n1": len(a), "n2": len(b),
            "med1": round(float(np.median(a)), 2),
            "med2": round(float(np.median(b)), 2),
            "U": round(u, 1),
            "p_mw": p,
        }

    # 3. Calendar-aligned Lag 1..7 ACF
    acf_results = {col: calendar_acf(ok, col, max_lag=7) for col in ["awake_min", "asleep_min", "efficiency_pct"]}

    # 4. Table 2: All 15 daytime activity x sleep outcome pairs
    x_cols = ["steps_day", "steps_evening", "exercise_min", "late_exercise_min", "day_bpm"]
    y_cols = ["awake_min", "bouts", "asleep_min"]
    bonf_alpha = 0.05 / (len(x_cols) * len(y_cols))

    activity_rows = []
    for xc in x_cols:
        for yc in y_cols:
            sub = ok.copy()
            if xc == "steps_day":
                sub = sub[sub["step_hours"] >= 14]
            elif xc == "day_bpm":
                sub = sub[sub["hr_hours"] >= 14]
            sub = sub[[xc, yc]].dropna()
            x_arr = sub[xc].to_numpy(dtype=float)
            y_arr = sub[yc].to_numpy(dtype=float)
            res = spearman_block_inference(x_arr, y_arr, rng)
            n_nz = int(np.sum(x_arr != 0))
            activity_rows.append({
                "x": xc,
                "y": yc,
                "n": res["n"],
                "n_nonzero": n_nz,
                "rho": res["rho"],
                "p_naive": res["p_naive"],
                "boot_ci_lo": res["boot_ci_lo"],
                "boot_ci_hi": res["boot_ci_hi"],
                "p_block_perm": res["p_block_perm"],
                "bonf_naive": bool(res["p_naive"] < bonf_alpha),
                "bonf_block": bool(res["p_block_perm"] < bonf_alpha),
            })

    fdr_naive = benjamini_hochberg([r["p_naive"] for r in activity_rows])
    fdr_block = benjamini_hochberg([r["p_block_perm"] for r in activity_rows])
    for r, qn, qb in zip(activity_rows, fdr_naive, fdr_block):
        r["fdr_q_naive"] = round(qn, 4)
        r["fdr_q_block"] = round(qb, 4)
    activity_rows.sort(key=lambda r: abs(r["rho"]), reverse=True)

    # 5. Table 3: Timing, TIB & Persistence predictors
    timing_specs = [
        ("tib_min", "awake_min", "Time in bed -> Awake"),
        ("wake_hr_rel", "awake_min", "Wake time -> Awake"),
        ("bed_hr_rel", "asleep_min", "Bedtime -> Asleep"),
        ("prev_awake_min", "awake_min", "Prior-night awake -> Awake"),
        ("bedtime_shift_hr", "awake_min", "Bedtime shift -> Awake"),
        ("bed_hr_rel", "awake_min", "Bedtime -> Awake"),
        ("wake_hr_rel", "asleep_min", "Wake time -> Asleep"),
        ("tib_min", "efficiency_pct", "Time in bed -> Efficiency"),
    ]
    timing_rows = []
    for xc, yc, label in timing_specs:
        sub = ok[[xc, yc]].dropna()
        res = spearman_block_inference(sub[xc].to_numpy(dtype=float), sub[yc].to_numpy(dtype=float), rng)
        timing_rows.append({
            "label": label,
            "x": xc,
            "y": yc,
            "n": res["n"],
            "rho": res["rho"],
            "p_naive": res["p_naive"],
            "boot_ci_lo": res["boot_ci_lo"],
            "boot_ci_hi": res["boot_ci_hi"],
            "p_block_perm": res["p_block_perm"],
            "bonf_block": bool(res["p_block_perm"] < 0.05 / len(timing_specs)),
        })

    # 6. Table 4: Case-night Mode A vs Mode B summary from public hourly CSV
    worst5 = ok.sort_values("awake_min", ascending=False).head(5).reset_index(drop=True)
    autopsy_rows = []
    for i, wrow in worst5.iterrows():
        cn = f"Case Night #{i+1}"
        hsub = hourly[hourly["case_night"] == cn]
        eve = hsub[(hsub["rel_hour"] >= -5) & (hsub["rel_hour"] <= -1)]
        ovn = hsub[(hsub["rel_hour"] >= 1) & (hsub["rel_hour"] <= 7)]
        mode = "Mode A (quiet wake / possible stitching)" if cn in ("Case Night #1", "Case Night #5") else "Mode B (late-evening arousal)"
        autopsy_rows.append({
            "case_night": cn,
            "day_index": int(wrow["day_index"]),
            "awake_min": int(wrow["awake_min"]),
            "asleep_min": int(wrow["asleep_min"]),
            "tib_min": int(wrow["tib_min"]),
            "eff_pct": round(float(wrow["efficiency_pct"]), 1),
            "bouts": int(wrow["bouts"]) if pd.notna(wrow["bouts"]) else None,
            "bed_rel": fmt_hr(float(wrow["bed_hr_rel"])),
            "wake_rel": fmt_hr(float(wrow["wake_hr_rel"])),
            "eve_steps_sum": int(eve["steps"].dropna().sum()) if eve["steps"].notna().any() else None,
            "eve_bpm_max": round(float(eve["bpm"].dropna().max()), 1) if eve["bpm"].notna().any() else None,
            "ovn_bpm_min": round(float(ovn["bpm"].dropna().min()), 1) if ovn["bpm"].notna().any() else None,
            "ovn_steps_sum": int(ovn["steps"].dropna().sum()) if ovn["steps"].notna().any() else None,
            "mode": mode,
        })

    # 7. Assemble forest plot rows
    forest_rows = [
        {"label": "Time in bed → Awake", "rho": timing_rows[0]["rho"], "boot_ci_lo": timing_rows[0]["boot_ci_lo"], "boot_ci_hi": timing_rows[0]["boot_ci_hi"], "group": "Timing / Persistence"},
        {"label": "Wake time → Awake", "rho": timing_rows[1]["rho"], "boot_ci_lo": timing_rows[1]["boot_ci_lo"], "boot_ci_hi": timing_rows[1]["boot_ci_hi"], "group": "Timing / Persistence"},
        {"label": "Bedtime → Asleep", "rho": timing_rows[2]["rho"], "boot_ci_lo": timing_rows[2]["boot_ci_lo"], "boot_ci_hi": timing_rows[2]["boot_ci_hi"], "group": "Timing / Persistence"},
        {"label": "Prior-night awake → Awake", "rho": timing_rows[3]["rho"], "boot_ci_lo": timing_rows[3]["boot_ci_lo"], "boot_ci_hi": timing_rows[3]["boot_ci_hi"], "group": "Timing / Persistence"},
        {"label": "Bedtime shift → Awake", "rho": timing_rows[4]["rho"], "boot_ci_lo": timing_rows[4]["boot_ci_lo"], "boot_ci_hi": timing_rows[4]["boot_ci_hi"], "group": "Timing / Persistence"},
    ]
    lookup_act = {(r["x"], r["y"]): r for r in activity_rows}
    for (xc, yc), lbl, grp in [
        (("late_exercise_min", "awake_min"), "Late exercise → Awake*", "Sparse mirage"),
        (("steps_evening", "awake_min"), "Evening steps → Awake", "Activity (null)"),
        (("exercise_min", "awake_min"), "Total exercise → Awake", "Activity (null)"),
        (("day_bpm", "awake_min"), "Daytime HR (bpm) → Awake", "Activity (null)"),
        (("steps_day", "awake_min"), "Daytime steps → Awake", "Activity (null)"),
    ]:
        ar = lookup_act[(xc, yc)]
        forest_rows.append({"label": lbl, "rho": ar["rho"], "boot_ci_lo": ar["boot_ci_lo"], "boot_ci_hi": ar["boot_ci_hi"], "group": grp})

    # Render figures
    plot_fig1(ok, cp_awake_full, cusum_awake_full)
    plot_fig2(reg1, reg2, primary_cp, regime_tests)
    plot_fig3(forest_rows, hourly)

    payload = {
        "meta": {
            "seed": SEED,
            "block_len_days": BLOCK_LEN,
            "n_bootstrap_perm": N_BOOT,
            "total_days": int(len(df)),
            "eligible_nights": int(len(ok)),
            "complete_step_days": int((df["step_hours"] >= 14).sum()),
            "complete_hr_days": int((df["hr_hours"] >= 14).sum()),
            "status_counts": status_counts,
            "bonferroni_alpha_activity": round(bonf_alpha, 5),
            "primary_cp_day_index": primary_cp,
        },
        "overall": overall_stats,
        "change_points": cp_results,
        "regime_1": reg1_stats,
        "regime_2": reg2_stats,
        "regime_tests": regime_tests,
        "acf": acf_results,
        "table2_activity_15": activity_rows,
        "table3_timing_persistence": timing_rows,
        "table4_autopsy_top5": autopsy_rows,
    }

    (OUT_DIR / "reproduced_tables.json").write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")

    # Emit human-readable Markdown summary
    md = [
        "# Reproduced Statistical Tables (Seed = 2026, Block Length = 7 d, B = 5,000)",
        "",
        f"- **Cohort:** {len(df)} days total, **{len(ok)} eligible `ok` nights** ({status_counts}).",
        f"- **Complete wear days:** {(df['step_hours']>=14).sum()} step days (≥14 h), {(df['hr_hours']>=14).sum()} HR days (≥14 h).",
        f"- **Primary Pettitt change-point (`awake_min`):** **Day {primary_cp}** ($K_T = {cp_results['awake_min']['K_T']}$, $p = {fmt_p(cp_results['awake_min']['p_pettitt'])}$, CUSUM max = {cp_results['awake_min']['cusum_max']}, 7-day block-perm $p = {fmt_p(cp_results['awake_min']['p_cusum_block'])}$).",
        "",
        "## Pettitt & CUSUM Change-Point Tests",
        "",
        "| Metric | n | Change-Point Day | Direction | K_T | Pettitt p | max |CUSUM| | Block-Perm p |",
        "| :--- | ---: | ---: | :--- | ---: | ---: | ---: | ---: |",
    ]
    for col, c in cp_results.items():
        md.append(f"| `{col}` | {c['n']} | Day {c['cp_day_index']} | {c['direction']} | {c['K_T']} | {fmt_p(c['p_pettitt'])} | {c['cusum_max']} | {fmt_p(c['p_cusum_block'])} |")

    md += [
        "",
        f"## Table 1: Overall & Regime Comparison (Split at Day {primary_cp})",
        "",
        "| Metric | Overall (n=351) | Regime 1 | Regime 2 | MW-U p |",
        "| :--- | ---: | ---: | ---: | ---: |",
        f"| Asleep median (min) | {overall_stats['asleep_med']} | {reg1_stats['asleep_med']} | {reg2_stats['asleep_med']} | {fmt_p(regime_tests['asleep_min']['p_mw'])} |",
        f"| Awake median (min) | {overall_stats['awake_med']} | {reg1_stats['awake_med']} | {reg2_stats['awake_med']} | {fmt_p(regime_tests['awake_min']['p_mw'])} |",
        f"| Efficiency median (%) | {overall_stats['eff_med']} | {reg1_stats['eff_med']} | {reg2_stats['eff_med']} | {fmt_p(regime_tests['efficiency_pct']['p_mw'])} |",
        f"| TIB median (min) | {overall_stats['tib_med']} | {reg1_stats['tib_med']} | {reg2_stats['tib_med']} | {fmt_p(regime_tests['tib_min']['p_mw'])} |",
        f"| Bedtime median (local) | {fmt_hr(overall_stats['bed_hr_med'])} | {fmt_hr(reg1_stats['bed_hr_med'])} | {fmt_hr(reg2_stats['bed_hr_med'])} | {fmt_p(regime_tests['bed_hr_rel']['p_mw'])} |",
        f"| Wake time median (local) | {fmt_hr(overall_stats['wake_hr_med'])} | {fmt_hr(reg1_stats['wake_hr_med'])} | {fmt_hr(reg2_stats['wake_hr_med'])} | {fmt_p(regime_tests['wake_hr_rel']['p_mw'])} |",
        f"| Nights <75% eff (%) | {overall_stats['pct_eff_lt_75']} | {reg1_stats['pct_eff_lt_75']} | {reg2_stats['pct_eff_lt_75']} | — |",
        f"| Nights ≥120 m awake (%) | {overall_stats['pct_awake_ge_120']} | {reg1_stats['pct_awake_ge_120']} | {reg2_stats['pct_awake_ge_120']} | — |",
        "",
        "## Table 2: Daytime Activity Predictors (15 Pairs, Bonferroni α = 0.0033)",
        "",
        "| X | Y | n | n_nonzero | ρ | 95% Block CI | Naive p | Block-Perm p | FDR q (block) | Bonf? |",
        "| :--- | :--- | ---: | ---: | ---: | :---: | ---: | ---: | ---: | :---: |",
    ]
    for r in activity_rows:
        md.append(
            f"| `{r['x']}` | `{r['y']}` | {r['n']} | {r['n_nonzero']} | {r['rho']:+.3f} | "
            f"[{r['boot_ci_lo']:+.3f}, {r['boot_ci_hi']:+.3f}] | {fmt_p(r['p_naive'])} | "
            f"{fmt_p(r['p_block_perm'])} | {r['fdr_q_block']:.4f} | {'YES' if r['bonf_block'] else 'no'} |"
        )

    md += [
        "",
        "## Table 3: Timing, Time-in-Bed & Persistence Predictors",
        "",
        "| Pair | n | ρ | 95% Block CI | Naive p | Block-Perm p | Bonf? |",
        "| :--- | ---: | ---: | :---: | ---: | ---: | :---: |",
    ]
    for r in timing_rows:
        md.append(
            f"| {r['label']} | {r['n']} | {r['rho']:+.3f} | [{r['boot_ci_lo']:+.3f}, {r['boot_ci_hi']:+.3f}] | "
            f"{fmt_p(r['p_naive'])} | {fmt_p(r['p_block_perm'])} | {'YES' if r['bonf_block'] else 'no'} |"
        )

    md += [
        "",
        "## Table 4: Extreme WASO Autopsy (Top 5 Nights)",
        "",
        "| Case Night | Awake | Asleep | Eff % | Bed–Wake | Eve Steps | Eve Peak HR | Ovn Min HR | Mode |",
        "| :--- | ---: | ---: | ---: | :---: | ---: | ---: | ---: | :--- |",
    ]
    for r in autopsy_rows:
        md.append(
            f"| {r['case_night']} | {r['awake_min']} m | {r['asleep_min']} m | {r['eff_pct']}% | "
            f"{r['bed_rel']}–{r['wake_rel']} | {r['eve_steps_sum']} | {r['eve_bpm_max']} bpm | "
            f"{r['ovn_bpm_min']} bpm | {r['mode']} |"
        )

    (OUT_DIR / "reproduced_tables.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Reproduced tables & 3 figures cleanly. Primary Pettitt CP = Day {primary_cp}, K_T = {cp_results['awake_min']['K_T']}, p = {cp_results['awake_min']['p_pettitt']:.2e}")
    print(f"Daytime steps -> awake: rho = {lookup_act[('steps_day','awake_min')]['rho']:+.3f}, block CI = [{lookup_act[('steps_day','awake_min')]['boot_ci_lo']:+.3f}, {lookup_act[('steps_day','awake_min')]['boot_ci_hi']:+.3f}], n = {lookup_act[('steps_day','awake_min')]['n']}")
    print(f"Lag-1 ACF awake_min: r = {acf_results['awake_min'][0]['r']:+.3f} (n = {acf_results['awake_min'][0]['n_pairs']})")


if __name__ == "__main__":
    main()
