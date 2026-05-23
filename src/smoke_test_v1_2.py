"""Smoke-test for proposed v1.2 region expansion.

Probes BEFORE committing v1.2 redline:
  1. Google Trends — pull 2023 only for each candidate sub-region code
     (validates geo code, weekly resolution, non-zero search volume)
  2. NOAA GHCN-D — metadata-only call per new US state (station count check)

GSAF region counts already computed inline (file already on disk).

Output:
  results/smoke_test_v1_2.json — machine-readable
  results/smoke_test_v1_2.md   — table summary
"""
from __future__ import annotations

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.pull_data import load_env, NOAA_CDO_BASE  # type: ignore

sys.stdout.reconfigure(encoding="utf-8")

PROJECT = Path(r"D:/Sharks Ice Cream")
RESULTS = PROJECT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

# Candidate regions filtered by GSAF n>=3 (already verified separately)
# Format: (name, trends_geo_code, gsaf_n, group, country_filter, state_filter_substr)
TRENDS_CANDIDATES = [
    # US new (Atlantic / Gulf / Pacific not already in v1.0)
    ("new_york",         "US-NY", 15, "us_atlantic",  "USA",          "new york"),
    ("new_jersey",       "US-NJ",  5, "us_atlantic",  "USA",          "new jersey"),
    ("massachusetts",    "US-MA",  4, "us_atlantic",  "USA",          "massachusetts"),
    ("alabama",          "US-AL",  6, "us_gulf",      "USA",          "alabama"),
    ("louisiana",        "US-LA",  4, "us_gulf",      "USA",          "louisiana"),
    ("oregon",           "US-OR", 10, "us_pacific",   "USA",          "oregon"),
    # AU (state-level)
    ("au_new_south_wales",  "AU-NSW", 102, "au", "AUSTRALIA", "new south wales"),
    ("au_western_australia","AU-WA",   97, "au", "AUSTRALIA", "western australia"),
    ("au_queensland",       "AU-QLD",  50, "au", "AUSTRALIA", "queensland"),
    ("au_south_australia",  "AU-SA",   20, "au", "AUSTRALIA", "south australia"),
    ("au_victoria",         "AU-VIC",  17, "au", "AUSTRALIA", "victoria"),
    ("au_tasmania",         "AU-TAS",   5, "au", "AUSTRALIA", "tasmania"),
    ("au_northern_territory","AU-NT",   3, "au", "AUSTRALIA", "northern territory"),
    # ZA (province-level)
    ("za_western_cape",     "ZA-WC", 24, "za", "SOUTH AFRICA", "western cape"),
    ("za_eastern_cape",     "ZA-EC", 25, "za", "SOUTH AFRICA", "eastern cape"),
    ("za_kwazulu_natal",    "ZA-KZN", 8, "za", "SOUTH AFRICA", "kwazulu"),
    # NZ — country-level (sub-island also has data, n>=10 each)
    ("nz",                  "NZ",    23, "nz", "NEW ZEALAND", None),
]

# NOAA new US states (only US gets NOAA in v1.2; international uses
# country-level temperature only as US-secondary per v1.1)
NOAA_NEW_STATES = {
    "new_york":      "36",
    "new_jersey":    "34",
    "massachusetts": "25",
    "alabama":       "01",
    "louisiana":     "22",
    "oregon":        "41",
}


def probe_trends_one_year(name: str, geo: str, year: int = 2023) -> dict:
    """Single-year Trends pull. Returns status dict."""
    import urllib3.util.retry as _retry_mod
    _orig = _retry_mod.Retry.__init__
    def _patched(self, *args, **kwargs):
        if "method_whitelist" in kwargs:
            kwargs["allowed_methods"] = kwargs.pop("method_whitelist")
        return _orig(self, *args, **kwargs)
    _retry_mod.Retry.__init__ = _patched

    from pytrends.request import TrendReq
    try:
        py = TrendReq(hl="en-US", tz=360, retries=2, backoff_factor=0.5,
                      timeout=(15, 30))
    except Exception as e:
        return {"name": name, "geo": geo, "status": "init_fail", "error": str(e)}

    tf = f"{year}-01-01 {year}-12-31"
    tries = 0
    sleep = 5.0
    while tries < 3:
        tries += 1
        try:
            py.build_payload(["ice cream"], cat=0, timeframe=tf, geo=geo, gprop="")
            df = py.interest_over_time()
            if df is None or len(df) == 0:
                return {"name": name, "geo": geo, "status": "empty",
                        "n_weeks": 0, "max_value": 0, "mean_value": 0}
            vals = df["ice cream"].astype(float)
            n_weeks = len(vals)
            max_v = float(vals.max())
            mean_v = float(vals.mean())
            n_nonzero = int((vals > 0).sum())
            # Verify weekly resolution: 2023 should give ~52 rows
            resolution_ok = 45 <= n_weeks <= 55
            return {
                "name": name, "geo": geo, "status": "ok",
                "n_weeks": n_weeks, "max_value": max_v, "mean_value": mean_v,
                "n_nonzero_weeks": n_nonzero,
                "resolution_ok": resolution_ok,
            }
        except Exception as e:
            err = type(e).__name__
            msg = str(e)
            if "429" in msg or "TooMany" in msg:
                sleep = min(120, sleep * 2)
                time.sleep(sleep)
                continue
            return {"name": name, "geo": geo, "status": "error",
                    "error_type": err, "error": msg[:200]}
    return {"name": name, "geo": geo, "status": "retries_exhausted"}


def probe_noaa_state(state_name: str, fips: str) -> dict:
    """NOAA station+record count for state (2023 only, metadata-style)."""
    env = load_env()
    token = env.get("NOAA_API_TOKEN")
    if not token:
        return {"state": state_name, "status": "no_token"}
    headers = {"token": token}
    params = {
        "datasetid": "GHCND",
        "locationid": f"FIPS:{fips}",
        "datatypeid": "TAVG",
        "startdate": "2023-01-01",
        "enddate": "2023-12-31",
        "units": "standard",
        "limit": 1,  # metadata only
    }
    try:
        r = requests.get(f"{NOAA_CDO_BASE}/data", headers=headers,
                         params=params, timeout=60)
        if r.status_code != 200:
            return {"state": state_name, "fips": fips, "status": "http_error",
                    "http": r.status_code, "msg": r.text[:200]}
        j = r.json()
        meta = j.get("metadata", {})
        rcount = meta.get("resultset", {}).get("count", 0)
        pages_est = (rcount + 999) // 1000
        return {"state": state_name, "fips": fips, "status": "ok",
                "n_records_2023": rcount,
                "estimated_pages_per_year": pages_est,
                "estimated_total_pages_15yr": pages_est * 15}
    except Exception as e:
        return {"state": state_name, "fips": fips, "status": "exception",
                "error": f"{type(e).__name__}: {e}"}


def main():
    print("=" * 80)
    print("SMOKE TEST: v1.2 region expansion feasibility")
    print(f"Timestamp: {datetime.now(timezone.utc).isoformat()}")
    print("=" * 80)

    out = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "gsaf_counts": [{"name": n, "geo": g, "gsaf_n_unprovoked_2010_2024": c,
                          "group": grp}
                          for (n, g, c, grp, _co, _st) in TRENDS_CANDIDATES],
        "trends_probes": [],
        "noaa_probes": [],
    }

    print("\n--- Trends probes (2023 single-year per candidate) ---")
    for (name, geo, gsaf_n, grp, _co, _st) in TRENDS_CANDIDATES:
        print(f"  Probing {name:25s} {geo:8s} (gsaf n={gsaf_n})...", end=" ", flush=True)
        res = probe_trends_one_year(name, geo, year=2023)
        res["gsaf_n"] = gsaf_n
        res["group"] = grp
        out["trends_probes"].append(res)
        if res["status"] == "ok":
            print(f"OK n_weeks={res['n_weeks']} max={res['max_value']:.0f} "
                  f"mean={res['mean_value']:.1f} nonzero={res['n_nonzero_weeks']}")
        else:
            print(f"STATUS={res['status']} {res.get('error', '')[:80]}")
        time.sleep(3)

    print("\n--- NOAA probes (2023 station-record count per new US state) ---")
    for state_name, fips in NOAA_NEW_STATES.items():
        print(f"  Probing NOAA {state_name:20s} FIPS:{fips}...", end=" ", flush=True)
        res = probe_noaa_state(state_name, fips)
        out["noaa_probes"].append(res)
        if res["status"] == "ok":
            print(f"OK n_records_2023={res['n_records_2023']} "
                  f"est_pages/yr={res['estimated_pages_per_year']}")
        else:
            print(f"STATUS={res['status']}")
        time.sleep(0.5)

    # Decision table
    print("\n" + "=" * 80)
    print("INCLUSION DECISIONS (per v1.2 pre-committed rules)")
    print("=" * 80)
    decisions = []
    for probe in out["trends_probes"]:
        name = probe["name"]
        gsaf_ok = probe["gsaf_n"] >= 3
        trends_ok = probe["status"] == "ok" and probe.get("resolution_ok", False) \
                    and probe.get("n_nonzero_weeks", 0) >= 26  # ≥half year non-zero
        include = gsaf_ok and trends_ok
        reason_bits = []
        if not gsaf_ok:
            reason_bits.append(f"gsaf_n={probe['gsaf_n']}<3")
        if probe["status"] != "ok":
            reason_bits.append(f"trends={probe['status']}")
        elif not probe.get("resolution_ok"):
            reason_bits.append(f"resolution_n={probe['n_weeks']}")
        elif probe.get("n_nonzero_weeks", 0) < 26:
            reason_bits.append(f"low_volume nonzero={probe.get('n_nonzero_weeks')}")
        decisions.append({
            "name": name, "geo": probe["geo"], "group": probe["group"],
            "gsaf_n": probe["gsaf_n"],
            "trends_status": probe["status"],
            "n_weeks": probe.get("n_weeks", 0),
            "n_nonzero": probe.get("n_nonzero_weeks", 0),
            "max_value": probe.get("max_value", 0),
            "mean_value": probe.get("mean_value", 0),
            "include": include,
            "drop_reason": "; ".join(reason_bits) if not include else "",
        })

    out["decisions"] = decisions

    # Markdown summary
    md_lines = [
        "# v1.2 Smoke Test — Region Expansion Feasibility",
        "",
        f"Timestamp (UTC): {out['timestamp_utc']}",
        "",
        "## Inclusion rule (pre-committed)",
        "Region included in v1.2 if AND only if:",
        "  - GSAF n(unprovoked 2010-2024) ≥ 3",
        "  - Trends 2023 single-year probe returns weekly resolution (45-55 rows)",
        "  - Trends 2023 has ≥26 non-zero weeks (search-volume sufficiency)",
        "",
        "## Decisions",
        "",
        "| Region | Geo | Group | GSAF n | Trends | n_wk | nonzero | max | mean | INCLUDE | Drop reason |",
        "|---|---|---|---:|---|---:|---:|---:|---:|---|---|",
    ]
    for d in decisions:
        md_lines.append(
            f"| {d['name']} | {d['geo']} | {d['group']} | {d['gsaf_n']} | "
            f"{d['trends_status']} | {d['n_weeks']} | {d['n_nonzero']} | "
            f"{d['max_value']:.0f} | {d['mean_value']:.1f} | "
            f"{'✓' if d['include'] else '✗'} | {d['drop_reason']} |"
        )
    md_lines.append("")
    md_lines.append("## NOAA new US states")
    md_lines.append("")
    md_lines.append("| State | FIPS | Status | Records 2023 | Est pages/yr | Est total pages 15y |")
    md_lines.append("|---|---|---|---:|---:|---:|")
    for n in out["noaa_probes"]:
        if n["status"] == "ok":
            md_lines.append(f"| {n['state']} | {n['fips']} | ok | "
                            f"{n['n_records_2023']} | "
                            f"{n['estimated_pages_per_year']} | "
                            f"{n['estimated_total_pages_15yr']} |")
        else:
            md_lines.append(f"| {n['state']} | {n['fips']} | {n['status']} | - | - | - |")
    md_lines.append("")

    # Summary by group
    md_lines.append("## Group summary")
    md_lines.append("")
    md_lines.append("| Group | Candidates | Included | Dropped |")
    md_lines.append("|---|---:|---:|---:|")
    for grp in sorted(set(d["group"] for d in decisions)):
        gd = [d for d in decisions if d["group"] == grp]
        inc = sum(1 for d in gd if d["include"])
        md_lines.append(f"| {grp} | {len(gd)} | {inc} | {len(gd) - inc} |")
    md_lines.append("")

    inc_total = sum(1 for d in decisions if d["include"])
    md_lines.append(f"**Total candidate regions: {len(decisions)}**")
    md_lines.append(f"**Total included for v1.2: {inc_total}**")
    md_lines.append(f"**Total dropped: {len(decisions) - inc_total}**")
    md_lines.append("")

    (RESULTS / "smoke_test_v1_2.json").write_text(
        json.dumps(out, indent=2), encoding="utf-8")
    (RESULTS / "smoke_test_v1_2.md").write_text(
        "\n".join(md_lines), encoding="utf-8")

    print(f"\nWrote {RESULTS / 'smoke_test_v1_2.json'}")
    print(f"Wrote {RESULTS / 'smoke_test_v1_2.md'}")
    print(f"\nSummary: {inc_total}/{len(decisions)} regions pass smoke test")


if __name__ == "__main__":
    main()
