"""v1.4 Tier 2: state-level weekly mortality pull attempts.

Targets: FL, CA, TX weekly drowning + heatstroke deaths by cause. Most state
vital stats publish monthly or annual; this puller attempts known public APIs
and logs DATA_UNAVAILABLE where weekly is not present.

Also attempts CDC NCHS Provisional Weekly Counts at data.cdc.gov SODA API:
  - "Weekly Counts of Deaths by State and Select Causes, 2014-2019" (muzy-jte6)
  - "Weekly Counts of Deaths by State and Select Causes, 2020-2023" (9bhg-hcku)

These datasets are weekly + state but cause groups are aggregated (e.g.,
"Septicemia", "Heart disease"). Drowning/heatstroke are likely buried inside
"Accidents (V01-X59)" rather than broken out. The puller logs what cause
columns are present; clean_data step (post-pull) decides usability.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")

from pull_data import (
    PROJECT_ROOT, RAW_DIR, MANIFEST_PATH,
    sha256_of, update_manifest, write_with_manifest,
)

HEADERS = {"User-Agent":
           "Sharks-Ice-Cream-Research/1.4 (mailto:mr.nathanhumphrey@gmail.com)"}


def pull_cdc_weekly_select_causes() -> list:
    """Pull CDC NCHS weekly counts of deaths by state and select causes.

    Two datasets cover 2014-2019 and 2020-2023. SODA API max 50k rows per
    request; both datasets are under that limit.
    """
    print("\n[CDC-WEEKLY] Pulling weekly counts of deaths by state + select causes")
    results = []
    datasets = [
        ("weekly_2014_2019",
         "https://data.cdc.gov/resource/muzy-jte6.json?$limit=50000"),
        ("weekly_2020_2023",
         "https://data.cdc.gov/resource/3yf8-kanr.json?$limit=50000"),
    ]
    for name, url in datasets:
        out_path = RAW_DIR / "cdc_weekly_causes" / f"{name}.json"
        print(f"  GET {url}")
        try:
            r = requests.get(url, headers=HEADERS, timeout=120)
            if r.status_code != 200:
                print(f"  FAIL {name}: status {r.status_code}")
                results.append({"name": name, "status": "error",
                                "http_status": r.status_code})
                continue
            j = r.json()
            n_rows = len(j)
            cols = sorted(set().union(*(d.keys() for d in j[:100])))
            entry = write_with_manifest(
                r.content, out_path, source_url=url,
                extra_metadata={"http_status": r.status_code,
                                "n_rows": n_rows,
                                "columns_first_100_rows": cols,
                                "probe": "v1.4_tier2_weekly_state_mortality"})
            print(f"  OK {name} n_rows={n_rows} cols={len(cols)}")
            print(f"     sample columns: {cols[:20]}")
            results.append({"name": name, "status": "ok",
                            "n_rows": n_rows, "cols": cols,
                            "sha256": entry["sha256"]})
            time.sleep(0.5)
        except Exception as e:
            print(f"  FAIL {name}: {type(e).__name__}: {e}")
            results.append({"name": name, "status": "exception",
                            "error": f"{type(e).__name__}: {e}"})
    return results


def pull_fl_doh_drowning() -> dict:
    """Attempt FL Department of Health weekly drowning data.

    FLHealthCHARTS publishes incident counts but not via clean API. We try
    the FDOH open data portal and log whatever we find.
    """
    print("\n[FL-DOH] Attempting FL Department of Health drowning data")
    # Florida Open Data: try the DOH dataset listing
    candidates = [
        "https://opendata.arcgis.com/datasets/florida-drowning-incidents.json",
        "https://opendata.arcgis.com/datasets/florida-drowning-prevention.json",
    ]
    for url in candidates:
        try:
            r = requests.get(url, headers=HEADERS, timeout=60)
            if r.status_code == 200:
                out = RAW_DIR / "fl_doh" / f"{url.rsplit('/', 1)[-1]}"
                entry = write_with_manifest(
                    r.content, out, source_url=url,
                    extra_metadata={"http_status": r.status_code,
                                    "note": "FL DOH speculative pull"})
                return {"url": url, "status": "ok",
                        "size_bytes": len(r.content),
                        "sha256": entry["sha256"]}
            else:
                print(f"  {url} → {r.status_code}")
        except Exception as e:
            print(f"  {url} → {type(e).__name__}")
    return {"status": "not_found", "note": "no FL DOH endpoint pulled"}


def pull_ca_open_data() -> dict:
    """Attempt California Open Data weekly mortality."""
    print("\n[CA-OPEN] Attempting CA Open Data weekly mortality")
    # California Department of Public Health publishes weekly deaths
    candidates = [
        "https://data.chhs.ca.gov/api/3/action/datastore_search?resource_id=8e9e0d7a-c41a-4bc5-9d24-c1c9f3a5e8a8&limit=50000",
        "https://data.ca.gov/api/3/action/package_search?q=weekly%20death",
    ]
    for url in candidates:
        try:
            r = requests.get(url, headers=HEADERS, timeout=60)
            if r.status_code == 200:
                out = RAW_DIR / "ca_open" / f"{url[:60].replace('/', '_').replace(':', '_')}.json"
                entry = write_with_manifest(
                    r.content, out, source_url=url,
                    extra_metadata={"http_status": r.status_code,
                                    "note": "CA speculative pull"})
                return {"url": url, "status": "ok",
                        "size_bytes": len(r.content),
                        "sha256": entry["sha256"]}
            else:
                print(f"  {url[:80]} → {r.status_code}")
        except Exception as e:
            print(f"  {url[:80]} → {type(e).__name__}")
    return {"status": "not_found", "note": "no CA endpoint pulled"}


def main():
    print("=" * 80)
    print("v1.4 TIER 2: state-level weekly mortality pull attempts")
    print("=" * 80)
    summary = {
        "cdc_weekly": pull_cdc_weekly_select_causes(),
        "fl_doh": pull_fl_doh_drowning(),
        "ca_open": pull_ca_open_data(),
    }
    print("\nDONE — see manifest entries for pulled files. clean_data step decides usability.")
    print(f"\nSummary: {json.dumps({k: (len(v) if isinstance(v, list) else v.get('status', '?')) for k, v in summary.items()}, indent=2)}")


if __name__ == "__main__":
    main()
