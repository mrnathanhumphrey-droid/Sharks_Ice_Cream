"""Stage 3 of pipeline: peak-week identification + phase-offset calculation.

Implements PRE_REG v1.0 §5.1 (peak ID rule) and §5.2 (phase offset Δ_y).

Input contracts (from clean_data.py):
  - data/clean/trends_weekly.parquet: cols = [iso_year, iso_week, region, value]
        where region ∈ {florida, north_carolina, south_carolina, georgia,
        california, texas, alaska, el_paso_dma, anchorage_dma}
        value is Google Trends 0-100 weekly interest
  - data/clean/sharks_isaf_weekly.parquet: cols = [iso_year, iso_week, region, attack_count]
        region uses same names where overlap with trends; attack_count is integer
  - data/clean/sharks_gsaf_weekly.parquet: same shape as ISAF

Output:
  - results/peak_phase.csv: per (region, source, year): peak_week_trends,
        peak_week_sharks, delta, qualifying (bool — passed min-N threshold)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(r"D:/Sharks Ice Cream")
CLEAN = PROJECT_ROOT / "data" / "clean"
RESULTS = PROJECT_ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

# Pre-reg §5.1 — NH focal season weeks (v1.0)
NH_FOCAL_WEEKS = set(range(18, 41))   # weeks 18-40 inclusive (May-early Oct)
# Per v1.2 Change 6 — SH focal season weeks (wraparound year boundary)
SH_FOCAL_WEEKS = set(range(44, 54)) | set(range(1, 17))  # weeks 44-53, 1-16

SMOOTHING_WINDOW = 3   # 3-week centered rolling mean
TIE_TRENDS_TOL = 0.5   # ±0.5 units on Trends scale → take EARLIER week

# Per v1.2 Change 6: Southern-hemisphere regions
SOUTHERN_HEMISPHERE_REGIONS = {
    "au_new_south_wales", "au_western_australia", "au_queensland",
    "au_south_australia", "au_victoria", "au_tasmania", "au_northern_territory",
    "za_western_cape", "za_eastern_cape", "za_kwazulu_natal",
    "nz",
}


def region_hemisphere(region: str) -> str:
    return "SH" if region in SOUTHERN_HEMISPHERE_REGIONS else "NH"


def assign_season_year(df: pd.DataFrame, region_col: str = "region",
                        year_col: str = "iso_year", week_col: str = "iso_week"
                        ) -> pd.Series:
    """Return season_year per row.

    NH: season_year = iso_year (calendar year contains NH summer).
    SH: SH summer ~Dec-Feb spans calendar boundary. Anchor season on the YEAR
        of January (when SH summer is centered). So:
          - iso_week >= 27 (Jul-Dec): season_year = iso_year + 1
          - iso_week  < 27 (Jan-Jun): season_year = iso_year
        This puts iso (year=Y, weeks 48..52) and iso (year=Y+1, weeks 1..12)
        both into season_year = Y+1.
    """
    sh_mask = df[region_col].isin(SOUTHERN_HEMISPHERE_REGIONS)
    base = df[year_col].astype(int).copy()
    sh_shift = (df[week_col].astype(int) >= 27).astype(int)
    return (base + sh_mask.astype(int) * sh_shift).astype(int)


def focal_weeks_for_region(region: str) -> set:
    return SH_FOCAL_WEEKS if region in SOUTHERN_HEMISPHERE_REGIONS else NH_FOCAL_WEEKS


def identify_peak_week(weekly_df: pd.DataFrame, value_col: str = "value",
                         year_col: str = "season_year", week_col: str = "iso_week",
                         min_raw_count: float = None) -> pd.DataFrame:
    """Per PRE_REG §5.1 (NH) + v1.2 Change 6 (SH). Returns one row per
    (region, season_year) with peak_week.

    Requires 'season_year' column on input (use assign_season_year before calling).

    1. Restrict to region's hemisphere-appropriate focal season weeks.
    2. Per (region, season_year), apply 3-week centered rolling mean across
       the union of {prior calendar year tail, current calendar year} for SH
       so smoothing handles the year-boundary correctly. For NH, smooth within
       calendar year (same as v1.0).
    3. Find smoothed argmax week.
    4. Tie rule: ±0.5 units (or exact equality for ints) → earliest week.
       SH tie-breaks use "earliest in season" ordering: weeks 44..53 come BEFORE
       weeks 1..16 (chronologically within SH summer).
    5. min_raw_count: peak week must have raw_count ≥ this (sharks rule).
    """
    out_rows = []
    for (region, season_yr), grp in weekly_df.groupby(["region", year_col]):
        hemi = region_hemisphere(region)
        focal_set = focal_weeks_for_region(region)
        # Define within-season ordering: NH = iso_week directly; SH = chronological
        # with weeks 44-53 mapped to 0-9 and weeks 1-16 mapped to 10-25
        grp = grp.copy()
        if hemi == "SH":
            grp["_season_order"] = grp["iso_week"].apply(
                lambda w: (w - 44) if w >= 44 else (w + 9))
            grp = grp.sort_values("_season_order")
        else:
            grp = grp.sort_values(week_col)
        grp["smoothed"] = (grp[value_col].astype(float)
                              .rolling(SMOOTHING_WINDOW, center=True, min_periods=1).mean())
        focal = grp[grp[week_col].isin(focal_set)]
        if len(focal) == 0:
            out_rows.append({"region": region, "season_year": int(season_yr),
                              "peak_week": None, "peak_smoothed": None,
                              "peak_raw": None, "qualifying": False,
                              "reason": "no_focal_data", "hemisphere": hemi})
            continue
        smoothed_max = focal["smoothed"].max()
        if pd.isna(smoothed_max):
            out_rows.append({"region": region, "season_year": int(season_yr),
                              "peak_week": None, "peak_smoothed": None,
                              "peak_raw": None, "qualifying": False,
                              "reason": "all_nan", "hemisphere": hemi})
            continue
        if pd.api.types.is_integer_dtype(focal[value_col]):
            mask = focal["smoothed"] == smoothed_max
        else:
            mask = focal["smoothed"] >= (smoothed_max - TIE_TRENDS_TOL)
        candidates = focal[mask].copy()
        # Earliest-in-season tie-break
        if hemi == "SH":
            candidates = candidates.sort_values("_season_order")
        else:
            candidates = candidates.sort_values(week_col)
        peak_row = candidates.iloc[0]
        peak_week = int(peak_row[week_col])
        peak_raw = float(peak_row[value_col])
        qualifying = True
        reason = "ok"
        if min_raw_count is not None and peak_raw < min_raw_count:
            qualifying = False
            reason = f"raw_below_threshold({peak_raw}<{min_raw_count})"
        out_rows.append({
            "region": region, "season_year": int(season_yr),
            "peak_week": peak_week, "peak_smoothed": float(smoothed_max),
            "peak_raw": peak_raw, "qualifying": qualifying, "reason": reason,
            "hemisphere": hemi,
        })
    return pd.DataFrame(out_rows)


def _week_to_season_order(week: int, hemisphere: str) -> int:
    """Chronological-within-season ordering. NH: returns iso_week directly.
    SH: weeks 44..53 → 0..9, weeks 1..16 → 10..25 (Dec/Jan/Feb continuous)."""
    if hemisphere == "NH":
        return int(week)
    if week >= 44:
        return int(week - 44)
    return int(week + 9)  # 1→10, 2→11, ..., 16→25


def compute_phase_offsets(trends_peaks: pd.DataFrame,
                            shark_peaks: pd.DataFrame,
                            shark_source: str = "gsaf") -> pd.DataFrame:
    """Pre-reg §5.2 (NH) + v1.2 Change 6 (SH):
    Δ_y = (shark_peak_season_order) - (trends_peak_season_order) per region per
    season_year. Δ is expressed in weeks, chronologically within the focal season.
    For NH this reduces to shark_peak_week - trends_peak_week (same as v1.0).
    For SH, season_order maps Dec/Jan/Feb to a continuous 0-25 axis so wraparound
    doesn't produce nonsensical Δ values.
    """
    t = trends_peaks.rename(columns={
        "peak_week": "trends_peak_week",
        "qualifying": "trends_qualifying",
        "peak_smoothed": "trends_peak_smoothed",
        "peak_raw": "trends_peak_raw",
        "reason": "trends_reason",
        "hemisphere": "trends_hemisphere",
    })
    s = shark_peaks.rename(columns={
        "peak_week": "shark_peak_week",
        "qualifying": "shark_qualifying",
        "peak_smoothed": "shark_peak_smoothed",
        "peak_raw": "shark_peak_raw",
        "reason": "shark_reason",
        "hemisphere": "shark_hemisphere",
    })
    merged = t.merge(s, on=["region", "season_year"], how="inner")
    merged["shark_source"] = shark_source
    # Hemisphere is identical from both sides (same region); take from trends side
    merged["hemisphere"] = merged["trends_hemisphere"]
    # Compute season-order Δ (chronologically meaningful for both NH and SH)
    merged["trends_season_order"] = merged.apply(
        lambda r: _week_to_season_order(r["trends_peak_week"], r["hemisphere"])
                  if pd.notna(r["trends_peak_week"]) else np.nan, axis=1)
    merged["shark_season_order"] = merged.apply(
        lambda r: _week_to_season_order(r["shark_peak_week"], r["hemisphere"])
                  if pd.notna(r["shark_peak_week"]) else np.nan, axis=1)
    merged["delta_weeks"] = merged["shark_season_order"] - merged["trends_season_order"]
    merged["both_qualify"] = merged["trends_qualifying"] & merged["shark_qualifying"]
    return merged


def main():
    print("=" * 80)
    print("STAGE 3: peak-phase analysis per PRE_REG v1.0 §5.1-5.2")
    print("=" * 80)

    # Load cleaned weekly frames (GSAF is primary per v1.1 redline)
    trends = pd.read_parquet(CLEAN / "trends_weekly.parquet")
    gsaf = pd.read_parquet(CLEAN / "sharks_gsaf_weekly.parquet")
    isaf_path = CLEAN / "sharks_isaf_weekly.parquet"

    print(f"  Trends weekly rows: {len(trends)}")
    print(f"  GSAF weekly rows (primary per v1.1): {len(gsaf)}")
    print(f"  Trends regions: {sorted(trends['region'].unique())}")
    print(f"  GSAF regions: {sorted(gsaf['region'].unique())}")

    # Per pre-reg §6.3, exclude 2020 from primary
    trends_primary = trends[trends["iso_year"] != 2020].copy()
    gsaf_primary = gsaf[gsaf["iso_year"] != 2020].copy()
    print(f"  After 2020 exclusion: trends {len(trends_primary)}, gsaf {len(gsaf_primary)}")

    # Assign season_year per region hemisphere (v1.2 Change 6)
    trends_primary["season_year"] = assign_season_year(trends_primary)
    gsaf_primary["season_year"] = assign_season_year(gsaf_primary)

    # Trends peaks (no min_raw_count since 0-100 scale)
    trends_peaks = identify_peak_week(trends_primary, value_col="value")
    print(f"\n  Trends peaks identified: {len(trends_peaks)} (region × season_year)")
    print(f"    Qualifying: {trends_peaks['qualifying'].sum()}")

    # GSAF shark peaks (min_raw_count=1 per §5.1)
    gsaf_peaks = identify_peak_week(gsaf_primary, value_col="attack_count",
                                       min_raw_count=1)
    print(f"  GSAF shark peaks: {len(gsaf_peaks)} (region × season_year)")
    print(f"    Qualifying: {gsaf_peaks['qualifying'].sum()}")

    # Phase offsets — GSAF primary
    gsaf_offsets = compute_phase_offsets(trends_peaks, gsaf_peaks, "gsaf")
    print(f"\n  GSAF phase offsets: {len(gsaf_offsets)} pairings, "
          f"both-qualify: {gsaf_offsets['both_qualify'].sum()}")

    all_offsets = [gsaf_offsets]
    # ISAF if/when it lands (deferred per v1.1)
    if isaf_path.exists():
        isaf = pd.read_parquet(isaf_path)
        isaf_primary = isaf[isaf["iso_year"] != 2020].copy()
        isaf_primary["season_year"] = assign_season_year(isaf_primary)
        isaf_peaks = identify_peak_week(isaf_primary, value_col="attack_count",
                                           min_raw_count=1)
        isaf_offsets = compute_phase_offsets(trends_peaks, isaf_peaks, "isaf")
        all_offsets.append(isaf_offsets)
        print(f"  ISAF phase offsets: {len(isaf_offsets)} pairings, "
              f"both-qualify: {isaf_offsets['both_qualify'].sum()}")
    else:
        print(f"  ISAF deferred per v1.1 redline (no isaf parquet); GSAF-only output")

    combined = pd.concat(all_offsets, ignore_index=True)
    combined.to_csv(RESULTS / "peak_phase.csv", index=False)
    print(f"\n  Wrote {RESULTS / 'peak_phase.csv'}")

    # Sanity preview per pre-reg §5.4 dispositions (informational only — bootstrap.py owns verdict)
    print("\n=== Preview by region (GSAF, qualifying years) ===")
    gsaf_q = gsaf_offsets[gsaf_offsets["both_qualify"]]
    if len(gsaf_q) > 0:
        summ = (gsaf_q.groupby(["hemisphere", "region"])["delta_weeks"]
                 .agg(["count", "mean", "median", "std"]).round(2))
        frac_pos = (gsaf_q.groupby(["hemisphere", "region"])["delta_weeks"]
                      .apply(lambda x: (x > 0).mean()).round(3))
        summ["frac_positive"] = frac_pos
        print(summ.to_string())
    else:
        print("  No qualifying region × season_year pairs yet.")


if __name__ == "__main__":
    main()
