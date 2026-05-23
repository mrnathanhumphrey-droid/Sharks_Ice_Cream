"""Stage 1b of pipeline: pull v1.3 probe data per PRE_REG_v1.3_redline.md.

Sources (one per probe class):
  Positive-mechanism probes:
    - NCHS Multiple Cause-of-Death PUF (drowning W65-W74, boating V90-V94) [Probes 2, 3]
    - FL FWC alligator incident list [Probe 4]
  Negative-control probes:
    - NCHS MCOD (heatstroke X30, sunburn L55) [Probes 5, 6]
  Anti-phase probes:
    - CDC FluView ILINet via Delphi Epidata API [Probe 7]
    - Google Trends 'ski' search interest [Probe 8]
  Trends-source robustness:
    - Wikipedia pageviews REST API for 'Ice_cream' article [Change 11]

Writes:
  - data/raw/<source>/<file>
  - Updates manifest.json (shared with v1.0-v1.2 entries)

Each source is in its own function and logs success/failure to manifest.
A source that fails for any reason returns a manifest entry with status=error;
the v1.3 pre-reg's resolution-risk disclosure (Change 13) anticipates this.

Modes:
  --dry-run : list what would be pulled, no network calls
  --source <name> : pull only one source
                    (mcod|fluview|wiki|trends_ski|fwc_gator|all)
  --years YYYY-YYYY : restrict NCHS MCOD year range (default 2010-2024)
"""
from __future__ import annotations

import argparse
import io
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))

# Re-use shared utilities from pull_data.py (sibling module)
from pull_data import (
    PROJECT_ROOT, RAW_DIR, MANIFEST_PATH,
    load_env, sha256_of, update_manifest, write_with_manifest,
)

# ---------------- Probe 7: FluView ILINet via Delphi Epidata ----------------

DELPHI_FLUVIEW_URL = "https://api.delphi.cmu.edu/epidata/fluview/"
# HHS regions per ILINet: nat, hhs1..hhs10, plus states/cen1..cen9
FLUVIEW_REGIONS = ["nat", "hhs4"]  # nat = national, hhs4 = FL-containing
FLUVIEW_EPIWEEK_START = 201001     # ISO-week-like CDC MMWR format YYYYWW
FLUVIEW_EPIWEEK_END = 202452


def pull_fluview(dry_run: bool = False) -> list:
    """Pull weekly ILINet percent-of-visits per HHS region (Probe 7).

    Delphi Epidata returns JSON with fields: release_date, region, issue, epiweek,
    lag, num_ili, num_patients, num_providers, num_age_0..4, wili, ili.
    `ili` is the unweighted percent-of-visits; `wili` is weighted.
    """
    print("\n[FLUVIEW] Pulling Delphi Epidata fluview endpoint (Probe 7)")
    results = []
    for region in FLUVIEW_REGIONS:
        out_path = RAW_DIR / "fluview" / f"{region}.json"
        if dry_run:
            print(f"  DRY: would pull fluview region={region} "
                  f"{FLUVIEW_EPIWEEK_START}-{FLUVIEW_EPIWEEK_END}")
            results.append({"region": region, "dry_run": True})
            continue
        params = {
            "regions": region,
            "epiweeks": f"{FLUVIEW_EPIWEEK_START}-{FLUVIEW_EPIWEEK_END}",
        }
        try:
            r = requests.get(DELPHI_FLUVIEW_URL, params=params, timeout=60)
            r.raise_for_status()
            j = r.json()
            if j.get("result") != 1:
                print(f"  FAIL {region}: result={j.get('result')} msg={j.get('message')}")
                results.append({"region": region, "status": "api_error",
                                "result": j.get("result"),
                                "message": j.get("message")})
                continue
            n_rows = len(j.get("epidata", []))
            entry = write_with_manifest(
                json.dumps(j).encode("utf-8"), out_path,
                source_url=DELPHI_FLUVIEW_URL,
                params=params,
                extra_metadata={"n_weeks": n_rows,
                                "probe": "7_influenza_antiphase",
                                "endpoint": "delphi_epidata_fluview"})
            results.append({"region": region, "status": "ok",
                            "n_weeks": n_rows, "sha256": entry["sha256"]})
            print(f"  OK {region} n_weeks={n_rows} sha={entry['sha256'][:12]}")
            time.sleep(0.5)
        except Exception as e:
            print(f"  FAIL {region}: {type(e).__name__}: {e}")
            results.append({"region": region, "status": "exception",
                            "error": f"{type(e).__name__}: {e}"})
    return results


# ---------------- Trends-robustness: Wikipedia pageviews ----------------

WIKI_PAGEVIEWS_BASE = (
    "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article"
    "/en.wikipedia/all-access/all-agents/{article}/daily/{start}/{end}"
)
WIKI_ARTICLES = ["Ice_cream", "Ice_cream_cone"]
# API floor is 2015-07-01
WIKI_START = "20150701"
WIKI_END = "20241231"


def pull_wikipedia_pageviews(dry_run: bool = False) -> list:
    """Pull daily pageviews for ice cream articles (Trends-robustness, Change 11)."""
    print("\n[WIKI] Pulling Wikimedia pageviews REST API (Trends-source robustness)")
    headers = {"User-Agent":
               "Sharks-Ice-Cream-Research/1.3 (mailto:mr.nathanhumphrey@gmail.com)"}
    results = []
    for article in WIKI_ARTICLES:
        url = WIKI_PAGEVIEWS_BASE.format(article=article,
                                          start=WIKI_START, end=WIKI_END)
        out_path = RAW_DIR / "wiki_pageviews" / f"{article}.json"
        if dry_run:
            print(f"  DRY: would GET {url}")
            results.append({"article": article, "dry_run": True})
            continue
        try:
            r = requests.get(url, headers=headers, timeout=60)
            r.raise_for_status()
            j = r.json()
            n_items = len(j.get("items", []))
            entry = write_with_manifest(
                json.dumps(j).encode("utf-8"), out_path,
                source_url=url,
                params={"article": article, "start": WIKI_START, "end": WIKI_END},
                extra_metadata={"n_days": n_items,
                                "probe": "trends_source_robustness",
                                "endpoint": "wikimedia_pageviews_rest"})
            results.append({"article": article, "status": "ok",
                            "n_days": n_items, "sha256": entry["sha256"]})
            print(f"  OK {article:20s} n_days={n_items}")
            time.sleep(1.0)
        except Exception as e:
            print(f"  FAIL {article}: {type(e).__name__}: {e}")
            results.append({"article": article, "status": "exception",
                            "error": f"{type(e).__name__}: {e}"})
    return results


# ---------------- Probe 8: ski/snowboard Google Trends ----------------

def pull_ski_trends(dry_run: bool = False, regions_filter: list = None) -> list:
    """Pull weekly Google Trends 'ski' search interest (Probe 8, anti-phase).

    Re-uses the yearly-chunk strategy from pull_data.pull_trends.
    Geographic scope per v1.3 Change 12: US national + CO + UT.
    """
    print("\n[TRENDS-SKI] Pulling Google Trends 'ski' weekly (Probe 8)")
    targets = {
        "us_national": "US",
        "colorado": "US-CO",
        "utah": "US-UT",
    }
    if regions_filter:
        targets = {k: v for k, v in targets.items() if k in regions_filter}

    if dry_run:
        for name, code in targets.items():
            print(f"  DRY: trends ski {name} {code}")
        return [{"region": k, "geo": v, "dry_run": True}
                for k, v in targets.items()]

    # urllib3 Retry monkey-patch (same as pull_data)
    import urllib3.util.retry as _retry_mod
    _orig_retry_init = _retry_mod.Retry.__init__

    def _patched_retry_init(self, *args, **kwargs):
        if "method_whitelist" in kwargs:
            kwargs["allowed_methods"] = kwargs.pop("method_whitelist")
        return _orig_retry_init(self, *args, **kwargs)
    _retry_mod.Retry.__init__ = _patched_retry_init

    from pytrends.request import TrendReq
    try:
        pytrends = TrendReq(hl="en-US", tz=360, retries=2,
                            backoff_factor=0.5, timeout=(15, 30))
    except Exception as e:
        return [{"status": "init_failed",
                 "error": f"{type(e).__name__}: {e}"}]

    base_sleep = 5.0
    max_sleep = 120.0
    end_year = datetime.now().year
    years = list(range(2010, end_year + 1))
    results = []

    import pandas as pd
    for name, code in targets.items():
        out_path = RAW_DIR / "trends_ski" / f"{name}.csv"
        all_chunks = []
        current_sleep = base_sleep
        for yr in years:
            tf = f"{yr}-01-01 {yr}-12-31"
            tries = 0
            while tries < 3:
                tries += 1
                try:
                    pytrends.build_payload(["ski"], cat=0, timeframe=tf,
                                            geo=code, gprop="")
                    df = pytrends.interest_over_time()
                    if df is None or len(df) == 0:
                        print(f"  EMPTY ski {name} {yr}")
                        break
                    df = df.reset_index()
                    df["pull_year_chunk"] = yr
                    all_chunks.append(df)
                    print(f"  OK ski {name:15s} {yr} n={len(df):3d} "
                          f"sleep={current_sleep:.1f}s")
                    current_sleep = max(base_sleep, current_sleep * 0.9)
                    time.sleep(current_sleep)
                    break
                except Exception as e:
                    err = type(e).__name__
                    if "429" in str(e) or "TooMany" in str(e) or "Retry" in err:
                        current_sleep = min(max_sleep, current_sleep * 2)
                        print(f"  RATE-LIMIT ski {name} {yr} try={tries} "
                              f"backoff={current_sleep:.1f}s")
                        time.sleep(current_sleep)
                    else:
                        print(f"  FAIL ski {name} {yr} try={tries}: {err}: {e}")
                        time.sleep(10)
        if not all_chunks:
            results.append({"region": name, "geo": code, "status": "no_data"})
            continue
        combined = pd.concat(all_chunks, ignore_index=True)
        buf = io.StringIO()
        combined.to_csv(buf, index=False)
        content = buf.getvalue().encode("utf-8")
        entry = write_with_manifest(
            content, out_path,
            source_url="https://trends.google.com (pytrends, ski keyword)",
            params={"region": name, "geo": code, "kw_list": ["ski"],
                    "method": "per-year_weekly_chunks", "years": years},
            extra_metadata={"n_weeks_total": int(len(combined)),
                            "probe": "8_ski_antiphase"})
        results.append({"region": name, "status": "ok",
                        "sha256": entry["sha256"], "n_weeks": int(len(combined))})
    return results


# ---------------- Probes 2,3,5,6: NCHS MCOD Public-Use Files ----------------

NCHS_MCOD_URL = ("https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/"
                  "DVS/mortality/mort{year}us.zip")


def pull_nchs_mcod(years: list = None, dry_run: bool = False) -> list:
    """Pull NCHS Mortality Multiple Cause-of-Death Public-Use Files.

    These are fixed-width zip files, ~70-100MB each year. Contains underlying
    cause ICD-10 + state-of-occurrence + month-of-death (full date is restricted
    in PUF). Per v1.3 Change 13, monthly resolution is the pre-committed
    fallback if weekly is not present; this puller just downloads — parsing
    happens in clean_data step which the user has not yet authorized.
    """
    if years is None:
        years = list(range(2010, 2024))
    print(f"\n[NCHS-MCOD] Pulling NCHS MCOD Public-Use Files, years={years[0]}-{years[-1]}")
    print("            (Probes 2 W65-W74, 3 V90-V94, 5 X30, 6 L55 source)")
    headers = {"User-Agent":
               "Sharks-Ice-Cream-Research/1.3 (mailto:mr.nathanhumphrey@gmail.com)"}
    results = []
    for year in years:
        url = NCHS_MCOD_URL.format(year=year)
        out_path = RAW_DIR / "nchs_mcod" / f"mort{year}us.zip"
        if dry_run:
            print(f"  DRY: would GET {url}")
            results.append({"year": year, "dry_run": True})
            continue
        # Resume: if file already exists in manifest, skip
        if out_path.exists():
            manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8")) \
                if MANIFEST_PATH.exists() else {"entries": []}
            rel = str(out_path.relative_to(PROJECT_ROOT))
            if any(e.get("local_path") == rel for e in manifest.get("entries", [])):
                print(f"  SKIP NCHS-MCOD {year} (in manifest)")
                continue
        try:
            print(f"  GET {url}")
            r = requests.get(url, headers=headers, timeout=600, stream=True)
            if r.status_code == 404:
                print(f"  NOT-FOUND {year} (year not yet published) — skipping")
                results.append({"year": year, "status": "not_found_404"})
                continue
            r.raise_for_status()
            content = b""
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    content += chunk
            entry = write_with_manifest(
                content, out_path, source_url=url,
                params={"year": year, "dataset": "MCOD_PUF"},
                extra_metadata={"http_status": r.status_code,
                                "content_type": r.headers.get("Content-Type", ""),
                                "probe_uses": ["2_drowning_W65_W74",
                                                "3_boating_V90_V94",
                                                "5_heatstroke_X30",
                                                "6_sunburn_L55"]})
            print(f"  OK NCHS-MCOD {year} {len(content)/1e6:.1f}MB sha={entry['sha256'][:12]}")
            results.append({"year": year, "status": "ok",
                            "size_bytes": len(content), "sha256": entry["sha256"]})
            time.sleep(1.0)
        except Exception as e:
            print(f"  FAIL NCHS-MCOD {year}: {type(e).__name__}: {e}")
            results.append({"year": year, "status": "exception",
                            "error": f"{type(e).__name__}: {e}"})
    return results


# ---------------- Probe 4: FL FWC alligator incidents ----------------

FWC_GATOR_URL = ("https://myfwc.com/wildlifehabitats/wildlife/alligator/"
                  "bite-statistics/")


def pull_fwc_gator(dry_run: bool = False) -> dict:
    """Pull FL FWC alligator bite statistics page (HTML scrape).

    Saves raw HTML to disk; parsing happens in clean_data step (not yet authorized).
    """
    print("\n[FWC-GATOR] Pulling FL FWC alligator bite statistics (Probe 4)")
    if dry_run:
        print(f"  DRY: would GET {FWC_GATOR_URL}")
        return {"url": FWC_GATOR_URL, "dry_run": True}
    headers = {"User-Agent":
               "Sharks-Ice-Cream-Research/1.3 (mailto:mr.nathanhumphrey@gmail.com)"}
    try:
        r = requests.get(FWC_GATOR_URL, headers=headers, timeout=120,
                         allow_redirects=True)
        r.raise_for_status()
        out_path = RAW_DIR / "fwc_gator" / "bite_statistics.html"
        entry = write_with_manifest(
            r.content, out_path, source_url=FWC_GATOR_URL,
            extra_metadata={"http_status": r.status_code,
                            "content_type": r.headers.get("Content-Type", ""),
                            "probe": "4_alligator_positive"})
        print(f"  OK FWC-gator {len(r.content)/1024:.1f}KB sha={entry['sha256'][:12]}")
        return {"status": "ok", "size_bytes": len(r.content),
                "sha256": entry["sha256"]}
    except Exception as e:
        print(f"  FAIL FWC-gator: {type(e).__name__}: {e}")
        return {"status": "exception", "error": f"{type(e).__name__}: {e}"}


# ---------------- Bonus: AU saltie attacks (opportunistic) ----------------

AU_CROC_CARDS = [
    # CrocBITE is the public global database; not maintained as API but their
    # data is published in academic papers. Try the FOI-released NT government
    # incident list as primary AU source.
    ("nt_gov_croc_incidents",
     "https://nt.gov.au/marine/for-all-harvesters/fishing/saltwater-crocodiles"),
]


def pull_au_croc(dry_run: bool = False) -> list:
    """Opportunistic pull of Australian saltwater crocodile incident pages.

    Per v1.3 Change 13: if no usable AU source is pullable, Probe 4 is FL-only.
    This puller saves whatever public pages are accessible; parseability is a
    clean_data concern.
    """
    print("\n[AU-CROC] Opportunistic AU saltie incident pull (Probe 4 cross-substrate)")
    headers = {"User-Agent":
               "Sharks-Ice-Cream-Research/1.3 (mailto:mr.nathanhumphrey@gmail.com)"}
    results = []
    for name, url in AU_CROC_CARDS:
        out_path = RAW_DIR / "au_croc" / f"{name}.html"
        if dry_run:
            print(f"  DRY: would GET {url}")
            results.append({"name": name, "url": url, "dry_run": True})
            continue
        try:
            r = requests.get(url, headers=headers, timeout=120,
                              allow_redirects=True)
            if r.status_code != 200:
                print(f"  FAIL {name}: status {r.status_code}")
                results.append({"name": name, "url": url, "status": "error",
                                "http_status": r.status_code})
                continue
            entry = write_with_manifest(
                r.content, out_path, source_url=url,
                extra_metadata={"http_status": r.status_code,
                                "content_type": r.headers.get("Content-Type", ""),
                                "probe": "4_alligator_AU_cross_substrate",
                                "note": "opportunistic; v1.3 Change 13 acknowledges may not be parseable"})
            print(f"  OK {name} {len(r.content)/1024:.1f}KB")
            results.append({"name": name, "status": "ok",
                            "sha256": entry["sha256"]})
            time.sleep(1.0)
        except Exception as e:
            print(f"  FAIL {name}: {type(e).__name__}: {e}")
            results.append({"name": name, "status": "exception",
                            "error": f"{type(e).__name__}: {e}"})
    return results


# ---------------- Main ----------------

def main():
    parser = argparse.ArgumentParser(
        description="Stage 1b v1.3 probe data pull per PRE_REG_v1.3 §10-§16")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--source",
                        choices=["all", "mcod", "fluview", "wiki",
                                 "trends_ski", "fwc_gator", "au_croc"],
                        default="all")
    parser.add_argument("--years", default="2010-2023",
                        help="NCHS MCOD year range, e.g. 2010-2023")
    parser.add_argument("--ski-regions", default=None,
                        help="Comma-separated ski Trends region names")
    args = parser.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    yr_start, yr_end = [int(s) for s in args.years.split("-")]
    nchs_years = list(range(yr_start, yr_end + 1))
    ski_regions = args.ski_regions.split(",") if args.ski_regions else None

    print("=" * 80)
    print("STAGE 1b: pull_probes per PRE_REG v1.3 §10-§16")
    print(f"  Project root: {PROJECT_ROOT}")
    print(f"  Manifest:     {MANIFEST_PATH}")
    print(f"  Mode:         {'DRY-RUN' if args.dry_run else 'LIVE'}")
    print(f"  Source:       {args.source}")
    print("=" * 80)

    summary = {}
    if args.source in ("all", "fluview"):
        summary["fluview"] = pull_fluview(dry_run=args.dry_run)
    if args.source in ("all", "wiki"):
        summary["wiki"] = pull_wikipedia_pageviews(dry_run=args.dry_run)
    if args.source in ("all", "mcod"):
        summary["mcod"] = pull_nchs_mcod(years=nchs_years, dry_run=args.dry_run)
    if args.source in ("all", "fwc_gator"):
        summary["fwc_gator"] = pull_fwc_gator(dry_run=args.dry_run)
    if args.source in ("all", "au_croc"):
        summary["au_croc"] = pull_au_croc(dry_run=args.dry_run)
    if args.source in ("all", "trends_ski"):
        summary["trends_ski"] = pull_ski_trends(dry_run=args.dry_run,
                                                 regions_filter=ski_regions)

    print("\n" + "=" * 80)
    print("v1.3 PULL SUMMARY")
    print("=" * 80)
    for src, res in summary.items():
        if isinstance(res, list):
            ok = sum(1 for r in res if r.get("status") == "ok")
            fail = sum(1 for r in res
                        if r.get("status") and r.get("status") != "ok"
                        and not r.get("dry_run"))
            dry = sum(1 for r in res if r.get("dry_run"))
            print(f"  {src:15s} ok={ok}  fail={fail}  dry={dry}  total={len(res)}")
        else:
            print(f"  {src:15s} {res.get('status', 'unknown')}")
    print(f"\nManifest: {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
