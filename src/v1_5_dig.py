"""v1.5 dig — directly test the v1.4 reference-stability hypothesis.

Per PRE_REG_v1.5_redline.md:
  H: quantify peak-month / peak-week SD per reference series
  I: re-pair v1.3 MCOD probes with FL- and CA-stable Trends references
  J: descriptive investigation of NZ anomaly (Δ̄ = -5.75 wk)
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

NH_FOCAL_WEEKS = set(range(18, 41))
NH_FOCAL_MONTHS = set(range(5, 11))
WEEKS_PER_MONTH = 4.33
BOOT_N = 10_000
SEED = 2026


# ============================================================================
#  Helpers (shared logic with v1_4_dig.py)
# ============================================================================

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


def aggregate_weekly_to_monthly(weekly_df: pd.DataFrame,
                                value_col: str = "value") -> pd.DataFrame:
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
    return df.groupby(["year", "month"])[value_col].sum().reset_index()


def peak_week_per_year(weekly_df: pd.DataFrame, smooth: int = 3) -> pd.DataFrame:
    out = []
    for yr, grp in weekly_df.groupby("iso_year"):
        sub = grp[grp["iso_week"].isin(NH_FOCAL_WEEKS)].copy()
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
        out.append({"year": int(yr), "peak_week": int(top["iso_week"])})
    return pd.DataFrame(out)


def peak_month_per_year(monthly_df: pd.DataFrame,
                          value_col: str = "value") -> pd.DataFrame:
    out = []
    for yr, grp in monthly_df.groupby("year"):
        sub = grp[grp["month"].isin(NH_FOCAL_MONTHS)].copy()
        if len(sub) == 0:
            continue
        mx = sub[value_col].max()
        cands = sub[sub[value_col] == mx].sort_values("month")
        top = cands.iloc[0]
        out.append({"year": int(yr), "peak_month": int(top["month"])})
    return pd.DataFrame(out)


# ============================================================================
#  Loaders
# ============================================================================

def load_trends_state_weekly(state: str) -> pd.DataFrame:
    df = pd.read_csv(RAW / "trends" / f"{state}.csv")
    df["date"] = pd.to_datetime(df["date"])
    iso = df["date"].dt.isocalendar()
    df["iso_year"] = iso["year"]
    df["iso_week"] = iso["week"]
    df = df.rename(columns={"ice cream": "value"})
    df = df[df["iso_year"] != 2020]
    return df.groupby(["iso_year", "iso_week"])["value"].mean().reset_index()


def load_trends_national_weekly() -> pd.DataFrame:
    us_states = ["florida", "north_carolina", "south_carolina", "georgia",
                 "california", "texas", "new_york", "new_jersey",
                 "massachusetts", "alabama", "louisiana", "oregon"]
    frames = []
    for s in us_states:
        df = load_trends_state_weekly(s)
        frames.append(df)
    all_us = pd.concat(frames, ignore_index=True)
    return all_us.groupby(["iso_year", "iso_week"])["value"].mean().reset_index()


def load_wiki_weekly() -> pd.DataFrame:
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


def load_ski_national_weekly() -> pd.DataFrame:
    df = pd.read_csv(RAW / "trends_ski" / "us_national.csv")
    df["date"] = pd.to_datetime(df["date"])
    iso = df["date"].dt.isocalendar()
    df["iso_year"] = iso["year"]
    df["iso_week"] = iso["week"]
    df = df.rename(columns={"ski": "value"})
    df = df[df["iso_year"] != 2020]
    return df[["iso_year", "iso_week", "value"]].copy()


def load_mcod_probe_monthly(probe_id: str) -> pd.DataFrame:
    """Probe-specific MCOD monthly counts (national-only, PUF-suppressed state)."""
    m = pd.read_parquet(CLEAN / "probes_monthly_mcod.parquet")
    sub = m[(m["probe_id"] == probe_id) & (m["year"] != 2020)].copy()
    return sub.rename(columns={"n": "value"})[["year", "month", "value"]]


def load_nz_gsaf_weekly() -> pd.DataFrame:
    g = pd.read_parquet(CLEAN / "sharks_gsaf_weekly.parquet")
    return g[(g["region"] == "nz") & (g["iso_year"] != 2020)].rename(
        columns={"attack_count": "value"})[["iso_year", "iso_week", "value"]]


def load_nz_trends_weekly() -> pd.DataFrame:
    return load_trends_state_weekly("nz")


# ============================================================================
#  PROBE H — Reference peak-stability quantification
# ============================================================================

def probe_H_reference_stability(out: dict):
    print("\n[H] REFERENCE PEAK-STABILITY (σ of peak week / peak month per ref)")
    refs = {
        "FL_trends":       load_trends_state_weekly("florida"),
        "CA_trends":       load_trends_state_weekly("california"),
        "TX_trends":       load_trends_state_weekly("texas"),
        "NY_trends":       load_trends_state_weekly("new_york"),
        "national_pooled": load_trends_national_weekly(),
        "wikipedia_ice_cream": load_wiki_weekly(),
        "national_ski":    load_ski_national_weekly(),
    }
    rows = []
    for name, df in refs.items():
        # Weekly
        pw = peak_week_per_year(df)
        # Monthly (aggregate first)
        mo = aggregate_weekly_to_monthly(df)
        pm = peak_month_per_year(mo)
        if len(pw) >= 2:
            sigma_wk = float(np.std(pw["peak_week"].values, ddof=1))
            mean_wk = float(pw["peak_week"].mean())
        else:
            sigma_wk = float("nan"); mean_wk = float("nan")
        if len(pm) >= 2:
            sigma_mo = float(np.std(pm["peak_month"].values, ddof=1))
            mean_mo = float(pm["peak_month"].mean())
            sigma_mo_in_weeks = sigma_mo * WEEKS_PER_MONTH
        else:
            sigma_mo = float("nan"); mean_mo = float("nan")
            sigma_mo_in_weeks = float("nan")
        rows.append({
            "reference": name, "n_years_weekly": len(pw), "n_years_monthly": len(pm),
            "mean_peak_week": mean_wk, "sigma_peak_week": sigma_wk,
            "mean_peak_month": mean_mo, "sigma_peak_month": sigma_mo,
            "sigma_peak_month_in_weeks": sigma_mo_in_weeks,
        })
        print(f"  {name:25s} σ_wk={sigma_wk:.2f}  σ_mo={sigma_mo:.2f}mo "
              f"(={sigma_mo_in_weeks:.2f}wk)  mean_mo={mean_mo:.2f}")
    out["H_reference_stability"] = rows


# ============================================================================
#  PROBE I — V1.3 MCOD probes vs state-stable references
# ============================================================================

def compute_monthly_delta(probe_monthly: pd.DataFrame,
                            ref_monthly: pd.DataFrame) -> pd.DataFrame:
    pp = peak_month_per_year(probe_monthly).rename(columns={"peak_month": "probe_peak_month"})
    rp = peak_month_per_year(ref_monthly).rename(columns={"peak_month": "ref_peak_month"})
    merged = pp.merge(rp, on="year")
    merged["delta_months"] = merged["probe_peak_month"] - merged["ref_peak_month"]
    merged["delta_weeks"] = merged["delta_months"] * WEEKS_PER_MONTH
    return merged


def probe_I_reference_substitution(out: dict):
    print("\n[I] V1.3 MCOD PROBES vs STATE-STABLE REFERENCES")
    fl_mo = aggregate_weekly_to_monthly(load_trends_state_weekly("florida"))
    ca_mo = aggregate_weekly_to_monthly(load_trends_state_weekly("california"))
    nat_mo = aggregate_weekly_to_monthly(load_trends_national_weekly())  # v1.3 reference

    probe_data = {
        "drowning":   load_mcod_probe_monthly("2_drowning_W65_W74"),
        "heatstroke": load_mcod_probe_monthly("5_heatstroke_X30"),
        "boating":    load_mcod_probe_monthly("3_boating_V90_V94"),
        "sunburn":    load_mcod_probe_monthly("6_sunburn_L55"),
    }

    sub_out = {}
    for probe_name, probe_df in probe_data.items():
        sub_out[probe_name] = {}
        for ref_name, ref_df in [("FL", fl_mo), ("CA", ca_mo), ("national", nat_mo)]:
            d = compute_monthly_delta(probe_df, ref_df)
            if len(d) < 2:
                sub_out[probe_name][ref_name] = {"n": len(d),
                                                  "disposition": "INSUFF"}
                continue
            mean_d, ci_lo, ci_hi = bootstrap_mean_ci(d["delta_weeks"].values)
            sub_out[probe_name][ref_name] = {
                "n": int(len(d)),
                "mean_delta_weeks": mean_d, "ci_lo": ci_lo, "ci_hi": ci_hi,
                "mean_delta_months": float(d["delta_months"].mean()),
                "median_delta_months": float(d["delta_months"].median()),
            }
            print(f"  {probe_name:12s} vs {ref_name:10s} ref: "
                  f"Δ̄={mean_d:+.2f}wk CI=[{ci_lo:+.2f},{ci_hi:+.2f}] n={len(d)}")

    # Critical discrimination test
    print("\n  --- Critical discrimination test (drowning vs heatstroke under each ref) ---")
    crit = {}
    for ref_name in ["FL", "CA", "national"]:
        dwn = sub_out["drowning"][ref_name].get("mean_delta_weeks")
        hsk = sub_out["heatstroke"][ref_name].get("mean_delta_weeks")
        if dwn is None or hsk is None:
            crit[ref_name] = {"discrimination": "INSUFF"}
            continue
        D = dwn - hsk
        i1_pos = (dwn >= 3)
        i3_neg = (abs(hsk) <= 2)
        crit[ref_name] = {
            "drowning_dbar": dwn, "heatstroke_dbar": hsk,
            "D_drowning_minus_heatstroke": D,
            "I1_positive_supported": i1_pos,
            "I3_neg_ctrl_passed": i3_neg,
            "discrimination_pass": D >= 2,
        }
        print(f"  ref={ref_name:10s}: drown={dwn:+.2f}  heat={hsk:+.2f}  "
              f"D={D:+.2f}  pos_gate={i1_pos}  neg_gate={i3_neg}  D≥2={D>=2}")
    sub_out["_critical_discrimination"] = crit

    # Hypothesis disposition
    D_fl = crit.get("FL", {}).get("D_drowning_minus_heatstroke")
    D_ca = crit.get("CA", {}).get("D_drowning_minus_heatstroke")
    print(f"\n  v1.4 reference-stability hypothesis:")
    print(f"    D_FL = {D_fl:+.2f}  D_CA = {D_ca:+.2f}  (need both ≥ 2 for CONFIRMED)")
    if D_fl is not None and D_ca is not None:
        if D_fl >= 2 and D_ca >= 2:
            hyp = "V1.4_HYPOTHESIS_CONFIRMED"
        elif abs(D_fl) < 2 and abs(D_ca) < 2:
            hyp = "V1.4_HYPOTHESIS_REFUTED"
        else:
            hyp = "V1.4_HYPOTHESIS_PARTIAL"
    else:
        hyp = "INSUFF"
    print(f"    Disposition: {hyp}")
    sub_out["_v14_hypothesis_disposition"] = hyp

    out["I_reference_substitution"] = sub_out


# ============================================================================
#  PROBE J — NZ anomaly investigation
# ============================================================================

def probe_J_nz_anomaly(out: dict):
    print("\n[J] NZ ANOMALY INVESTIGATION (v1.2 found Δ̄ = -5.75 wk, REFUTED)")
    nz_shark = load_nz_gsaf_weekly()
    nz_trends = load_nz_trends_weekly()
    print(f"  NZ shark weekly rows: {len(nz_shark)}  total attacks: {nz_shark['value'].sum()}")
    print(f"  NZ Trends weekly rows: {len(nz_trends)}")

    # Per-year peak weeks
    # NZ is SH so the season is split across calendar years
    # For simplicity, use ISO weeks 44-52 + 1-16 (v1.2 SH focal window)
    SH_WEEKS = set(range(44, 54)) | set(range(1, 17))

    nz_shark_yearly = []
    for season_yr in range(2010, 2025):
        if season_yr == 2020:
            continue
        # Season spans (yr-1, weeks >= 44) + (yr, weeks < 17)
        s_part1 = nz_shark[(nz_shark["iso_year"] == season_yr - 1) &
                            (nz_shark["iso_week"] >= 44)]
        s_part2 = nz_shark[(nz_shark["iso_year"] == season_yr) &
                            (nz_shark["iso_week"] < 17)]
        season = pd.concat([s_part1, s_part2], ignore_index=True)
        if season["value"].sum() == 0:
            continue
        # Find peak week in this season
        season["_order"] = season["iso_week"].apply(
            lambda w: (w - 44) if w >= 44 else (w + 9))
        max_v = season["value"].max()
        peak_rows = season[season["value"] == max_v].sort_values("_order")
        peak = peak_rows.iloc[0]
        nz_shark_yearly.append({"season_yr": season_yr,
                                 "peak_week": int(peak["iso_week"]),
                                 "peak_order": int(peak["_order"]),
                                 "attacks_in_season": int(season["value"].sum())})

    # Similar for Trends
    nz_trends_yearly = []
    for season_yr in range(2010, 2025):
        if season_yr == 2020:
            continue
        t_part1 = nz_trends[(nz_trends["iso_year"] == season_yr - 1) &
                              (nz_trends["iso_week"] >= 44)]
        t_part2 = nz_trends[(nz_trends["iso_year"] == season_yr) &
                              (nz_trends["iso_week"] < 17)]
        season = pd.concat([t_part1, t_part2], ignore_index=True)
        if len(season) < 5:
            continue
        season["_order"] = season["iso_week"].apply(
            lambda w: (w - 44) if w >= 44 else (w + 9))
        season = season.sort_values("_order")
        season["smoothed"] = season["value"].rolling(3, center=True, min_periods=1).mean()
        mx = season["smoothed"].max()
        cands = season[season["smoothed"] >= (mx - 0.5)].sort_values("_order")
        peak = cands.iloc[0]
        nz_trends_yearly.append({"season_yr": season_yr,
                                  "peak_week": int(peak["iso_week"]),
                                  "peak_order": int(peak["_order"])})

    print(f"\n  Per-season NZ shark peak weeks (SH focal):")
    for r in nz_shark_yearly:
        print(f"    season {r['season_yr']}: peak_wk={r['peak_week']:>2} "
              f"order={r['peak_order']:>2}  attacks_in_season={r['attacks_in_season']}")
    print(f"\n  Per-season NZ Trends peak weeks (SH focal):")
    for r in nz_trends_yearly:
        print(f"    season {r['season_yr']}: peak_wk={r['peak_week']:>2} "
              f"order={r['peak_order']:>2}")

    # Cluster analysis: where do shark peaks cluster within the SH summer envelope?
    if nz_shark_yearly:
        orders = [r["peak_order"] for r in nz_shark_yearly]
        early = sum(1 for o in orders if o <= 8)   # weeks 44-52 = early SH summer
        mid = sum(1 for o in orders if 8 < o <= 17)  # weeks 1-8 = mid SH summer
        late = sum(1 for o in orders if o > 17)     # weeks 9-16 = late SH summer
        print(f"\n  NZ shark peak distribution in SH summer envelope:")
        print(f"    early (Nov-Dec, orders 0-8):  {early}/{len(orders)}")
        print(f"    mid   (Jan-mid Feb, 9-17):    {mid}/{len(orders)}")
        print(f"    late  (mid Feb-Apr, 18+):      {late}/{len(orders)}")

    out["J_nz_anomaly"] = {
        "shark_per_season": nz_shark_yearly,
        "trends_per_season": nz_trends_yearly,
        "n_seasons_with_data": len(nz_shark_yearly),
        "interpretation_note": "Descriptive only per v1.5 §2C — n=4 too small for "
                                "inferential ecology vs artifact conclusion",
    }


# ============================================================================
#  Main
# ============================================================================

def main():
    print("=" * 80)
    print("v1.5 DIG — directly test v1.4 reference-stability hypothesis")
    print("Per PRE_REG_v1.5_redline.md §2A (H), §2B (I), §2C (J)")
    print("=" * 80)

    results = {"schema_version": "v1.5.0",
                "ran_at": datetime.now().isoformat()}

    probe_H_reference_stability(results)
    probe_I_reference_substitution(results)
    probe_J_nz_anomaly(results)

    out_path = RESULTS / "v1_5_dig_results.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"\n[OUT] {out_path}")

    print("\n" + "=" * 80)
    print("v1.5 HEADLINE")
    print("=" * 80)
    print(f"  v1.4 hypothesis disposition: "
          f"{results['I_reference_substitution'].get('_v14_hypothesis_disposition', '?')}")


if __name__ == "__main__":
    main()
