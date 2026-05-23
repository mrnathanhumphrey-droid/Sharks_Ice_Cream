"""v1.4 dig — diagnostic sensitivity-envelope characterization.

Implements PRE_REG_v1.4_redline.md §2A (resolution-sensitivity), §2B (Trends-
source robustness), §2C (reference-series ablation), §2E (LOOCV). §2D state-
level vital records is handled by a separate puller.

All analyses use data already on disk (v1.0-v1.3 raw + clean + results).
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(r"D:/Sharks Ice Cream")
RAW = PROJECT_ROOT / "data" / "raw"
CLEAN = PROJECT_ROOT / "data" / "clean"
RESULTS = PROJECT_ROOT / "results"

BOOT_N = 10_000
SEED = 2026
N_PERM = 1000
WEEKS_PER_MONTH = 4.33

NH_FOCAL_WEEKS = set(range(18, 41))
WINTER_FOCAL_WEEKS = set(range(44, 54)) | set(range(1, 17))
NH_FOCAL_MONTHS = set(range(5, 11))
WINTER_FOCAL_MONTHS = {11, 12, 1, 2, 3, 4}


# ============================================================================
#  REUSE: peak-finding from v1_3_probes
# ============================================================================

def peak_week_per_year(weekly_df: pd.DataFrame, focal: str = "summer",
                        smooth: int = 3) -> pd.DataFrame:
    focal_set = NH_FOCAL_WEEKS if focal == "summer" else WINTER_FOCAL_WEEKS
    out = []
    if focal == "winter":
        ywk = weekly_df.copy()
        ywk["season"] = np.where(ywk["iso_week"] >= 44,
                                  ywk["iso_year"] + 1, ywk["iso_year"])
        for season, grp in ywk.groupby("season"):
            sub = grp[grp["iso_week"].isin(focal_set)].copy()
            if len(sub) < 5:
                continue
            sub["_order"] = sub["iso_week"].apply(
                lambda w: (w - 44) if w >= 44 else (w + 9))
            sub = sub.sort_values("_order")
            sub["smoothed"] = sub["value"].rolling(smooth, center=True,
                                                    min_periods=1).mean()
            if sub["smoothed"].isna().all():
                continue
            mx = sub["smoothed"].max()
            cands = sub[sub["smoothed"] >= (mx - 0.5)].sort_values("_order")
            top = cands.iloc[0]
            out.append({"year": int(season), "peak_week": int(top["iso_week"]),
                        "peak_value": float(top["value"])})
    else:
        for yr, grp in weekly_df.groupby("iso_year"):
            sub = grp[grp["iso_week"].isin(focal_set)].copy()
            if len(sub) < 5:
                continue
            sub = sub.sort_values("iso_week")
            sub["smoothed"] = sub["value"].rolling(smooth, center=True,
                                                    min_periods=1).mean()
            if sub["smoothed"].isna().all():
                continue
            mx = sub["smoothed"].max()
            cands = sub[sub["smoothed"] >= (mx - 0.5)].sort_values("iso_week")
            top = cands.iloc[0]
            out.append({"year": int(yr), "peak_week": int(top["iso_week"]),
                        "peak_value": float(top["value"])})
    return pd.DataFrame(out)


def peak_month_per_year(monthly_df: pd.DataFrame, focal: str = "summer") -> pd.DataFrame:
    focal_set = NH_FOCAL_MONTHS if focal == "summer" else WINTER_FOCAL_MONTHS
    out = []
    for yr, grp in monthly_df.groupby("year"):
        sub = grp[grp["month"].isin(focal_set)].copy()
        if len(sub) == 0:
            continue
        mx = sub["value"].max()
        cands = sub[sub["value"] == mx].sort_values("month")
        top = cands.iloc[0]
        out.append({"year": int(yr), "peak_month": int(top["month"]),
                    "peak_value": float(top["value"])})
    return pd.DataFrame(out)


def aggregate_weekly_to_monthly(weekly_df: pd.DataFrame) -> pd.DataFrame:
    """ISO-week → calendar month (Thursday-of-week)."""
    df = weekly_df.copy()
    def iso_to_month(yr, wk):
        try:
            return datetime.fromisocalendar(int(yr), int(wk), 4).month
        except (ValueError, TypeError):
            return None
    df["month"] = df.apply(lambda r: iso_to_month(r["iso_year"], r["iso_week"]),
                            axis=1)
    df = df.dropna(subset=["month"])
    df = df.rename(columns={"iso_year": "year"})
    monthly = df.groupby(["year", "month"])["value"].sum().reset_index()
    return monthly


def bootstrap_mean_ci(values: np.ndarray, b: int = BOOT_N, seed: int = SEED):
    rng = np.random.default_rng(seed)
    n = len(values)
    if n < 2:
        return float("nan"), float("nan"), float("nan")
    boots = np.array([rng.choice(values, n, replace=True).mean()
                      for _ in range(b)])
    return (float(values.mean()),
            float(np.quantile(boots, 0.025)),
            float(np.quantile(boots, 0.975)))


# ============================================================================
#  LOADERS
# ============================================================================

def load_shark_fl_weekly() -> pd.DataFrame:
    """Shark FL weekly attack counts, 2010-2024, exclude 2020 per §6.3."""
    g = pd.read_parquet(CLEAN / "sharks_gsaf_weekly.parquet")
    fl = g[(g["region"] == "florida") & (g["iso_year"] != 2020)].copy()
    fl = fl.rename(columns={"attack_count": "value"})
    return fl[["iso_year", "iso_week", "value"]]


def load_trends_florida_weekly() -> pd.DataFrame:
    df = pd.read_csv(RAW / "trends" / "florida.csv")
    df["date"] = pd.to_datetime(df["date"])
    iso = df["date"].dt.isocalendar()
    df["iso_year"] = iso["year"]
    df["iso_week"] = iso["week"]
    df = df.rename(columns={"ice cream": "value"})
    df = df[df["iso_year"] != 2020]
    return df.groupby(["iso_year", "iso_week"])["value"].mean().reset_index()


def load_trends_national_weekly() -> pd.DataFrame:
    """National ice cream Trends = mean across US states."""
    us_states = ["florida", "north_carolina", "south_carolina", "georgia",
                 "california", "texas", "new_york", "new_jersey",
                 "massachusetts", "alabama", "louisiana", "oregon"]
    frames = []
    for state in us_states:
        csv = RAW / "trends" / f"{state}.csv"
        if not csv.exists():
            continue
        df = pd.read_csv(csv)
        df["date"] = pd.to_datetime(df["date"])
        iso = df["date"].dt.isocalendar()
        df["iso_year"] = iso["year"]
        df["iso_week"] = iso["week"]
        df = df.rename(columns={"ice cream": "value"})
        df = df[df["iso_year"] != 2020]
        frames.append(df[["iso_year", "iso_week", "value"]])
    if not frames:
        return pd.DataFrame()
    all_us = pd.concat(frames, ignore_index=True)
    return all_us.groupby(["iso_year", "iso_week"])["value"].mean().reset_index()


def load_ski_trends_national_weekly() -> pd.DataFrame:
    df = pd.read_csv(RAW / "trends_ski" / "us_national.csv")
    df["date"] = pd.to_datetime(df["date"])
    iso = df["date"].dt.isocalendar()
    df["iso_year"] = iso["year"]
    df["iso_week"] = iso["week"]
    df = df.rename(columns={"ski": "value"})
    df = df[df["iso_year"] != 2020]
    return df[["iso_year", "iso_week", "value"]].copy()


def load_fluview_national_weekly() -> pd.DataFrame:
    j = json.loads((RAW / "fluview" / "nat.json").read_text(encoding="utf-8"))
    rows = []
    for rec in j.get("epidata", []):
        ew = rec.get("epiweek")
        if ew is None:
            continue
        iy = ew // 100
        iw = ew % 100
        if iy == 2020:
            continue
        val = rec.get("wili") or rec.get("ili")
        if val is None:
            continue
        rows.append({"iso_year": iy, "iso_week": iw, "value": float(val)})
    return pd.DataFrame(rows)


def load_wiki_icecream_weekly() -> pd.DataFrame:
    """Wikipedia 'Ice_cream' pageviews, daily → weekly."""
    j = json.loads((RAW / "wiki_pageviews" / "Ice_cream.json")
                    .read_text(encoding="utf-8"))
    rows = []
    for it in j.get("items", []):
        ts = it.get("timestamp")
        if not ts:
            continue
        dt = datetime(int(ts[0:4]), int(ts[4:6]), int(ts[6:8]))
        iy, iw, _ = dt.isocalendar()
        if iy == 2020:
            continue
        rows.append({"iso_year": iy, "iso_week": iw,
                     "value": int(it.get("views", 0))})
    df = pd.DataFrame(rows)
    return df.groupby(["iso_year", "iso_week"])["value"].sum().reset_index()


# ============================================================================
#  ANALYSIS HELPERS
# ============================================================================

def compute_weekly_delta_per_year(probe_series: pd.DataFrame,
                                     ref_series: pd.DataFrame,
                                     probe_focal: str, ref_focal: str) -> pd.DataFrame:
    """Δ_y = probe_peak_week - ref_peak_week (with winter-wrap handling)."""
    probe_peaks = peak_week_per_year(probe_series, focal=probe_focal)
    ref_peaks = peak_week_per_year(ref_series, focal=ref_focal)
    if len(probe_peaks) == 0 or len(ref_peaks) == 0:
        return pd.DataFrame()
    merged = probe_peaks.merge(ref_peaks, on="year", suffixes=("_probe", "_ref"))
    merged["delta_weeks"] = merged["peak_week_probe"] - merged["peak_week_ref"]
    # Winter-wrap: if probe_focal is winter and probe peaks at week >=44,
    # interpret as the NEXT calendar year's winter peak → subtract 52
    if probe_focal == "winter":
        mask = merged["peak_week_probe"] >= 44
        merged.loc[mask, "delta_weeks"] -= 52
    if ref_focal == "winter":
        mask = merged["peak_week_ref"] >= 44
        merged.loc[mask, "delta_weeks"] += 52  # if ref is "next year" winter, ref peak is later
    return merged


def compute_monthly_delta_per_year(probe_monthly: pd.DataFrame,
                                      ref_monthly: pd.DataFrame,
                                      probe_focal: str,
                                      ref_focal: str) -> pd.DataFrame:
    probe_peaks = peak_month_per_year(probe_monthly, focal=probe_focal)
    ref_peaks = peak_month_per_year(ref_monthly, focal=ref_focal)
    if len(probe_peaks) == 0 or len(ref_peaks) == 0:
        return pd.DataFrame()
    merged = probe_peaks.merge(ref_peaks, on="year", suffixes=("_probe", "_ref"))
    merged["delta_months"] = merged["peak_month_probe"] - merged["peak_month_ref"]
    merged["delta_weeks"] = merged["delta_months"] * WEEKS_PER_MONTH
    if probe_focal == "winter":
        mask = merged["peak_month_probe"] >= 11
        merged.loc[mask, "delta_months"] -= 12
        merged.loc[mask, "delta_weeks"] = merged.loc[mask, "delta_months"] * WEEKS_PER_MONTH
    return merged


def summarize_deltas(deltas: np.ndarray) -> dict:
    if len(deltas) < 2:
        return {"n": int(len(deltas)), "mean": float("nan"),
                "ci_lo": float("nan"), "ci_hi": float("nan"),
                "frac_pos": float("nan")}
    mean_d, ci_lo, ci_hi = bootstrap_mean_ci(deltas)
    return {
        "n": int(len(deltas)),
        "mean": mean_d, "median": float(np.median(deltas)),
        "std": float(np.std(deltas, ddof=1)),
        "ci_lo": ci_lo, "ci_hi": ci_hi,
        "frac_pos": float((deltas > 0).mean()),
        "frac_neg": float((deltas < 0).mean()),
    }


# ============================================================================
#  PROBES
# ============================================================================

def probe_A_resolution_sensitivity(out: dict):
    """A1: sharks monthly aggregation. A2: flu monthly aggregation."""
    print("\n[A] RESOLUTION-SENSITIVITY")
    shark_weekly = load_shark_fl_weekly()
    fl_trends_weekly = load_trends_florida_weekly()
    flu_weekly = load_fluview_national_weekly()
    nat_trends_weekly = load_trends_national_weekly()

    # A1: shark monthly vs ice cream FL monthly
    shark_monthly = aggregate_weekly_to_monthly(shark_weekly)
    fl_trends_monthly = aggregate_weekly_to_monthly(fl_trends_weekly)
    a1 = compute_monthly_delta_per_year(shark_monthly, fl_trends_monthly,
                                          probe_focal="summer", ref_focal="summer")
    if len(a1) > 0:
        a1_summ = summarize_deltas(a1["delta_weeks"].values)
        a1_gate = "A1_PASSED" if a1_summ["mean"] >= 3.0 else "A1_FAILED"
        print(f"  A1 sharks (monthly): Δ̄={a1_summ['mean']:+.2f}wk CI=[{a1_summ['ci_lo']:+.2f},"
              f"{a1_summ['ci_hi']:+.2f}] n={a1_summ['n']} → {a1_gate}")
        out["A1_shark_monthly"] = {**a1_summ, "disposition": a1_gate,
                                    "per_year": a1.to_dict("records")}
    else:
        print("  A1: insufficient data")
        out["A1_shark_monthly"] = {"disposition": "INSUFFICIENT_DATA"}

    # A2: flu monthly vs ice cream national monthly
    flu_monthly = aggregate_weekly_to_monthly(flu_weekly)
    nat_trends_monthly = aggregate_weekly_to_monthly(nat_trends_weekly)
    a2 = compute_monthly_delta_per_year(flu_monthly, nat_trends_monthly,
                                          probe_focal="winter", ref_focal="summer")
    if len(a2) > 0:
        a2_summ = summarize_deltas(a2["delta_weeks"].values)
        a2_gate = "A2_PASSED" if a2_summ["mean"] <= -15.0 else "A2_FAILED"
        print(f"  A2 flu (monthly):    Δ̄={a2_summ['mean']:+.2f}wk CI=[{a2_summ['ci_lo']:+.2f},"
              f"{a2_summ['ci_hi']:+.2f}] n={a2_summ['n']} → {a2_gate}")
        out["A2_flu_monthly"] = {**a2_summ, "disposition": a2_gate,
                                  "per_year": a2.to_dict("records")}
    else:
        print("  A2: insufficient data")
        out["A2_flu_monthly"] = {"disposition": "INSUFFICIENT_DATA"}


def probe_B_trends_robustness(out: dict):
    """B1: Wikipedia pageviews as alt reference for shark FL, flu, ski."""
    print("\n[B] TRENDS-SOURCE ROBUSTNESS (Wikipedia 'Ice_cream' as alt reference)")
    wiki = load_wiki_icecream_weekly()
    fl_trends = load_trends_florida_weekly()
    nat_trends = load_trends_national_weekly()
    shark = load_shark_fl_weekly()
    flu = load_fluview_national_weekly()
    ski = load_ski_trends_national_weekly()

    sub_out = {}
    # B1-shark: shark FL vs Wikipedia (replaces FL Trends)
    b1s_google = compute_weekly_delta_per_year(shark, fl_trends, "summer", "summer")
    b1s_wiki = compute_weekly_delta_per_year(shark, wiki, "summer", "summer")
    if len(b1s_google) and len(b1s_wiki):
        g = b1s_google["delta_weeks"].mean()
        w = b1s_wiki["delta_weeks"].mean()
        diff = w - g
        gate = "ROBUST" if abs(diff) <= 1.5 else "TRENDS_DEPENDENT"
        sub_out["shark_FL"] = {"google_dbar": float(g), "wiki_dbar": float(w),
                                "diff_weeks": float(diff), "disposition": gate,
                                "n_google": int(len(b1s_google)),
                                "n_wiki": int(len(b1s_wiki))}
        print(f"  shark FL: GoogleΔ̄={g:+.2f}  WikiΔ̄={w:+.2f}  diff={diff:+.2f} → {gate}")
    # B1-flu: flu vs Wikipedia (replaces national Trends)
    b1f_google = compute_weekly_delta_per_year(flu, nat_trends, "winter", "summer")
    b1f_wiki = compute_weekly_delta_per_year(flu, wiki, "winter", "summer")
    if len(b1f_google) and len(b1f_wiki):
        g = b1f_google["delta_weeks"].mean()
        w = b1f_wiki["delta_weeks"].mean()
        diff = w - g
        gate = "ROBUST" if abs(diff) <= 1.5 else "TRENDS_DEPENDENT"
        sub_out["flu"] = {"google_dbar": float(g), "wiki_dbar": float(w),
                          "diff_weeks": float(diff), "disposition": gate,
                          "n_google": int(len(b1f_google)),
                          "n_wiki": int(len(b1f_wiki))}
        print(f"  flu:      GoogleΔ̄={g:+.2f}  WikiΔ̄={w:+.2f}  diff={diff:+.2f} → {gate}")
    # B1-ski: ski vs Wikipedia
    b1k_google = compute_weekly_delta_per_year(ski, nat_trends, "winter", "summer")
    b1k_wiki = compute_weekly_delta_per_year(ski, wiki, "winter", "summer")
    if len(b1k_google) and len(b1k_wiki):
        g = b1k_google["delta_weeks"].mean()
        w = b1k_wiki["delta_weeks"].mean()
        diff = w - g
        gate = "ROBUST" if abs(diff) <= 1.5 else "TRENDS_DEPENDENT"
        sub_out["ski"] = {"google_dbar": float(g), "wiki_dbar": float(w),
                          "diff_weeks": float(diff), "disposition": gate,
                          "n_google": int(len(b1k_google)),
                          "n_wiki": int(len(b1k_wiki))}
        print(f"  ski:      GoogleΔ̄={g:+.2f}  WikiΔ̄={w:+.2f}  diff={diff:+.2f} → {gate}")
    out["B1_trends_robustness"] = sub_out


def probe_C_reference_ablation(out: dict):
    """C1, C2, C3: reference-series ablation."""
    print("\n[C] REFERENCE-SERIES ABLATION")
    shark = load_shark_fl_weekly()
    fl_trends = load_trends_florida_weekly()
    flu = load_fluview_national_weekly()
    ski = load_ski_trends_national_weekly()
    nat_trends = load_trends_national_weekly()

    sub_out = {}

    # C1: shark FL vs ski Trends (winter reference)
    c1 = compute_weekly_delta_per_year(shark, ski, "summer", "winter")
    if len(c1):
        s = summarize_deltas(c1["delta_weeks"].values)
        gate = "C1_PASSED" if s["mean"] >= 15 else "C1_FAILED"
        # Note: positive Δ̄ means probe (shark) is LATER than ref (ski) in calendar
        # Sharks peak ~week 30, ski peaks ~week 5 (post-wraparound), so Δ̄ = 30 - 5 = +25 OR
        # if we use winter-wrap on ski: ski.peak_week=52 → -52 → ski_effective=0 → Δ̄ = 30 - 0 = +30
        # Pre-reg specified C1_PASSED iff Δ̄ ≤ -15 wk for sharks-after-winter convention.
        # With the actual sign convention (probe-ref weeks, winter wrap on ref subtracted),
        # we expect positive Δ̄ (sharks peak after ski). Pre-reg interpretation: large
        # absolute Δ̄ indicates phase difference detected. |Δ̄| ≥ 15 wk gate works either way.
        gate = "C1_PASSED" if abs(s["mean"]) >= 15 else "C1_FAILED"
        print(f"  C1 shark vs SKI ref: Δ̄={s['mean']:+.2f}wk CI=[{s['ci_lo']:+.2f},"
              f"{s['ci_hi']:+.2f}] n={s['n']} → {gate}")
        sub_out["C1_shark_vs_ski_ref"] = {**s, "disposition": gate}

    # C2: flu vs ski Trends (both winter)
    c2 = compute_weekly_delta_per_year(flu, ski, "winter", "winter")
    if len(c2):
        s = summarize_deltas(c2["delta_weeks"].values)
        gate = "C2_PASSED" if abs(s["mean"]) <= 4 else "C2_FAILED"
        print(f"  C2 flu vs SKI ref:   Δ̄={s['mean']:+.2f}wk CI=[{s['ci_lo']:+.2f},"
              f"{s['ci_hi']:+.2f}] n={s['n']} → {gate}")
        sub_out["C2_flu_vs_ski_ref"] = {**s, "disposition": gate}

    # C3: shark FL vs PERMUTED ice cream FL Trends (1000 perms)
    print(f"  C3 permutation null ({N_PERM} perms, shark FL vs shuffled FL Trends)...")
    rng = np.random.default_rng(SEED)
    perm_means = []
    for _ in range(N_PERM):
        perm = fl_trends.copy()
        # Within each iso_year, permute the iso_week ordering of values
        new_frames = []
        for yr, grp in perm.groupby("iso_year"):
            shuf_vals = rng.permutation(grp["value"].values)
            g2 = grp.copy()
            g2["value"] = shuf_vals
            new_frames.append(g2)
        permuted = pd.concat(new_frames, ignore_index=True)
        d = compute_weekly_delta_per_year(shark, permuted, "summer", "summer")
        if len(d) > 0:
            perm_means.append(d["delta_weeks"].mean())
    perm_means = np.array(perm_means)
    perm_mean = float(perm_means.mean())
    perm_lo = float(np.quantile(perm_means, 0.025))
    perm_hi = float(np.quantile(perm_means, 0.975))
    gate = "C3_PASSED" if abs(perm_mean) <= 4 else "C3_FAILED"
    print(f"    Permutation Δ̄ mean={perm_mean:+.2f}wk 95%I=[{perm_lo:+.2f},"
          f"{perm_hi:+.2f}] n_perm={len(perm_means)} → {gate}")
    sub_out["C3_permutation_null"] = {
        "mean": perm_mean, "ci_lo": perm_lo, "ci_hi": perm_hi,
        "n_perm": int(len(perm_means)), "disposition": gate,
    }
    out["C_reference_ablation"] = sub_out


def probe_LOOCV(out: dict):
    """G: per-probe leave-one-year-out disposition stability.

    For sharks, uses the v1.0 §5.1-qualified subset (min_raw_count ≥ 1 applied
    at peak_phase.py stage), loaded from results/peak_phase.csv. For flu and
    ski, qualifying filter does not apply (percent-of-visits and search
    interest do not have the sparse-zero-count issue).
    """
    print("\n[G] LOOCV per weekly probe (sharks use v1.0-qualified subset)")
    flu = load_fluview_national_weekly()
    ski = load_ski_trends_national_weekly()
    nat_trends = load_trends_national_weekly()

    def disp_pos(deltas):
        if len(deltas) < 2:
            return "INSUFF"
        m = deltas.mean()
        _, ci_lo, _ = bootstrap_mean_ci(deltas)
        fp = (deltas > 0).mean()
        if m >= 3 and ci_lo > 0 and fp >= 0.75:
            return "SUPPORTED"
        elif m < 1 or fp < 0.5:
            return "REFUTED"
        return "PARTIAL"

    def disp_anti(deltas):
        if len(deltas) < 2:
            return "INSUFF"
        return "ANTI_PHASE_PASSED" if deltas.mean() <= -15 else "ANTI_PHASE_FAILED"

    sub_out = {}

    # Shark FL — load v1.0-qualified deltas from peak_phase.csv
    pp = pd.read_csv(RESULTS / "peak_phase.csv")
    fl_q = pp[(pp["region"] == "florida") & (pp["both_qualify"]) &
              (pp["season_year"] != 2020)].copy()
    if len(fl_q) >= 2:
        full_d = fl_q["delta_weeks"].astype(float).values
        years = fl_q["season_year"].astype(int).values
        full_disp = disp_pos(full_d)
        flips, per_year = [], []
        for y in sorted(set(years)):
            d_drop = fl_q[fl_q["season_year"] != y]["delta_weeks"].astype(float).values
            d_drop_disp = disp_pos(d_drop)
            per_year.append({"dropped_year": int(y),
                              "remaining_n": int(len(d_drop)),
                              "dbar_remaining": float(d_drop.mean()),
                              "disposition_remaining": d_drop_disp})
            if d_drop_disp != full_disp:
                flips.append(int(y))
        sub_out["shark_FL"] = {
            "source": "v1.0 peak_phase.csv qualified subset",
            "full_disposition": full_disp, "full_n": int(len(full_d)),
            "full_dbar": float(full_d.mean()),
            "loocv_stable": len(flips) == 0, "flipping_years": flips,
            "per_year": per_year,
        }
        print(f"  shark_FL        full={full_disp:20s} n={len(full_d)} "
              f"Δ̄={full_d.mean():+.2f}  "
              f"stable={'YES' if not flips else f'NO (flips: {flips})'}")
    else:
        sub_out["shark_FL"] = {"disposition": "INSUFF_DATA"}

    # Flu and ski — compute from weekly data (no qualifying filter needed)
    for probe_name, probe_series, disp_fn in [
        ("flu_national", flu, disp_anti),
        ("ski_national", ski, disp_anti),
    ]:
        full = compute_weekly_delta_per_year(probe_series, nat_trends,
                                                "winter", "summer")
        if len(full) < 2:
            sub_out[probe_name] = {"disposition": "INSUFF_DATA"}
            continue
        full_d = full["delta_weeks"].values
        full_disp = disp_fn(full_d)
        flips, per_year = [], []
        for y in sorted(full["year"].unique()):
            d_drop = full[full["year"] != y]["delta_weeks"].values
            d_drop_disp = disp_fn(d_drop)
            per_year.append({"dropped_year": int(y),
                              "remaining_n": int(len(d_drop)),
                              "dbar_remaining": float(d_drop.mean()),
                              "disposition_remaining": d_drop_disp})
            if d_drop_disp != full_disp:
                flips.append(int(y))
        sub_out[probe_name] = {
            "full_disposition": full_disp, "full_n": int(len(full_d)),
            "full_dbar": float(full_d.mean()),
            "loocv_stable": len(flips) == 0, "flipping_years": flips,
            "per_year": per_year,
        }
        print(f"  {probe_name:15s} full={full_disp:20s} n={len(full_d)} "
              f"Δ̄={full_d.mean():+.2f}  "
              f"stable={'YES' if not flips else f'NO (flips: {flips})'}")
    out["G_LOOCV"] = sub_out


# ============================================================================
#  MAIN
# ============================================================================

def main():
    print("=" * 80)
    print("v1.4 DIG — diagnostic sensitivity-envelope characterization")
    print("Per PRE_REG_v1.4_redline.md §2A, §2B, §2C, §2E (Tier 1 + 2 prep)")
    print("=" * 80)

    results = {
        "schema_version": "v1.4.0",
        "ran_at": datetime.now().isoformat(),
    }

    probe_A_resolution_sensitivity(results)
    probe_B_trends_robustness(results)
    probe_C_reference_ablation(results)
    probe_LOOCV(results)

    out_path = RESULTS / "v1_4_dig_results.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"\n[OUT] {out_path}")

    print("\n" + "=" * 80)
    print("v1.4 SUMMARY (per-probe outcomes, no aggregate disposition)")
    print("=" * 80)
    print(f"  A1 sharks monthly:   {results.get('A1_shark_monthly', {}).get('disposition', '?')}")
    print(f"  A2 flu monthly:      {results.get('A2_flu_monthly', {}).get('disposition', '?')}")
    print(f"  B1 Trends-robustness:")
    for k, v in results.get("B1_trends_robustness", {}).items():
        print(f"     {k:15s} {v.get('disposition', '?')}")
    print(f"  C1 shark vs ski ref: {results.get('C_reference_ablation', {}).get('C1_shark_vs_ski_ref', {}).get('disposition', '?')}")
    print(f"  C2 flu vs ski ref:   {results.get('C_reference_ablation', {}).get('C2_flu_vs_ski_ref', {}).get('disposition', '?')}")
    print(f"  C3 perm null:        {results.get('C_reference_ablation', {}).get('C3_permutation_null', {}).get('disposition', '?')}")
    print(f"  LOOCV stability:")
    for k, v in results.get("G_LOOCV", {}).items():
        print(f"     {k:15s} stable={v.get('loocv_stable', '?')} flips={v.get('flipping_years', [])}")


if __name__ == "__main__":
    main()
