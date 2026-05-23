"""Stage 1 of pipeline: pull raw data per PRE_REG v1.0 §3.

Sources:
  - Google Trends weekly "ice cream" search interest per region (pytrends)
  - ISAF (Florida Museum International Shark Attack File) — primary shark source
  - GSAF (Global Shark Attack File) — robustness source-swap
  - NOAA GHCN-D weekly state mean temperature (CDO Web Services API, token in .env)
  - USDA ERS dairy consumption (§3.1 validation cross-check)

Writes:
  - data/raw/<source>/<file>
  - manifest.json with SHA-256 hashes + retrieval timestamps + source URLs

Modes:
  --dry-run : list what would be pulled, no network calls
  --source <name> : pull only one source (trends|isaf|gsaf|noaa|usda)
  --resume : skip files already in data/raw/ with valid SHA recorded
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

PROJECT_ROOT = Path(r"D:/Sharks Ice Cream")
RAW_DIR = PROJECT_ROOT / "data" / "raw"
MANIFEST_PATH = PROJECT_ROOT / "manifest.json"
ENV_PATH = PROJECT_ROOT / ".env"

# ---------------- Regions per pre-reg §4 (v1.0) + v1.2 expansion ----------------

STATE_LEVEL_REGIONS = {
    # ----- v1.0 primary coastal lower-48 -----
    "florida": "US-FL",
    "north_carolina": "US-NC",
    "south_carolina": "US-SC",
    "georgia": "US-GA",
    "california": "US-CA",
    "texas": "US-TX",  # also pulled at DMA for El Paso disaggregation
    # ----- v1.0 H2 control -----
    "alaska": "US-AK",
    # ----- v1.2 US additions (Atlantic / Gulf / Pacific) -----
    "new_york":       "US-NY",
    "new_jersey":     "US-NJ",
    "massachusetts":  "US-MA",
    "alabama":        "US-AL",
    "louisiana":      "US-LA",
    "oregon":         "US-OR",
    # ----- v1.2 AU additions (state-level, Southern Hemisphere) -----
    "au_new_south_wales":   "AU-NSW",
    "au_western_australia": "AU-WA",
    "au_queensland":        "AU-QLD",
    "au_south_australia":   "AU-SA",
    "au_victoria":          "AU-VIC",
    "au_tasmania":          "AU-TAS",
    "au_northern_territory":"AU-NT",
    # ----- v1.2 ZA additions (province-level, Southern Hemisphere) -----
    "za_western_cape":   "ZA-WC",
    "za_eastern_cape":   "ZA-EC",
    "za_kwazulu_natal":  "ZA-NL",   # legacy ISO code per pytrends backend; documented in walk_back
    # ----- v1.2 NZ addition (country-level, Southern Hemisphere) -----
    "nz":                "NZ",
}

# DMA codes for El Paso etc. pytrends uses Nielsen DMA codes for geo (e.g. "US-TX-765" for El Paso)
DMA_REGIONS = {
    "el_paso_dma": "US-TX-765",        # Nielsen El Paso DMA
    "anchorage_dma": "US-AK-743",      # Nielsen Anchorage DMA
}

# Hemisphere assignment for SH focal-week shift per v1.2 Change 6
SOUTHERN_HEMISPHERE_REGIONS = {
    "au_new_south_wales", "au_western_australia", "au_queensland",
    "au_south_australia", "au_victoria", "au_tasmania", "au_northern_territory",
    "za_western_cape", "za_eastern_cape", "za_kwazulu_natal",
    "nz",
}

# ---------------- Source URLs ----------------
# All sources publicly available; recorded here for manifest provenance
ISAF_INCIDENT_LIST_URL = (
    "https://www.floridamuseum.ufl.edu/wp-content/uploads/sites/82/"
    "Yearly-Worldwide-Summary-of-Unprovoked-Shark-Attacks.xlsx"
)
# GSAF newer maintained spreadsheet (Sharkattackfile.net)
GSAF_URL = "http://sharkattackfile.net/spreadsheets/GSAF5.xls"
USDA_DAIRY_URL = (
    "https://www.ers.usda.gov/webdocs/DataFiles/48685/"
    "Dairy_Per_Capita_Consumption.xlsx"
)
NOAA_CDO_BASE = "https://www.ncei.noaa.gov/cdo-web/api/v2"

# Time range per pre-reg §3.1
START_DATE = "2010-01-01"
END_DATE_FALLBACK = "2024-12-31"


def load_env(path: Path = ENV_PATH) -> dict:
    """Minimal .env reader (no external dotenv dep)."""
    env = {}
    if not path.exists():
        return env
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def update_manifest(entry: dict) -> None:
    """Append/update an entry in manifest.json. Idempotent per file path."""
    manifest = {"entries": [], "schema_version": 1,
                  "created_at": datetime.now(timezone.utc).isoformat()}
    if MANIFEST_PATH.exists():
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        manifest.setdefault("entries", [])
    # Replace if same path already recorded; else append
    manifest["entries"] = [e for e in manifest["entries"]
                            if e.get("local_path") != entry["local_path"]]
    manifest["entries"].append(entry)
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def write_with_manifest(content: bytes, dest: Path, source_url: str,
                          params: Optional[dict] = None,
                          extra_metadata: Optional[dict] = None) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(content)
    sha = sha256_of(dest)
    entry = {
        "local_path": str(dest.relative_to(PROJECT_ROOT)),
        "source_url": source_url,
        "sha256": sha,
        "size_bytes": len(content),
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "params": params or {},
        "metadata": extra_metadata or {},
    }
    update_manifest(entry)
    return entry


# ---------------- Google Trends ----------------

def pull_trends(dry_run: bool = False, regions_filter: list = None,
                resume: bool = True) -> list:
    """Pull WEEKLY 'ice cream' interest per region from 2010-01-01 to today.

    Strategy: per-year chunks (timeframe=YYYY-01-01 to YYYY-12-31) yield weekly
    resolution from pytrends. Concatenate per region.

    Note: each year is independently normalized (Trends scale is per-query 0-100).
    Pre-reg §3.1 admits this — peak-WEEK identification within year is what we need,
    not cross-year magnitude.

    resume: if True (default), skip regions whose CSV is already on disk AND in manifest.
    regions_filter: if set, only pull these region names (still subject to resume check).
    """
    print("\n[TRENDS] Pulling Google Trends WEEKLY 'ice cream' per region (yearly chunks)")
    targets = [(name, code) for d in (STATE_LEVEL_REGIONS, DMA_REGIONS)
                  for name, code in d.items()]
    if regions_filter:
        targets = [(n, c) for n, c in targets if n in regions_filter]
        print(f"  Regions filter: {regions_filter}")
    # Resume: drop regions whose CSV is on disk AND in manifest
    if resume:
        manifest = {"entries": []}
        if MANIFEST_PATH.exists():
            manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        manifest_paths = {e.get("local_path") for e in manifest.get("entries", [])}
        kept = []
        for (name, code) in targets:
            rel = str((RAW_DIR / "trends" / f"{name}.csv").relative_to(PROJECT_ROOT))
            if (RAW_DIR / "trends" / f"{name}.csv").exists() and rel in manifest_paths:
                print(f"  RESUME-SKIP {name} (already on disk + in manifest)")
                continue
            kept.append((name, code))
        targets = kept
    end_year = datetime.now().year
    years = list(range(2010, end_year + 1))
    print(f"  Regions to pull: {len(targets)} × Years: {len(years)} = {len(targets) * len(years)} calls")
    results = []
    if dry_run:
        for name, code in targets:
            for yr in years:
                print(f"    DRY: trends {name} {yr}")
                results.append({"region": name, "geo": code, "year": yr, "dry_run": True})
        return results

    # Monkey-patch urllib3 Retry to accept legacy method_whitelist kwarg
    import urllib3.util.retry as _retry_mod
    _orig_retry_init = _retry_mod.Retry.__init__
    def _patched_retry_init(self, *args, **kwargs):
        if "method_whitelist" in kwargs:
            kwargs["allowed_methods"] = kwargs.pop("method_whitelist")
        return _orig_retry_init(self, *args, **kwargs)
    _retry_mod.Retry.__init__ = _patched_retry_init

    from pytrends.request import TrendReq
    try:
        pytrends = TrendReq(hl="en-US", tz=360, retries=2, backoff_factor=0.5,
                              timeout=(15, 30))
    except Exception as e:
        print(f"  TRENDS INIT FAILED: {type(e).__name__}: {e}")
        return [{"region": "ALL", "status": "init_failed",
                  "error": f"{type(e).__name__}: {e}"}]

    base_sleep = 5.0
    max_sleep = 120.0
    for name, code in targets:
        out_path = RAW_DIR / "trends" / f"{name}.csv"
        all_chunks = []
        current_sleep = base_sleep
        for yr in years:
            tf = f"{yr}-01-01 {yr}-12-31"
            tries = 0
            while tries < 3:
                tries += 1
                try:
                    pytrends.build_payload(["ice cream"], cat=0, timeframe=tf,
                                             geo=code, gprop="")
                    df = pytrends.interest_over_time()
                    if df is None or len(df) == 0:
                        print(f"  EMPTY {name} {yr}")
                        break
                    df = df.reset_index()
                    df["pull_year_chunk"] = yr
                    all_chunks.append(df)
                    print(f"  OK {name:20s} {yr} n={len(df):3d} sleep={current_sleep:.1f}s")
                    # Successful → reduce sleep slightly toward base
                    current_sleep = max(base_sleep, current_sleep * 0.9)
                    time.sleep(current_sleep)
                    break
                except Exception as e:
                    err = f"{type(e).__name__}"
                    if "429" in str(e) or "TooMany" in str(e) or "Retry" in err:
                        # Exponential backoff
                        current_sleep = min(max_sleep, current_sleep * 2)
                        print(f"  RATE-LIMIT {name} {yr} try={tries} backoff={current_sleep:.1f}s")
                        time.sleep(current_sleep)
                    else:
                        print(f"  FAIL {name} {yr} try={tries}: {err}: {e}")
                        time.sleep(10)
            if tries >= 3:
                results.append({"region": name, "geo": code, "year": yr,
                                  "status": "failed_after_retries"})
        if not all_chunks:
            print(f"  NO DATA for {name} — skipping save")
            results.append({"region": name, "geo": code, "status": "no_data"})
            continue
        combined = pd.concat(all_chunks, ignore_index=True)
        buf = io.StringIO()
        combined.to_csv(buf, index=False)
        content = buf.getvalue().encode("utf-8")
        entry = write_with_manifest(
            content, out_path, source_url="https://trends.google.com (pytrends, yearly chunks)",
            params={"region": name, "geo": code, "kw_list": ["ice cream"],
                     "method": "per-year_weekly_chunks", "years": years},
            extra_metadata={"n_weeks_total": int(len(combined)),
                              "n_year_chunks": len(all_chunks)})
        results.append({"region": name, "geo": code, "status": "ok",
                          "sha256": entry["sha256"], "n_weeks": int(len(combined))})
        print(f"  SAVED {name:20s} {len(combined)} weeks across {len(all_chunks)} years")
    return results




# ---------------- ISAF + GSAF ----------------

def pull_simple_url(name: str, url: str, subdir: str,
                      dry_run: bool = False) -> dict:
    if dry_run:
        print(f"  DRY: would GET {url}")
        return {"name": name, "url": url, "dry_run": True}
    print(f"  GET {url}")
    headers = {"User-Agent": "Mozilla/5.0 (Sharks-Ice-Cream-Research; mailto:mr.nathanhumphrey@gmail.com)"}
    r = requests.get(url, headers=headers, timeout=120, allow_redirects=True)
    if r.status_code != 200:
        print(f"  FAIL {name}: status {r.status_code}")
        return {"name": name, "url": url, "status": "error",
                 "http_status": r.status_code}
    # Determine extension from Content-Type or URL
    ext = url.rsplit(".", 1)[-1].lower()
    if ext not in ("xlsx", "xls", "csv", "json", "zip"):
        ct = r.headers.get("Content-Type", "")
        if "spreadsheetml" in ct or "xlsx" in ct:
            ext = "xlsx"
        elif "excel" in ct or "xls" in ct:
            ext = "xls"
        elif "csv" in ct:
            ext = "csv"
        elif "json" in ct:
            ext = "json"
        else:
            ext = "bin"
    dest = RAW_DIR / subdir / f"{name}.{ext}"
    entry = write_with_manifest(r.content, dest, source_url=url,
                                  extra_metadata={"http_status": r.status_code,
                                                    "content_type": r.headers.get("Content-Type", "")})
    print(f"  OK {name} {len(r.content):,} bytes sha={entry['sha256'][:12]}")
    return {"name": name, "url": url, "status": "ok",
             "sha256": entry["sha256"]}


def pull_isaf(dry_run: bool = False) -> dict:
    print("\n[ISAF] Pulling Florida Museum yearly worldwide summary")
    return pull_simple_url("isaf_yearly_summary", ISAF_INCIDENT_LIST_URL,
                              subdir="sharks_isaf", dry_run=dry_run)


def pull_gsaf(dry_run: bool = False) -> dict:
    print("\n[GSAF] Pulling Sharkattackfile.net spreadsheet")
    return pull_simple_url("gsaf_full", GSAF_URL,
                              subdir="sharks_gsaf", dry_run=dry_run)


def pull_usda(dry_run: bool = False) -> dict:
    print("\n[USDA] Pulling ERS dairy per-capita consumption")
    return pull_simple_url("usda_dairy", USDA_DAIRY_URL,
                              subdir="usda", dry_run=dry_run)


# ---------------- NOAA GHCN-D via CDO API ----------------

NOAA_STATE_FIPS = {
    # v1.0
    "florida": "FL", "north_carolina": "NC", "south_carolina": "SC",
    "georgia": "GA", "california": "CA", "texas": "TX", "alaska": "AK",
    # v1.2 US additions (international regions skip NOAA per v1.2 Change 5)
    "new_york": "NY", "new_jersey": "NJ", "massachusetts": "MA",
    "alabama": "AL", "louisiana": "LA", "oregon": "OR",
}


def pull_noaa(dry_run: bool = False, states_filter: list = None,
                max_pages_per_year: int = 30) -> list:
    """Pull weekly state mean TAVG from NOAA NCEI CDO Web Services.

    Uses GHCND dataset, GSN station network for spatial uniformity.
    Aggregates daily station observations to weekly state means downstream
    (in clean_data.py); pull_data.py only fetches raw daily station data
    per state per year window.
    """
    env = load_env()
    token = env.get("NOAA_API_TOKEN")
    if not token:
        print("  NOAA_API_TOKEN not in .env — skipping NOAA pull")
        return [{"status": "no_token"}]
    print(f"\n[NOAA] Pulling GHCN-D daily TAVG per state, 2010-{datetime.now().year}")
    results = []
    headers = {"token": token}
    end_year = datetime.now().year
    state_list = list(NOAA_STATE_FIPS.keys())
    if states_filter:
        state_list = [s for s in state_list if s in states_filter]
        print(f"  States filter: {state_list}")
    for state_name in state_list:
        for year in range(2010, end_year + 1):
            startdate = f"{year}-01-01"
            enddate = f"{year}-12-31"
            params = {
                "datasetid": "GHCND",
                "locationid": f"FIPS:{state_name_to_fips(state_name)}",
                "datatypeid": "TAVG",
                "startdate": startdate,
                "enddate": enddate,
                "units": "standard",  # Fahrenheit
                "limit": 1000,
            }
            out_path = RAW_DIR / "noaa" / f"{state_name}_{year}.json"
            if out_path.exists():
                # Skip resume — manifest already has it
                manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8")) \
                            if MANIFEST_PATH.exists() else {"entries": []}
                rel = str(out_path.relative_to(PROJECT_ROOT))
                if any(e.get("local_path") == rel for e in manifest.get("entries", [])):
                    print(f"  SKIP {state_name} {year} (in manifest)")
                    continue
            if dry_run:
                print(f"  DRY: would pull NOAA {state_name} {year}")
                results.append({"state": state_name, "year": year, "dry_run": True})
                continue
            try:
                # NCEI CDO endpoint with pagination — 1000 records/page max
                url = f"{NOAA_CDO_BASE}/data"
                all_results = []
                meta = None
                offset = 1
                pages_pulled = 0
                while True:
                    pages_pulled += 1
                    if pages_pulled > max_pages_per_year:
                        print(f"  PAGE-LIMIT hit ({max_pages_per_year}) for {state_name} {year} "
                              f"at {len(all_results)} records — stopping pagination")
                        break
                    page_params = dict(params, offset=offset)
                    r = requests.get(url, headers=headers, params=page_params, timeout=60)
                    if r.status_code == 429:
                        print(f"  RATE-LIMITED — sleep 60s")
                        time.sleep(60)
                        r = requests.get(url, headers=headers, params=page_params, timeout=60)
                    if r.status_code != 200:
                        print(f"  FAIL {state_name} {year} offset={offset}: {r.status_code}")
                        results.append({"state": state_name, "year": year, "offset": offset,
                                          "status": "error", "http": r.status_code,
                                          "msg": r.text[:300]})
                        break
                    j = r.json()
                    if meta is None:
                        meta = j.get("metadata", {})
                    page_results = j.get("results", [])
                    if not page_results:
                        break
                    all_results.extend(page_results)
                    expected = meta.get("resultset", {}).get("count", 0)
                    if len(all_results) >= expected or len(page_results) < 1000:
                        break
                    offset += 1000
                    time.sleep(0.25)
                if all_results:
                    combined_json = {"metadata": meta, "results": all_results,
                                       "n_total_paginated": len(all_results)}
                    write_with_manifest(json.dumps(combined_json).encode("utf-8"),
                                          out_path, source_url=url,
                                          params=params,
                                          extra_metadata={"http_status": 200,
                                                            "n_records": len(all_results),
                                                            "pagination_pages": (len(all_results) + 999) // 1000})
                    results.append({"state": state_name, "year": year, "status": "ok",
                                      "n_records": len(all_results)})
                    print(f"  OK {state_name} {year} n={len(all_results):4d}")
                else:
                    print(f"  EMPTY {state_name} {year}")
                    results.append({"state": state_name, "year": year, "status": "empty"})
                time.sleep(0.25)
            except Exception as e:
                print(f"  FAIL {state_name} {year}: {type(e).__name__}: {e}")
                results.append({"state": state_name, "year": year,
                                  "status": "exception", "error": f"{type(e).__name__}: {e}"})
                time.sleep(2.0)
    return results


def state_name_to_fips(name: str) -> str:
    fips_table = {
        # v1.0
        "florida": "12", "north_carolina": "37", "south_carolina": "45",
        "georgia": "13", "california": "06", "texas": "48", "alaska": "02",
        # v1.2 US additions
        "new_york": "36", "new_jersey": "34", "massachusetts": "25",
        "alabama": "01", "louisiana": "22", "oregon": "41",
    }
    return fips_table.get(name, "00")


# ---------------- Main ----------------

def main():
    parser = argparse.ArgumentParser(description="Stage 1 raw data pull (PRE_REG §3)")
    parser.add_argument("--dry-run", action="store_true", help="Don't make network calls")
    parser.add_argument("--source", choices=["all", "trends", "isaf", "gsaf",
                                                  "noaa", "usda"], default="all")
    parser.add_argument("--states", default=None,
                          help="Comma-separated state names to limit NOAA pull")
    parser.add_argument("--regions", default=None,
                          help="Comma-separated region names to limit Trends pull")
    parser.add_argument("--max-pages", type=int, default=30,
                          help="NOAA: max pages per state-year (anti-hang safety)")
    parser.add_argument("--no-resume", action="store_true",
                          help="Force re-pull of Trends regions already on disk")
    args = parser.parse_args()
    states_filter = args.states.split(",") if args.states else None
    regions_filter = args.regions.split(",") if args.regions else None

    sys.stdout.reconfigure(encoding="utf-8")
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 80)
    print("STAGE 1: pull_data per PRE_REG v1.0 §3")
    print(f"  Project root: {PROJECT_ROOT}")
    print(f"  Manifest: {MANIFEST_PATH}")
    print(f"  Mode: {'DRY-RUN' if args.dry_run else 'LIVE'}")
    print(f"  Source filter: {args.source}")
    print("=" * 80)

    summary = {}
    if args.source in ("all", "trends"):
        summary["trends"] = pull_trends(dry_run=args.dry_run,
                                          regions_filter=regions_filter,
                                          resume=not args.no_resume)
    if args.source in ("all", "isaf"):
        summary["isaf"] = pull_isaf(dry_run=args.dry_run)
    if args.source in ("all", "gsaf"):
        summary["gsaf"] = pull_gsaf(dry_run=args.dry_run)
    if args.source in ("all", "noaa"):
        summary["noaa"] = pull_noaa(dry_run=args.dry_run,
                                       states_filter=states_filter,
                                       max_pages_per_year=args.max_pages)
    if args.source in ("all", "usda"):
        summary["usda"] = pull_usda(dry_run=args.dry_run)

    print("\n" + "=" * 80)
    print("PULL SUMMARY")
    print("=" * 80)
    for src, res in summary.items():
        if isinstance(res, list):
            ok = sum(1 for r in res if r.get("status") == "ok" or r.get("status") == "ok-retry")
            fail = sum(1 for r in res if r.get("status") not in ("ok", "ok-retry"))
            dry = sum(1 for r in res if r.get("dry_run"))
            print(f"  {src}: ok={ok} fail={fail} dry={dry}")
        else:
            print(f"  {src}: {res.get('status', 'unknown')}")
    print(f"\nManifest: {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
