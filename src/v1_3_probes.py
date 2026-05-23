"""v1.3 probe analysis — end-to-end pipeline for Probes 2-3, 5-8.

Implements PRE_REG_v1.3_redline.md Changes 8-15 in one self-contained script.

Inputs (from data/raw/, pulled by pull_probes.py):
  - nchs_mcod/mort{YYYY}us.zip — Probes 2 (W65-W74), 3 (V90-V94), 5 (X30), 6 (L55)
  - fluview/{nat,hhs4}.json — Probe 7 ILINet
  - trends_ski/{us_national,colorado,utah}.csv — Probe 8
  - wiki_pageviews/{Ice_cream,Ice_cream_cone}.json — Trends-source robustness
  - trends/*.csv — existing v1.0-v1.2 ice cream Trends (reference series)

Outputs:
  - data/clean/probes_series.parquet — assembled probe + reference time series
  - results/v1_3_probe_peaks.csv — per-probe per-year peak month/week
  - results/v1_3_probe_deltas.csv — per-probe per-year Δ vs ice cream
  - results/v1_3_dispositions.json — per-probe disposition + METHOD_VALIDATED
  - results/v1_3_report.md — markdown summary

Per v1.3 Change 13: NCHS MCOD is monthly resolution (PUF). Δ in months is
multiplied by 4.33 for comparison with the pre-registered weekly gates.
Per walk_back Entry 11: per-state MCOD analysis unavailable (PUF suppression).
National-pooled is the only MCOD scope.
"""
from __future__ import annotations

import io
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

# zipfile-deflate64 patches stdlib zipfile to handle compress_type=9 (Deflate64).
# NCHS MCOD files use Deflate64 for 2020+ years; stdlib alone fails on those.
import zipfile_deflate64 as zipfile

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(r"D:/Sharks Ice Cream")
RAW = PROJECT_ROOT / "data" / "raw"
CLEAN = PROJECT_ROOT / "data" / "clean"
RESULTS = PROJECT_ROOT / "results"
CLEAN.mkdir(parents=True, exist_ok=True)
RESULTS.mkdir(parents=True, exist_ok=True)

# ---------------- MCOD parsing config ----------------
# Per empirical inspection 2026-05-23: 491-char fixed-width records
# Year of death: cols 102-105 (0-idx 101-104)
# Month of death: cols 65-66 (0-idx 64-65)
# ICD-10 underlying cause: cols 146-149 (0-idx 145-148)
MCOD_YEAR_SLICE = slice(101, 105)
MCOD_MONTH_SLICE = slice(64, 66)
MCOD_ICD_SLICE = slice(145, 149)

# Probe → ICD-10 prefix list (3-char categories)
PROBE_CAUSE_GROUPS = {
    "2_drowning_W65_W74": [f"W{n}" for n in range(65, 75)],  # W65..W74
    "3_boating_V90_V94":  [f"V{n}" for n in range(90, 95)],  # V90..V94
    "5_heatstroke_X30":   ["X30"],
    "6_sunburn_L55":      ["L55"],
}

# Pre-reg §5.1 focal windows
NH_FOCAL_WEEKS = set(range(18, 41))               # weeks 18-40
WINTER_FOCAL_WEEKS = set(range(44, 54)) | set(range(1, 17))  # winter peak window
NH_FOCAL_MONTHS = set(range(5, 11))               # May-Oct (matches weeks 18-40)
WINTER_FOCAL_MONTHS = {11, 12, 1, 2, 3, 4}        # Nov-Apr

# Bootstrap
BOOT_N = 10_000
SEED = 2026

# Pre-reg locked predictions (Change 8 table) — (pre_reg_low, pre_reg_high) in weeks
PROBE_SPECS = {
    "1_shark_florida":         {"class": "positive", "pre_low":   4, "pre_high":   8, "reference": "trends_florida", "resolution": "weekly", "focal": "summer"},
    "2_drowning_W65_W74":      {"class": "positive", "pre_low":   4, "pre_high":   8, "reference": "trends_national", "resolution": "monthly", "focal": "summer"},
    "3_boating_V90_V94":       {"class": "positive", "pre_low":   4, "pre_high":   8, "reference": "trends_national", "resolution": "monthly", "focal": "summer"},
    "4_alligator":             {"class": "positive", "pre_low":   4, "pre_high":   8, "reference": "trends_florida",  "resolution": "weekly",  "focal": "summer", "data_unavailable": True},
    "5_heatstroke_X30":        {"class": "negative", "pre_low":  -2, "pre_high":   2, "reference": "trends_national", "resolution": "monthly", "focal": "summer"},
    "6_sunburn_L55":           {"class": "negative", "pre_low":  -2, "pre_high":   2, "reference": "trends_national", "resolution": "monthly", "focal": "summer"},
    "7_influenza_ILI":         {"class": "antiphase","pre_low": -30, "pre_high": -20, "reference": "trends_national", "resolution": "weekly",  "focal": "winter"},
    "8_ski_trends":            {"class": "antiphase","pre_low": -30, "pre_high": -20, "reference": "trends_national", "resolution": "weekly",  "focal": "winter"},
}

WEEKS_PER_MONTH = 4.33


# ============================================================================
#  PARSERS
# ============================================================================

def parse_mcod_year(zip_path: Path) -> pd.DataFrame:
    """Return DataFrame [year, month, icd3, n] for one MCOD year file."""
    inner_name = None
    with zipfile.ZipFile(zip_path) as z:
        for nm in z.namelist():
            if "MORT" in nm.upper():
                inner_name = nm
                break
        if inner_name is None:
            raise RuntimeError(f"No MORT file inside {zip_path}")
        with z.open(inner_name) as f:
            counts = {}
            for raw_line in f:
                line = raw_line.decode("latin-1")
                if len(line) < 150:
                    continue
                try:
                    yr = int(line[MCOD_YEAR_SLICE])
                    mo = int(line[MCOD_MONTH_SLICE])
                except ValueError:
                    continue
                icd3 = line[MCOD_ICD_SLICE][:3].strip()
                if not icd3:
                    continue
                key = (yr, mo, icd3)
                counts[key] = counts.get(key, 0) + 1
    rows = [{"year": k[0], "month": k[1], "icd3": k[2], "n": v}
            for k, v in counts.items()]
    return pd.DataFrame(rows)


def build_probe_monthly_series(years: list = None) -> pd.DataFrame:
    """Parse all MCOD years, return [year, month, probe_id, n] for MCOD-based probes."""
    if years is None:
        years = list(range(2010, 2024))
    print(f"\n[MCOD-PARSE] Parsing {len(years)} years of NCHS MCOD ...")
    all_rows = []
    for yr in years:
        zip_path = RAW / "nchs_mcod" / f"mort{yr}us.zip"
        if not zip_path.exists():
            print(f"  SKIP {yr} (no zip)")
            continue
        print(f"  parsing {yr} ...")
        df = parse_mcod_year(zip_path)
        all_rows.append(df)
    if not all_rows:
        return pd.DataFrame(columns=["year", "month", "probe_id", "n"])
    counts = pd.concat(all_rows, ignore_index=True)
    # Map ICD3 → probe_id
    probe_rows = []
    for probe_id, prefixes in PROBE_CAUSE_GROUPS.items():
        mask = counts["icd3"].isin(prefixes)
        grp = (counts[mask].groupby(["year", "month"])["n"].sum().reset_index())
        grp["probe_id"] = probe_id
        probe_rows.append(grp)
    out = pd.concat(probe_rows, ignore_index=True)
    out = out[["year", "month", "probe_id", "n"]]
    print(f"  MCOD probe rows assembled: {len(out)} "
          f"(probes={out['probe_id'].nunique()}, years={out['year'].nunique()})")
    return out


def parse_fluview(json_path: Path) -> pd.DataFrame:
    """Parse Delphi Epidata FluView JSON. Returns [iso_year, iso_week, value]."""
    j = json.loads(json_path.read_text(encoding="utf-8"))
    rows = []
    for rec in j.get("epidata", []):
        ew = rec.get("epiweek")  # YYYYWW
        if ew is None:
            continue
        iso_year = ew // 100
        iso_week = ew % 100
        val = rec.get("wili") or rec.get("ili")
        if val is None:
            continue
        rows.append({"iso_year": iso_year, "iso_week": iso_week, "value": float(val)})
    return pd.DataFrame(rows)


def parse_wikipedia(json_path: Path) -> pd.DataFrame:
    """Parse Wikimedia pageviews JSON, aggregate to weekly. Returns [iso_year, iso_week, value]."""
    j = json.loads(json_path.read_text(encoding="utf-8"))
    rows = []
    for item in j.get("items", []):
        ts = item.get("timestamp")  # YYYYMMDDHH
        if ts is None:
            continue
        dt = datetime(int(ts[0:4]), int(ts[4:6]), int(ts[6:8]))
        iso_year, iso_week, _ = dt.isocalendar()
        rows.append({"iso_year": iso_year, "iso_week": iso_week,
                     "value": int(item.get("views", 0))})
    df = pd.DataFrame(rows)
    weekly = df.groupby(["iso_year", "iso_week"])["value"].sum().reset_index()
    return weekly


def parse_ski_trends_csv(csv_path: Path) -> pd.DataFrame:
    """Load ski Trends CSV. Returns [iso_year, iso_week, value]."""
    df = pd.read_csv(csv_path)
    df["date"] = pd.to_datetime(df["date"])
    iso = df["date"].dt.isocalendar()
    df["iso_year"] = iso["year"]
    df["iso_week"] = iso["week"]
    df = df.rename(columns={"ski": "value"})
    return df[["iso_year", "iso_week", "value"]].copy()


def load_icecream_reference(scope: str) -> pd.DataFrame:
    """Build reference 'ice cream' weekly series.

    scope='trends_national': average across all US state Trends (lower-48 + AK)
    scope='trends_florida': use florida.csv directly
    """
    trends_dir = RAW / "trends"
    if scope == "trends_florida":
        df = pd.read_csv(trends_dir / "florida.csv")
        df["date"] = pd.to_datetime(df["date"])
        iso = df["date"].dt.isocalendar()
        df["iso_year"] = iso["year"]
        df["iso_week"] = iso["week"]
        df = df.rename(columns={"ice cream": "value"})
        return df.groupby(["iso_year", "iso_week"])["value"].mean().reset_index()
    elif scope == "trends_national":
        us_states = [
            "florida", "north_carolina", "south_carolina", "georgia", "california",
            "texas", "new_york", "new_jersey", "massachusetts", "alabama",
            "louisiana", "oregon",
        ]
        frames = []
        for state in us_states:
            csv = trends_dir / f"{state}.csv"
            if not csv.exists():
                continue
            df = pd.read_csv(csv)
            df["date"] = pd.to_datetime(df["date"])
            iso = df["date"].dt.isocalendar()
            df["iso_year"] = iso["year"]
            df["iso_week"] = iso["week"]
            df = df.rename(columns={"ice cream": "value"})
            df["state"] = state
            frames.append(df[["iso_year", "iso_week", "value", "state"]])
        all_us = pd.concat(frames, ignore_index=True)
        # National = mean across states per (iso_year, iso_week)
        return all_us.groupby(["iso_year", "iso_week"])["value"].mean().reset_index()
    else:
        raise ValueError(f"Unknown scope {scope}")


# ============================================================================
#  PEAK IDENTIFICATION
# ============================================================================

def peak_week_per_year(weekly_df: pd.DataFrame, focal: str = "summer",
                        smooth: int = 3) -> pd.DataFrame:
    """Per (iso_year), find argmax-smoothed week within focal window.
    Returns [year, peak_week, peak_value].
    """
    focal_set = NH_FOCAL_WEEKS if focal == "summer" else WINTER_FOCAL_WEEKS
    out = []
    if focal == "winter":
        # Build winter-season groups: weeks 44-53 of year Y + weeks 1-16 of year Y+1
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
            sub["smoothed"] = sub["value"].rolling(smooth, center=True, min_periods=1).mean()
            if sub["smoothed"].isna().all():
                continue
            mx = sub["smoothed"].max()
            cands = sub[sub["smoothed"] >= (mx - 0.5)].sort_values("_order")
            top = cands.iloc[0]
            out.append({"year": int(season), "peak_week": int(top["iso_week"]),
                        "peak_value": float(top["value"]),
                        "peak_order": int(top["_order"])})
    else:
        for yr, grp in weekly_df.groupby("iso_year"):
            sub = grp[grp["iso_week"].isin(focal_set)].copy()
            if len(sub) < 5:
                continue
            sub = sub.sort_values("iso_week")
            sub["smoothed"] = sub["value"].rolling(smooth, center=True, min_periods=1).mean()
            if sub["smoothed"].isna().all():
                continue
            mx = sub["smoothed"].max()
            cands = sub[sub["smoothed"] >= (mx - 0.5)].sort_values("iso_week")
            top = cands.iloc[0]
            out.append({"year": int(yr), "peak_week": int(top["iso_week"]),
                        "peak_value": float(top["value"]),
                        "peak_order": int(top["iso_week"])})
    return pd.DataFrame(out)


def peak_month_per_year(monthly_df: pd.DataFrame, focal: str = "summer") -> pd.DataFrame:
    """Per (year), find argmax month within focal-month window. Returns [year, peak_month, peak_value]."""
    focal_set = NH_FOCAL_MONTHS if focal == "summer" else WINTER_FOCAL_MONTHS
    out = []
    for yr, grp in monthly_df.groupby("year"):
        sub = grp[grp["month"].isin(focal_set)].copy()
        if len(sub) == 0:
            continue
        # Ties → earliest month
        mx = sub["n"].max()
        cands = sub[sub["n"] == mx].sort_values("month")
        top = cands.iloc[0]
        out.append({"year": int(yr), "peak_month": int(top["month"]),
                    "peak_value": int(top["n"])})
    return pd.DataFrame(out)


# ============================================================================
#  DELTA + DISPOSITION
# ============================================================================

def aggregate_weekly_to_monthly(weekly_df: pd.DataFrame) -> pd.DataFrame:
    """Convert weekly series to monthly by ISO-week → calendar-month mapping."""
    df = weekly_df.copy()
    # Get the date of the Thursday of each ISO week → that's the canonical month
    def iso_to_month(yr, wk):
        try:
            d = datetime.fromisocalendar(int(yr), int(wk), 4)
            return d.month
        except (ValueError, TypeError):
            return None
    df["month"] = df.apply(lambda r: iso_to_month(r["iso_year"], r["iso_week"]), axis=1)
    df = df.dropna(subset=["month"])
    df = df.rename(columns={"iso_year": "year", "value": "n"})
    monthly = df.groupby(["year", "month"])["n"].sum().reset_index()
    return monthly


def compute_probe_delta(probe_id: str, probe_series: pd.DataFrame,
                          ref_series: pd.DataFrame, spec: dict) -> pd.DataFrame:
    """Compute Δ per year for one probe. Returns [year, delta_weeks, qualifying]."""
    focal = spec["focal"]
    resolution = spec["resolution"]
    if resolution == "weekly":
        probe_peaks = peak_week_per_year(probe_series, focal=focal)
        # Reference (ice cream) always peaks in NH summer for our pairings
        ref_peaks = peak_week_per_year(ref_series, focal="summer")
        merged = probe_peaks.merge(ref_peaks, on="year", suffixes=("_probe", "_ref"))
        # For summer-summer comparison, simple subtraction
        # For winter-summer (anti-phase), use the canonical iso_week subtraction
        # (winter peaks ~5; summer peaks ~30 → Δ = 5 - 30 = -25, matches pre-reg)
        if focal == "winter":
            merged["delta_weeks"] = merged["peak_week_probe"] - merged["peak_week_ref"]
            # If probe-week is high (>=44) and ref-week is low (~30), we want the
            # negative-direction interpretation. iso_week 48 - 30 = +18, which
            # would WRONGLY flip the sign. So we map probe-week into the
            # negative-pre-reg space: if probe peaks at week 48, it means the
            # next-year-summer is 4 weeks away → in week-space relative to NEXT
            # summer (30 + 52 = 82), Δ = 48 - 82 = -34. Equivalently, if probe
            # peaks at week 48, Δ = 48 - 30 - 52 = -34.
            mask_late = merged["peak_week_probe"] >= 44
            merged.loc[mask_late, "delta_weeks"] = (
                merged.loc[mask_late, "peak_week_probe"]
                - merged.loc[mask_late, "peak_week_ref"]
                - 52
            )
        else:
            merged["delta_weeks"] = merged["peak_week_probe"] - merged["peak_week_ref"]
        merged["delta_months"] = merged["delta_weeks"] / WEEKS_PER_MONTH
        merged["probe_id"] = probe_id
        merged["resolution"] = "weekly"
        return merged[["probe_id", "year", "peak_week_probe", "peak_week_ref",
                       "delta_weeks", "delta_months", "resolution"]]
    elif resolution == "monthly":
        # Probe is monthly; aggregate ref (weekly Trends) to monthly
        ref_monthly = aggregate_weekly_to_monthly(ref_series)
        probe_peaks = peak_month_per_year(probe_series, focal=focal)
        ref_peaks = peak_month_per_year(ref_monthly, focal="summer")
        merged = probe_peaks.merge(ref_peaks, on="year", suffixes=("_probe", "_ref"))
        merged["delta_months"] = merged["peak_month_probe"] - merged["peak_month_ref"]
        merged["delta_weeks"] = merged["delta_months"] * WEEKS_PER_MONTH
        merged["probe_id"] = probe_id
        merged["resolution"] = "monthly"
        return merged[["probe_id", "year", "peak_month_probe", "peak_month_ref",
                       "delta_weeks", "delta_months", "resolution"]]
    else:
        raise ValueError(f"Unknown resolution {resolution}")


def bootstrap_mean_ci(values: np.ndarray, b: int = BOOT_N,
                       seed: int = SEED) -> tuple[float, float, float]:
    rng = np.random.default_rng(seed)
    n = len(values)
    if n < 2:
        return float("nan"), float("nan"), float("nan")
    boots = np.array([rng.choice(values, n, replace=True).mean() for _ in range(b)])
    return (float(values.mean()),
            float(np.quantile(boots, 0.025)),
            float(np.quantile(boots, 0.975)))


def evaluate_probe(deltas: np.ndarray, spec: dict) -> dict:
    """Evaluate a probe's deltas against its pre-registered gate."""
    n = len(deltas)
    if n < 2:
        return {"n": n, "disposition": "INSUFFICIENT_DATA"}
    mean_d, ci_lo, ci_hi = bootstrap_mean_ci(deltas)
    median_d = float(np.median(deltas))
    std_d = float(np.std(deltas, ddof=1))
    frac_pos = float((deltas > 0).mean())
    frac_neg = float((deltas < 0).mean())

    cls = spec["class"]
    if cls == "positive":
        # SUPPORTED: mean Δ ≥ 3, CI excludes 0, ≥75% positive years
        if mean_d >= 3.0 and ci_lo > 0 and frac_pos >= 0.75:
            disp = "SUPPORTED"
        elif mean_d < 1.0 or frac_pos < 0.50:
            disp = "REFUTED"
        else:
            disp = "PARTIAL"
    elif cls == "negative":
        # NEG_CTRL_PASSED: |mean Δ| ≤ 2
        disp = "NEG_CTRL_PASSED" if abs(mean_d) <= 2.0 else "NEG_CTRL_FAILED"
    elif cls == "antiphase":
        # ANTI_PHASE_PASSED: mean Δ ≤ -15
        disp = "ANTI_PHASE_PASSED" if mean_d <= -15.0 else "ANTI_PHASE_FAILED"
    else:
        disp = "UNDEFINED"

    return {
        "n": n, "mean_delta_weeks": mean_d, "median_delta_weeks": median_d,
        "std_delta_weeks": std_d, "ci_low_95": ci_lo, "ci_high_95": ci_hi,
        "frac_positive": frac_pos, "frac_negative": frac_neg,
        "disposition": disp,
    }


def compute_method_validated(probe_results: dict) -> dict:
    """v1.3 Change 10: METHOD_VALIDATED iff all 3 class thresholds met."""
    pos_count = sum(1 for pid, r in probe_results.items()
                    if PROBE_SPECS[pid]["class"] == "positive"
                    and r.get("disposition") == "SUPPORTED")
    neg_count = sum(1 for pid, r in probe_results.items()
                    if PROBE_SPECS[pid]["class"] == "negative"
                    and r.get("disposition") == "NEG_CTRL_PASSED")
    anti_count = sum(1 for pid, r in probe_results.items()
                     if PROBE_SPECS[pid]["class"] == "antiphase"
                     and r.get("disposition") == "ANTI_PHASE_PASSED")
    pos_pass = pos_count >= 3      # ≥3 of 4 positive-mechanism probes
    neg_pass = neg_count >= 1      # ≥1 of 2 negative-controls
    anti_pass = anti_count >= 1    # ≥1 of 2 anti-phase
    failures = []
    if not pos_pass:
        failures.append(f"positive-mechanism: {pos_count}/4 SUPPORTED (need ≥3)")
    if not neg_pass:
        failures.append(f"negative-control: {neg_count}/2 PASSED (need ≥1)")
    if not anti_pass:
        failures.append(f"anti-phase: {anti_count}/2 PASSED (need ≥1)")
    if pos_pass and neg_pass and anti_pass:
        verdict = "METHOD_VALIDATED"
    elif sum([pos_pass, neg_pass, anti_pass]) == 2:
        verdict = "METHOD_PARTIAL"
    else:
        verdict = "METHOD_REFUTED"
    return {"verdict": verdict, "pos_count": pos_count, "neg_count": neg_count,
            "anti_count": anti_count, "failures": failures}


# ============================================================================
#  MAIN
# ============================================================================

def main():
    print("=" * 80)
    print("v1.3 PROBE ANALYSIS — Probes 2,3,5,6,7,8 vs ice cream Trends reference")
    print("=" * 80)
    print("Per PRE_REG_v1.3 §10-§16. Probe 1 (shark) carries forward from v1.0-v1.2")
    print("results. Probe 4 (alligator) data unavailable per walk_back Entry 10.\n")

    # 1. Build MCOD-based probe series (Probes 2, 3, 5, 6)
    mcod_path = CLEAN / "probes_monthly_mcod.parquet"
    if mcod_path.exists():
        print(f"[CACHE] Loading cached MCOD probe series from {mcod_path}")
        mcod_monthly = pd.read_parquet(mcod_path)
    else:
        mcod_monthly = build_probe_monthly_series()
        mcod_monthly.to_parquet(mcod_path, index=False)
        print(f"[CACHE] Wrote {mcod_path}")

    # 2. Build FluView weekly (Probe 7) — national pooled
    fluview_nat = parse_fluview(RAW / "fluview" / "nat.json")
    print(f"\n[FLUVIEW] {len(fluview_nat)} weekly rows (national)")

    # 3. Build ski Trends weekly (Probe 8) — national
    ski_nat = parse_ski_trends_csv(RAW / "trends_ski" / "us_national.csv")
    print(f"[SKI] {len(ski_nat)} weekly rows (national)")

    # 4. Build reference 'ice cream' Trends series
    icecream_national = load_icecream_reference("trends_national")
    icecream_florida = load_icecream_reference("trends_florida")
    print(f"[REF] ice cream national: {len(icecream_national)} weeks")
    print(f"[REF] ice cream florida:  {len(icecream_florida)} weeks")

    # 5. Compute Δ per probe per year
    print("\n[DELTA] Computing per-probe per-year Δ ...")
    all_deltas = []
    for probe_id, spec in PROBE_SPECS.items():
        if spec.get("data_unavailable"):
            print(f"  SKIP {probe_id}: data_unavailable per walk_back Entry 10")
            continue
        ref_series = icecream_florida if spec["reference"] == "trends_florida" else icecream_national

        if probe_id == "1_shark_florida":
            # Carry forward v1.0-v1.2 result from results/peak_phase.csv
            print(f"  CARRYFWD {probe_id}: using v1.0-v1.2 peak_phase.csv result")
            existing = pd.read_csv(RESULTS / "peak_phase.csv")
            fl = existing[(existing["region"] == "florida") &
                          (existing["both_qualify"])].copy()
            deltas = fl["delta_weeks"].astype(float).values
            # Stash as a synthetic delta frame
            df = pd.DataFrame({"probe_id": probe_id,
                                "year": fl["season_year"].astype(int).values,
                                "peak_week_probe": fl["shark_peak_week"].values,
                                "peak_week_ref": fl["trends_peak_week"].values,
                                "delta_weeks": deltas,
                                "delta_months": deltas / WEEKS_PER_MONTH,
                                "resolution": "weekly"})
            all_deltas.append(df)
            continue

        if probe_id == "7_influenza_ILI":
            probe_series = fluview_nat
        elif probe_id == "8_ski_trends":
            probe_series = ski_nat
        elif probe_id in PROBE_CAUSE_GROUPS:
            probe_series = mcod_monthly[mcod_monthly["probe_id"] == probe_id]
        else:
            continue

        if len(probe_series) == 0:
            print(f"  SKIP {probe_id}: empty probe series")
            continue
        df = compute_probe_delta(probe_id, probe_series, ref_series, spec)
        # Exclude 2020 per v1.0 §6.3
        df_primary = df[df["year"] != 2020].copy()
        print(f"  {probe_id:25s} n={len(df_primary):2d} years "
              f"Δ̄={df_primary['delta_weeks'].mean():+.2f}wk "
              f"resolution={spec['resolution']}")
        all_deltas.append(df_primary)

    deltas_df = pd.concat(all_deltas, ignore_index=True)
    deltas_df.to_csv(RESULTS / "v1_3_probe_deltas.csv", index=False)
    print(f"\n[OUT] {RESULTS / 'v1_3_probe_deltas.csv'} ({len(deltas_df)} rows)")

    # 6. Aggregate per probe + evaluate disposition
    print("\n[DISPOSITION] Evaluating per-probe disposition ...")
    probe_results = {}
    rows = []
    for probe_id, spec in PROBE_SPECS.items():
        if spec.get("data_unavailable"):
            probe_results[probe_id] = {
                "n": 0, "disposition": "DATA_UNAVAILABLE",
                "note": "walk_back Entry 10 — FWC 404 + AU 403 at pull time",
            }
            rows.append({
                "probe_id": probe_id, "class": spec["class"],
                "n": 0, "mean_delta_weeks": None,
                "ci_low_95": None, "ci_high_95": None,
                "frac_positive": None, "frac_negative": None,
                "disposition": "DATA_UNAVAILABLE",
                "pre_reg_low": spec["pre_low"], "pre_reg_high": spec["pre_high"],
                "resolution": spec["resolution"],
            })
            continue
        sub = deltas_df[deltas_df["probe_id"] == probe_id]
        deltas = sub["delta_weeks"].astype(float).dropna().values
        eval_res = evaluate_probe(deltas, spec)
        probe_results[probe_id] = eval_res
        rows.append({
            "probe_id": probe_id, "class": spec["class"],
            "n": eval_res.get("n"),
            "mean_delta_weeks": eval_res.get("mean_delta_weeks"),
            "median_delta_weeks": eval_res.get("median_delta_weeks"),
            "std_delta_weeks": eval_res.get("std_delta_weeks"),
            "ci_low_95": eval_res.get("ci_low_95"),
            "ci_high_95": eval_res.get("ci_high_95"),
            "frac_positive": eval_res.get("frac_positive"),
            "frac_negative": eval_res.get("frac_negative"),
            "disposition": eval_res.get("disposition"),
            "pre_reg_low": spec["pre_low"], "pre_reg_high": spec["pre_high"],
            "resolution": spec["resolution"],
        })
        print(f"  {probe_id:25s} disp={eval_res.get('disposition'):20s} "
              f"Δ̄={eval_res.get('mean_delta_weeks', float('nan')):+.2f} "
              f"CI=[{eval_res.get('ci_low_95', float('nan')):+.2f}, "
              f"{eval_res.get('ci_high_95', float('nan')):+.2f}]")

    agg = pd.DataFrame(rows)
    agg.to_csv(RESULTS / "v1_3_probe_dispositions.csv", index=False)
    print(f"\n[OUT] {RESULTS / 'v1_3_probe_dispositions.csv'}")

    # 7. METHOD_VALIDATED disposition (v1.3 Change 10)
    overall = compute_method_validated(probe_results)
    print("\n" + "=" * 80)
    print(f"PAPER-LEVEL DISPOSITION: {overall['verdict']}")
    print(f"  positive-mechanism SUPPORTED count: {overall['pos_count']}/4 (need ≥3)")
    print(f"  negative-control PASSED count:     {overall['neg_count']}/2 (need ≥1)")
    print(f"  anti-phase PASSED count:           {overall['anti_count']}/2 (need ≥1)")
    if overall["failures"]:
        print("  Failures:")
        for f in overall["failures"]:
            print(f"    - {f}")
    print("=" * 80)

    full_results = {
        "schema_version": "v1.3.0",
        "ran_at": datetime.now().isoformat(),
        "per_probe": {k: v for k, v in probe_results.items()},
        "method_validated": overall,
    }
    with open(RESULTS / "v1_3_dispositions.json", "w", encoding="utf-8") as f:
        json.dump(full_results, f, indent=2, default=str)
    print(f"[OUT] {RESULTS / 'v1_3_dispositions.json'}")


if __name__ == "__main__":
    main()
