"""Stage 5: robustness analyses per PRE_REG v1.0 §6.1, §6.2, §6.3 (+ v1.1 notes).

§6.1 source-swap: GSAF (primary per v1.1) ↔ ISAF (deferred — note in output)
§6.2 within-stratum: Pearson r(trends, attack_count) stratified by NOAA temp bins
§6.3 COVID sensitivity: re-run §5 with 2020 included, compare

Inputs:
  - results/peak_phase.csv
  - data/clean/trends_weekly.parquet
  - data/clean/sharks_gsaf_weekly.parquet
  - data/clean/noaa_weekly.parquet
Output:
  - results/robustness.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(r"D:/Sharks Ice Cream")
CLEAN = PROJECT_ROOT / "data" / "clean"
RESULTS = PROJECT_ROOT / "results"

# Pre-reg §6.2 temperature bins: 5°F bands
TEMP_BIN_WIDTH_F = 5.0


def section_6_1_source_swap() -> dict:
    """GSAF/ISAF concordance on per-year peak-week ID. ISAF deferred per v1.1 — return deferred marker."""
    print("\n[§6.1 source-swap]")
    peak_phase = pd.read_csv(RESULTS / "peak_phase.csv")
    sources_present = sorted(peak_phase["shark_source"].unique())
    print(f"  Sources in peak_phase.csv: {sources_present}")
    if "isaf" not in sources_present:
        return {
            "status": "deferred",
            "reason": ("ISAF data is gated behind formal Data Request approval per "
                        "v1.1 redline Change 1. GSAF-only results stand as primary. "
                        "On ISAF access, re-run pipeline and append concordance table here."),
            "sources_available": sources_present,
        }
    # If both available: compute peak-week agreement
    # (placeholder for when ISAF data lands)
    pivot = peak_phase.pivot_table(index=["region", "year"], columns="shark_source",
                                       values="shark_peak_week", aggfunc="first")
    if "gsaf" in pivot.columns and "isaf" in pivot.columns:
        both = pivot.dropna(subset=["gsaf", "isaf"])
        if len(both) == 0:
            return {"status": "no_overlap"}
        # Exact agreement
        agree_exact = float((both["gsaf"] == both["isaf"]).mean())
        # Within-1-week agreement
        agree_pm1 = float(((both["gsaf"] - both["isaf"]).abs() <= 1).mean())
        # Cohen's κ — coerce peak weeks to categorical
        from sklearn.metrics import cohen_kappa_score
        kappa = float(cohen_kappa_score(both["gsaf"].astype(int),
                                            both["isaf"].astype(int)))
        return {
            "status": "computed", "n_pairs": int(len(both)),
            "agreement_exact": agree_exact,
            "agreement_within_1_week": agree_pm1,
            "cohen_kappa": kappa,
        }
    return {"status": "incomplete_data"}


def section_6_2_within_stratum() -> dict:
    """Pearson r(trends, attack_count) per region, stratified into NOAA temp bins."""
    print("\n[§6.2 within-stratum correlation by temperature]")
    trends = pd.read_parquet(CLEAN / "trends_weekly.parquet")
    sharks = pd.read_parquet(CLEAN / "sharks_gsaf_weekly.parquet")
    noaa = pd.read_parquet(CLEAN / "noaa_weekly.parquet")

    # Region intersection: trends ∩ sharks ∩ noaa (state-level)
    state_regions = sorted(set(trends["region"].unique())
                              & set(sharks["region"].unique())
                              & set(noaa["region"].unique()))
    print(f"  Regions with all three sources: {state_regions}")

    out = {"unconditional": {}, "within_stratum": {}}
    for region in state_regions:
        # Merge on (iso_year, iso_week)
        t = trends[trends["region"] == region][["iso_year", "iso_week", "value"]].rename(
            columns={"value": "trends"})
        s = sharks[sharks["region"] == region][["iso_year", "iso_week", "attack_count"]]
        n = noaa[noaa["region"] == region][["iso_year", "iso_week", "tavg_f"]]
        merged = t.merge(s, on=["iso_year", "iso_week"], how="inner")
        merged = merged.merge(n, on=["iso_year", "iso_week"], how="inner")
        merged = merged.dropna(subset=["trends", "attack_count", "tavg_f"])
        if len(merged) < 30:
            print(f"  SKIP {region}: only {len(merged)} weeks with all three sources")
            continue
        # Unconditional
        r_uncond, p_uncond = stats.pearsonr(merged["trends"], merged["attack_count"])
        out["unconditional"][region] = {
            "r": float(r_uncond), "p": float(p_uncond), "n": int(len(merged)),
        }
        # Within-stratum: 5°F bins
        merged["temp_bin"] = (merged["tavg_f"] // TEMP_BIN_WIDTH_F * TEMP_BIN_WIDTH_F)
        within = []
        for bin_lo, bin_grp in merged.groupby("temp_bin"):
            if len(bin_grp) < 10:
                continue
            r_within, p_within = stats.pearsonr(bin_grp["trends"], bin_grp["attack_count"])
            within.append({"bin_low_f": float(bin_lo), "n": int(len(bin_grp)),
                            "r": float(r_within), "p": float(p_within)})
        out["within_stratum"][region] = within
        # Sample-weighted mean within-stratum r
        if within:
            total_n = sum(w["n"] for w in within)
            mean_r_within = sum(w["r"] * w["n"] for w in within) / total_n
            out["within_stratum"][region + "_summary"] = {
                "uncond_r": float(r_uncond),
                "mean_within_r_weighted": float(mean_r_within),
                "delta_uncond_minus_within": float(r_uncond - mean_r_within),
                "n_bins_with_data": len(within),
            }
            print(f"  {region}: uncond_r={r_uncond:.3f}  within_r_mean={mean_r_within:.3f}  "
                  f"Δ={r_uncond - mean_r_within:+.3f}")
    return out


def section_6_3_covid_sensitivity() -> dict:
    """Re-run §5 with 2020 included. Compare to primary."""
    print("\n[§6.3 COVID sensitivity — re-run with 2020 included]")
    # Re-import locally to avoid circular issues
    sys.path.insert(0, str(PROJECT_ROOT / "src"))
    from peak_phase import (identify_peak_week, compute_phase_offsets,
                              assign_season_year)

    trends = pd.read_parquet(CLEAN / "trends_weekly.parquet")
    sharks = pd.read_parquet(CLEAN / "sharks_gsaf_weekly.parquet")
    # NO 2020 exclusion this time
    trends["season_year"] = assign_season_year(trends)
    sharks["season_year"] = assign_season_year(sharks)
    trends_peaks = identify_peak_week(trends, value_col="value")
    shark_peaks = identify_peak_week(sharks, value_col="attack_count", min_raw_count=1)
    offsets = compute_phase_offsets(trends_peaks, shark_peaks, "gsaf")
    qualifying = offsets[offsets["both_qualify"]]
    out = {}
    for region, grp in qualifying.groupby("region"):
        deltas = grp["delta_weeks"].astype(float).values
        if len(deltas) == 0:
            continue
        out[region] = {
            "n_seasons_incl_2020": int(len(deltas)),
            "mean_delta_weeks_incl_2020": float(deltas.mean()),
            "frac_positive_incl_2020": float((deltas > 0).mean()),
        }
    # 2020-season row per region (season_year == 2020 for both NH and SH-anchored-on-Jan-2020)
    for region, grp in qualifying[qualifying["season_year"] == 2020].groupby("region"):
        if region in out:
            out[region]["delta_2020_only"] = float(grp["delta_weeks"].iloc[0])
    return out


def main():
    print("=" * 80)
    print("STAGE 5: robustness analyses per PRE_REG v1.0 §6 + v1.1")
    print("=" * 80)

    results = {
        "section_6_1_source_swap": section_6_1_source_swap(),
        "section_6_2_within_stratum_correlation": section_6_2_within_stratum(),
        "section_6_3_covid_sensitivity": section_6_3_covid_sensitivity(),
    }

    out_path = RESULTS / "robustness.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
