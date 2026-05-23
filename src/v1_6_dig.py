"""v1.6 dig — Probe L (empirical test of v1.5 structural claim) + Probe K
(cross-source Probe 7 robustness via CDC weekly state-cause flu/pneumonia).

Per PRE_REG_v1.6_redline.md.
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

NH_FOCAL_MONTHS = set(range(5, 11))
WINTER_FOCAL_WEEKS = set(range(44, 54)) | set(range(1, 17))
BOOT_N = 10_000
SEED = 2026


def bootstrap_mean_ci(values, b=BOOT_N, seed=SEED):
    rng = np.random.default_rng(seed)
    n = len(values)
    if n < 2:
        return float("nan"), float("nan"), float("nan")
    boots = np.array([rng.choice(values, n, replace=True).mean() for _ in range(b)])
    return float(values.mean()), float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))


def peak_month_per_year(monthly_df, value_col="value"):
    out = []
    for yr, grp in monthly_df.groupby("year"):
        sub = grp[grp["month"].isin(NH_FOCAL_MONTHS)].copy()
        if len(sub) == 0:
            continue
        mx = sub[value_col].max()
        cands = sub[sub[value_col] == mx].sort_values("month")
        out.append({"year": int(yr), "peak_month": int(cands.iloc[0]["month"])})
    return pd.DataFrame(out)


def aggregate_weekly_to_monthly(weekly_df, value_col="value"):
    df = weekly_df.copy()
    def iso_to_month(yr, wk):
        try:
            return datetime.fromisocalendar(int(yr), int(wk), 4).month
        except (ValueError, TypeError):
            return None
    df["month"] = df.apply(lambda r: iso_to_month(r["iso_year"], r["iso_week"]), axis=1)
    df = df.dropna(subset=["month"]).rename(columns={"iso_year": "year"})
    return df.groupby(["year", "month"])[value_col].sum().reset_index()


# ============================================================================
#  Probe L — Empirical test of v1.5 structural claim
# ============================================================================

def probe_L_peak_month_variance(out: dict):
    print("\n[L] EMPIRICAL TEST: do v1.3 MCOD probes have peak-month σ < 0.5?")
    m = pd.read_parquet(CLEAN / "probes_monthly_mcod.parquet")
    m = m[m["year"] != 2020].rename(columns={"n": "value"})

    sub_out = {}
    for probe_id in ["2_drowning_W65_W74", "3_boating_V90_V94",
                      "5_heatstroke_X30", "6_sunburn_L55"]:
        probe = m[m["probe_id"] == probe_id]
        peaks = peak_month_per_year(probe)
        if len(peaks) < 2:
            sub_out[probe_id] = {"disposition": "INSUFF"}
            continue
        pm = peaks["peak_month"].values
        sigma = float(np.std(pm, ddof=1))
        mean = float(np.mean(pm))
        # Modal peak
        unique, counts = np.unique(pm, return_counts=True)
        modal_idx = counts.argmax()
        modal = int(unique[modal_idx])
        modal_pct = float(counts[modal_idx]) / len(pm)
        meets_threshold = sigma < 0.5
        sub_out[probe_id] = {
            "n_years": int(len(pm)),
            "peak_months": pm.tolist(),
            "mean_peak_month": mean,
            "sigma_peak_month": sigma,
            "modal_peak_month": modal,
            "modal_pct_years": modal_pct,
            "meets_locked_threshold_sigma_lt_0.5": meets_threshold,
        }
        print(f"  {probe_id:25s} n={len(pm):2d} σ_mo={sigma:.3f} "
              f"modal={modal} ({modal_pct*100:.0f}% of years) "
              f"threshold_met={'YES' if meets_threshold else 'NO'}")

    # Disposition
    n_meet = sum(1 for k, v in sub_out.items()
                  if isinstance(v, dict) and v.get("meets_locked_threshold_sigma_lt_0.5"))
    n_probes = sum(1 for k, v in sub_out.items()
                    if isinstance(v, dict) and "sigma_peak_month" in v)
    if n_meet == n_probes:
        disp = "L_CONFIRMED"
    elif n_meet >= 2:
        disp = "L_PARTIAL"
    else:
        disp = "L_REFUTED"
    print(f"  Disposition: {n_meet}/{n_probes} probes meet σ<0.5 threshold → {disp}")
    sub_out["_disposition"] = disp
    sub_out["_n_meet"] = n_meet
    sub_out["_n_probes"] = n_probes
    out["L_peak_month_variance"] = sub_out


# ============================================================================
#  Probe K — CDC weekly state-cause flu/pneumonia
# ============================================================================

def load_cdc_weekly_flu_pneumonia(jurisdiction_filter=None):
    """Load CDC weekly state-cause influenza_and_pneumonia mortality.

    Two datasets: 2014-2019 (muzy-jte6) + 2020-2023 (3yf8-kanr). Schemas differ
    slightly (column name 'influenza_and_pneumonia_j09_j18' vs '_j10').
    """
    rows = []
    for fn, col_name, week_col, year_col in [
        ("weekly_2014_2019.json", "influenza_and_pneumonia_j09_j18", "mmwrweek", "mmwryear"),
        ("weekly_2020_2023.json", "influenza_and_pneumonia_j10", "mmwrweek", "mmwryear"),
    ]:
        p = RAW / "cdc_weekly_causes" / fn
        if not p.exists():
            continue
        j = json.loads(p.read_text(encoding="utf-8"))
        for rec in j:
            if jurisdiction_filter is not None:
                if rec.get("jurisdiction_of_occurrence") != jurisdiction_filter:
                    continue
            yr = rec.get(year_col)
            wk = rec.get(week_col)
            val = rec.get(col_name)
            if yr is None or wk is None or val is None:
                continue
            try:
                yr_i = int(yr); wk_i = int(wk); val_i = int(val)
            except (ValueError, TypeError):
                continue
            if yr_i == 2020:
                continue
            rows.append({"iso_year": yr_i, "iso_week": wk_i,
                         "value": val_i,
                         "jurisdiction": rec.get("jurisdiction_of_occurrence")})
    df = pd.DataFrame(rows)
    return df


def load_trends_national_weekly():
    us_states = ["florida", "north_carolina", "south_carolina", "georgia",
                 "california", "texas", "new_york", "new_jersey",
                 "massachusetts", "alabama", "louisiana", "oregon"]
    frames = []
    for s in us_states:
        df = pd.read_csv(RAW / "trends" / f"{s}.csv")
        df["date"] = pd.to_datetime(df["date"])
        iso = df["date"].dt.isocalendar()
        df["iso_year"] = iso["year"]
        df["iso_week"] = iso["week"]
        df = df.rename(columns={"ice cream": "value"})
        df = df[df["iso_year"] != 2020]
        frames.append(df[["iso_year", "iso_week", "value"]])
    return pd.concat(frames).groupby(["iso_year", "iso_week"])["value"].mean().reset_index()


def load_trends_fl_weekly():
    df = pd.read_csv(RAW / "trends" / "florida.csv")
    df["date"] = pd.to_datetime(df["date"])
    iso = df["date"].dt.isocalendar()
    df["iso_year"] = iso["year"]
    df["iso_week"] = iso["week"]
    df = df.rename(columns={"ice cream": "value"})
    df = df[df["iso_year"] != 2020]
    return df.groupby(["iso_year", "iso_week"])["value"].mean().reset_index()


def peak_week_winter(weekly_df, smooth=3):
    out = []
    ywk = weekly_df.copy()
    ywk["season"] = np.where(ywk["iso_week"] >= 44,
                              ywk["iso_year"] + 1, ywk["iso_year"])
    for season, grp in ywk.groupby("season"):
        sub = grp[grp["iso_week"].isin(WINTER_FOCAL_WEEKS)].copy()
        if len(sub) < 5:
            continue
        sub["_order"] = sub["iso_week"].apply(
            lambda w: (w - 44) if w >= 44 else (w + 9))
        sub = sub.sort_values("_order")
        sub["smoothed"] = sub["value"].rolling(smooth, center=True, min_periods=1).mean()
        if sub["smoothed"].isna().all():
            continue
        mx = sub["smoothed"].max()
        cands = sub[sub["smoothed"] >= (mx - 0.5)].sort_values("_order")
        top = cands.iloc[0]
        out.append({"year": int(season), "peak_week": int(top["iso_week"])})
    return pd.DataFrame(out)


def peak_week_summer(weekly_df, smooth=3):
    out = []
    for yr, grp in weekly_df.groupby("iso_year"):
        sub = grp[grp["iso_week"].isin(set(range(18, 41)))].copy()
        if len(sub) < 5:
            continue
        sub = sub.sort_values("iso_week")
        sub["smoothed"] = sub["value"].rolling(smooth, center=True, min_periods=1).mean()
        if sub["smoothed"].isna().all():
            continue
        mx = sub["smoothed"].max()
        cands = sub[sub["smoothed"] >= (mx - 0.5)].sort_values("iso_week")
        top = cands.iloc[0]
        out.append({"year": int(yr), "peak_week": int(top["iso_week"])})
    return pd.DataFrame(out)


def probe_K_cdc_flu_robustness(out: dict):
    print("\n[K] CDC WEEKLY FLU/PNEUMONIA MORTALITY — Probe 7 robustness check")

    # K1: national flu/pneumonia mortality (pool all jurisdictions) vs national Trends
    flu_nat = load_cdc_weekly_flu_pneumonia(jurisdiction_filter="United States")
    if len(flu_nat) == 0:
        # Try aggregating across states
        flu_all = load_cdc_weekly_flu_pneumonia()
        flu_nat = flu_all.groupby(["iso_year", "iso_week"])["value"].sum().reset_index()
        flu_nat["jurisdiction"] = "ALL_AGGREGATED"
    print(f"  CDC national flu/pneumonia rows: {len(flu_nat)}")

    trends_nat = load_trends_national_weekly()
    flu_peaks = peak_week_winter(flu_nat)
    trends_peaks = peak_week_summer(trends_nat)

    merged = flu_peaks.merge(trends_peaks, on="year", suffixes=("_flu", "_trends"))
    if len(merged) >= 2:
        # Same convention as v1.3 winter-peak: shift probe-week by -52 if it's >= 44
        merged["delta_weeks"] = merged["peak_week_flu"] - merged["peak_week_trends"]
        mask = merged["peak_week_flu"] >= 44
        merged.loc[mask, "delta_weeks"] -= 52
        d = merged["delta_weeks"].values
        mean_d, ci_lo, ci_hi = bootstrap_mean_ci(d)
        gate = "ANTI_PHASE_PASSED" if mean_d <= -15 else "ANTI_PHASE_FAILED"
        # Concordance with v1.3 Probe 7 (-25.20)
        diff_p7 = mean_d - (-25.20)
        concordant = abs(diff_p7) <= 3.0
        print(f"  K1 national flu deaths: Δ̄={mean_d:+.2f}wk CI=[{ci_lo:+.2f},{ci_hi:+.2f}] "
              f"n={len(d)} → {gate}")
        print(f"     vs Probe 7 ILINet (-25.20): diff={diff_p7:+.2f}wk → "
              f"{'SOURCE_CONCORDANT' if concordant else 'SOURCE_DIVERGENT'}")
        out["K1_national_flu_deaths"] = {
            "n": int(len(d)), "mean": mean_d, "ci_lo": ci_lo, "ci_hi": ci_hi,
            "p7_dbar": -25.20, "diff_from_p7": diff_p7,
            "gate_disposition": gate,
            "concordance_disposition": "SOURCE_CONCORDANT" if concordant else "SOURCE_DIVERGENT",
            "per_year": merged[["year", "peak_week_flu", "peak_week_trends", "delta_weeks"]].to_dict("records"),
        }
    else:
        print("  K1: insufficient data")
        out["K1_national_flu_deaths"] = {"disposition": "INSUFF"}

    # K2: FL flu/pneumonia mortality vs FL ice cream Trends
    flu_fl = load_cdc_weekly_flu_pneumonia(jurisdiction_filter="Florida")
    print(f"  CDC FL flu/pneumonia rows: {len(flu_fl)}")
    trends_fl = load_trends_fl_weekly()
    flu_fl_peaks = peak_week_winter(flu_fl)
    trends_fl_peaks = peak_week_summer(trends_fl)
    merged_fl = flu_fl_peaks.merge(trends_fl_peaks, on="year",
                                       suffixes=("_flu", "_trends"))
    if len(merged_fl) >= 2:
        merged_fl["delta_weeks"] = merged_fl["peak_week_flu"] - merged_fl["peak_week_trends"]
        mask = merged_fl["peak_week_flu"] >= 44
        merged_fl.loc[mask, "delta_weeks"] -= 52
        d = merged_fl["delta_weeks"].values
        mean_d, ci_lo, ci_hi = bootstrap_mean_ci(d)
        print(f"  K2 FL flu deaths: Δ̄={mean_d:+.2f}wk CI=[{ci_lo:+.2f},{ci_hi:+.2f}] "
              f"n={len(d)} (descriptive)")
        out["K2_florida_flu_deaths"] = {
            "n": int(len(d)), "mean": mean_d, "ci_lo": ci_lo, "ci_hi": ci_hi,
            "note": "descriptive per pre-reg, state-level concordance",
            "per_year": merged_fl[["year", "peak_week_flu", "peak_week_trends",
                                     "delta_weeks"]].to_dict("records"),
        }
    else:
        print("  K2: insufficient data")
        out["K2_florida_flu_deaths"] = {"disposition": "INSUFF"}


# ============================================================================
#  Main
# ============================================================================

def main():
    print("=" * 80)
    print("v1.6 DIG — Probe L (peak-month variance) + Probe K (CDC flu robustness)")
    print("Per PRE_REG_v1.6_redline.md")
    print("=" * 80)

    results = {"schema_version": "v1.6.0",
                "ran_at": datetime.now().isoformat()}
    probe_L_peak_month_variance(results)
    probe_K_cdc_flu_robustness(results)

    out_path = RESULTS / "v1_6_dig_results.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"\n[OUT] {out_path}")

    print("\n" + "=" * 80)
    print("v1.6 HEADLINE")
    print("=" * 80)
    print(f"  L disposition: {results['L_peak_month_variance'].get('_disposition', '?')}")
    print(f"  K1 concordance: {results.get('K1_national_flu_deaths', {}).get('concordance_disposition', '?')}")


if __name__ == "__main__":
    main()
