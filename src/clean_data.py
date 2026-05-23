"""Stage 2 of pipeline: clean + aggregate raw data to ISO-week analysis frames.

Per PRE_REG v1.0 §3 + v1.1 redline:
  - GSAF is PRIMARY shark source (v1.1 §3.2-swap)
  - ISAF deferred pending data access
  - USDA validation dropped (v1.1)

Outputs (all in data/clean/):
  - trends_weekly.parquet: cols=[iso_year, iso_week, region, value, date]
  - sharks_gsaf_weekly.parquet: cols=[iso_year, iso_week, region, attack_count]
  - noaa_weekly.parquet: cols=[iso_year, iso_week, region, tavg_f, n_stations, n_obs]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(r"D:/Sharks Ice Cream")
RAW = PROJECT_ROOT / "data" / "raw"
CLEAN = PROJECT_ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

# Per pre-reg §3.2 inclusion criteria — Unprovoked attacks only
GSAF_UNPROVOKED_VALUES = {"Unprovoked", "UNprovoked", "unprovoked", "UNPROVOKED"}

# GSAF region rules per v1.0 + v1.2 redline §4.
# Each rule = (region_name, country_upper, state_substr_lower).
# state_substr_lower=None means match all rows for that country (country-level region).
# Matching: Country_upper == country_upper AND state_norm_lower.contains(state_substr_lower)
GSAF_REGION_RULES = [
    # ---- v1.0 US regions ----
    ("florida",        "USA",          "florida"),
    ("north_carolina", "USA",          "north carolina"),
    ("south_carolina", "USA",          "south carolina"),
    ("georgia",        "USA",          "georgia"),
    ("california",     "USA",          "california"),
    ("texas",          "USA",          "texas"),
    ("alaska",         "USA",          "alaska"),
    # ---- v1.2 US Atlantic / Gulf / Pacific additions ----
    ("new_york",       "USA",          "new york"),
    ("new_jersey",     "USA",          "new jersey"),
    ("massachusetts",  "USA",          "massachusetts"),
    ("alabama",        "USA",          "alabama"),
    ("louisiana",      "USA",          "louisiana"),
    ("oregon",         "USA",          "oregon"),
    # ---- v1.2 AU additions ----
    ("au_new_south_wales",   "AUSTRALIA", "new south"),       # catches "New South Wales" + typo variants
    ("au_western_australia", "AUSTRALIA", "western austra"),  # catches "Western Australia" + typos
    ("au_queensland",        "AUSTRALIA", "queensland"),
    ("au_south_australia",   "AUSTRALIA", "south australia"),
    ("au_victoria",          "AUSTRALIA", "victoria"),
    ("au_tasmania",          "AUSTRALIA", "tasmania"),
    ("au_northern_territory","AUSTRALIA", "northern territory"),
    # ---- v1.2 ZA additions ----
    ("za_western_cape",  "SOUTH AFRICA", "western cape"),
    ("za_eastern_cape",  "SOUTH AFRICA", "eastern cape"),
    ("za_kwazulu_natal", "SOUTH AFRICA", "kwazulu"),
    # ---- v1.2 NZ addition (country-level) ----
    ("nz",               "NEW ZEALAND",  None),
]

NOAA_STATES = ["florida", "north_carolina", "south_carolina", "georgia",
                "california", "texas", "alaska",
                # v1.2
                "new_york", "new_jersey", "massachusetts",
                "alabama", "louisiana", "oregon"]

# Per v1.2 Change 6: Southern-hemisphere regions use shifted focal window.
SOUTHERN_HEMISPHERE_REGIONS = {
    "au_new_south_wales", "au_western_australia", "au_queensland",
    "au_south_australia", "au_victoria", "au_tasmania", "au_northern_territory",
    "za_western_cape", "za_eastern_cape", "za_kwazulu_natal",
    "nz",
}


def to_iso_week(date_series: pd.Series) -> pd.DataFrame:
    """Return DataFrame with iso_year + iso_week columns from date series."""
    iso = date_series.dt.isocalendar()
    return pd.DataFrame({"iso_year": iso.year.astype(int),
                          "iso_week": iso.week.astype(int)})


# ---------------- Trends ----------------

def clean_trends() -> pd.DataFrame:
    print("\n[CLEAN] Trends")
    trends_dir = RAW / "trends"
    parts = []
    for csv_path in sorted(trends_dir.glob("*.csv")):
        region = csv_path.stem
        df = pd.read_csv(csv_path)
        # pytrends interest_over_time gives 'date' index → reset_index put it as col
        # Plus 'ice cream' value col + 'isPartial' bool + pull_year_chunk
        if "date" not in df.columns:
            # Earlier version may have saved with 'date' as col 0; handle gracefully
            df = df.rename(columns={df.columns[0]: "date"})
        df["date"] = pd.to_datetime(df["date"])
        df = df[~df["isPartial"]] if "isPartial" in df.columns else df
        value_col = "ice cream" if "ice cream" in df.columns else df.columns[1]
        df["value"] = pd.to_numeric(df[value_col], errors="coerce")
        df = df.dropna(subset=["value"])
        df["region"] = region
        iso = to_iso_week(df["date"])
        out = pd.concat([iso, df[["region", "value", "date"]].reset_index(drop=True)],
                          axis=1)
        # Dedupe within (region, iso_year, iso_week) — yearly chunks can overlap at edges
        # Take mean per iso week (Trends 0-100 scale, intra-chunk consistency)
        out = (out.groupby(["region", "iso_year", "iso_week"])
                  .agg(value=("value", "mean"), date=("date", "min"))
                  .reset_index())
        parts.append(out)
        print(f"  {region}: {len(out)} weekly obs ({df['date'].min().date()} → {df['date'].max().date()})")
    if not parts:
        raise RuntimeError("No trends CSVs found")
    combined = pd.concat(parts, ignore_index=True)
    combined.to_parquet(CLEAN / "trends_weekly.parquet", index=False)
    print(f"  Wrote {CLEAN / 'trends_weekly.parquet'} ({len(combined)} rows)")
    return combined


# ---------------- GSAF ----------------

def clean_gsaf() -> pd.DataFrame:
    print("\n[CLEAN] GSAF (primary shark source per v1.1)")
    gsaf_path = RAW / "sharks_gsaf" / "gsaf_full.xls"
    gsaf = pd.read_excel(gsaf_path)
    print(f"  Raw rows: {len(gsaf)}")

    # §3.2 inclusion: Unprovoked only (note case-variants in raw data)
    gsaf["Type_norm"] = gsaf["Type"].astype(str).str.strip()
    unprovoked = gsaf[gsaf["Type_norm"].isin(GSAF_UNPROVOKED_VALUES)].copy()
    print(f"  After Unprovoked filter: {len(unprovoked)}")

    # Multi-country rule-based matching per v1.2 GSAF_REGION_RULES
    unprovoked["Country_norm"] = (unprovoked["Country"].astype(str)
                                     .str.upper().str.strip())
    unprovoked["State_norm_lc"] = (unprovoked["State"].astype(str)
                                      .str.lower().str.strip())
    matched_parts = []
    for region_name, country_uc, state_substr in GSAF_REGION_RULES:
        cmask = unprovoked["Country_norm"] == country_uc
        if state_substr is None:
            mask = cmask
        else:
            mask = cmask & unprovoked["State_norm_lc"].str.contains(
                state_substr, na=False, regex=False)
        m = unprovoked[mask].copy()
        if len(m) == 0:
            continue
        m["region"] = region_name
        matched_parts.append(m)
    matched = (pd.concat(matched_parts, ignore_index=True)
                  if matched_parts else unprovoked.iloc[0:0].copy())
    print(f"  Matched to v1.0+v1.2 regions: {len(matched)}")
    print(f"    by region: {matched['region'].value_counts().to_dict()}")

    # Parse dates — GSAF "Date" is free-form like "16th May" + Year separate
    # Best strategy: combine "Date" + "Year" into a parseable string
    def parse_gsaf_date(row):
        d = str(row.get("Date", "")).strip()
        y = row.get("Year")
        if pd.isna(y) or y == 0 or y < 1800:
            return pd.NaT
        # Strip ordinal suffixes (1st, 2nd, 3rd, 4th)
        import re
        d_clean = re.sub(r"(\d+)(st|nd|rd|th)", r"\1", d, flags=re.IGNORECASE)
        # Try a few formats
        candidates = [
            f"{d_clean} {int(y)}",
            f"{d_clean}, {int(y)}",
        ]
        for cand in candidates:
            try:
                return pd.to_datetime(cand, errors="coerce")
            except Exception:
                continue
        return pd.NaT

    matched["incident_date"] = matched.apply(parse_gsaf_date, axis=1)
    parsed = matched.dropna(subset=["incident_date"]).copy()
    print(f"  Date-parsed: {len(parsed)} of {len(matched)} ({100*len(parsed)/len(matched):.1f}%)")

    # §3.2 year range 2010-2024
    parsed = parsed[parsed["incident_date"].dt.year.between(2010, 2024)]
    print(f"  Year-filtered (2010-2024): {len(parsed)}")

    # Aggregate to ISO week per region (reset_index on both to align after year filter)
    iso = to_iso_week(parsed["incident_date"]).reset_index(drop=True)
    parsed_iso = pd.concat([iso, parsed[["region"]].reset_index(drop=True)], axis=1)
    weekly = (parsed_iso.groupby(["region", "iso_year", "iso_week"])
               .size().reset_index(name="attack_count"))
    # Fill in zero-attack weeks for completeness (region × every week 2010-2024)
    all_weeks = []
    regions_in_matched = matched["region"].unique() if len(matched) else []
    for region in regions_in_matched:
        for yr in range(2010, 2025):
            for wk in range(1, 54):
                all_weeks.append({"region": region, "iso_year": yr, "iso_week": wk})
    full_grid = pd.DataFrame(all_weeks)
    weekly_complete = full_grid.merge(weekly, on=["region", "iso_year", "iso_week"],
                                          how="left")
    weekly_complete["attack_count"] = weekly_complete["attack_count"].fillna(0).astype(int)
    weekly_complete.to_parquet(CLEAN / "sharks_gsaf_weekly.parquet", index=False)
    print(f"  Wrote {CLEAN / 'sharks_gsaf_weekly.parquet'} "
          f"({len(weekly_complete)} weekly rows, total attacks: {weekly['attack_count'].sum()})")
    return weekly_complete


# ---------------- NOAA ----------------

def clean_noaa() -> pd.DataFrame:
    print("\n[CLEAN] NOAA GHCN-D TAVG → weekly state means")
    noaa_dir = RAW / "noaa"
    parts = []
    for json_path in sorted(noaa_dir.glob("*.json")):
        # filename: <state>_<year>.json
        stem = json_path.stem
        if "_" not in stem:
            continue
        state, year_str = stem.rsplit("_", 1)
        if state not in NOAA_STATES:
            continue
        try:
            with open(json_path) as f:
                payload = json.load(f)
        except Exception as e:
            print(f"  SKIP {json_path}: {e}")
            continue
        records = payload.get("results", [])
        if not records:
            continue
        df = pd.DataFrame(records)
        df["date"] = pd.to_datetime(df["date"])
        df["state"] = state
        parts.append(df[["state", "date", "station", "value"]])
    if not parts:
        raise RuntimeError("No NOAA JSON files found")
    raw_all = pd.concat(parts, ignore_index=True)
    print(f"  Raw daily station-obs: {len(raw_all)}")

    # NOAA TAVG values come in TENTHS of degrees Celsius if units=standard (Fahrenheit)
    # — actually with units=standard the response is already in F per docs.
    # But the sample showed 53.0 for FL Jan 2024 which is plausible F.
    # No further conversion needed.

    # Aggregate: daily state mean (across stations) → weekly state mean
    daily = (raw_all.groupby(["state", "date"])
              .agg(daily_state_mean_f=("value", "mean"),
                     n_stations=("station", "nunique"))
              .reset_index())
    iso = to_iso_week(daily["date"])
    daily_iso = pd.concat([iso, daily[["state", "daily_state_mean_f",
                                          "n_stations"]].reset_index(drop=True)],
                            axis=1)
    weekly = (daily_iso.groupby(["state", "iso_year", "iso_week"])
               .agg(tavg_f=("daily_state_mean_f", "mean"),
                      n_stations_avg=("n_stations", "mean"),
                      n_obs=("daily_state_mean_f", "count"))
               .reset_index())
    weekly = weekly.rename(columns={"state": "region"})
    weekly.to_parquet(CLEAN / "noaa_weekly.parquet", index=False)
    print(f"  Wrote {CLEAN / 'noaa_weekly.parquet'} ({len(weekly)} weekly state rows)")
    return weekly


def main():
    print("=" * 80)
    print("STAGE 2: clean_data per PRE_REG v1.0 §3 + v1.1 redline")
    print("=" * 80)

    trends = clean_trends()
    sharks = clean_gsaf()
    noaa = clean_noaa()

    print("\n" + "=" * 80)
    print("CLEAN SUMMARY")
    print("=" * 80)
    print(f"  trends_weekly: {len(trends)} rows, {trends['region'].nunique()} regions")
    print(f"  sharks_gsaf_weekly: {len(sharks)} rows, "
          f"{sharks['attack_count'].sum()} total attacks 2010-2024")
    print(f"  noaa_weekly: {len(noaa)} rows, {noaa['region'].nunique()} regions")


if __name__ == "__main__":
    main()
