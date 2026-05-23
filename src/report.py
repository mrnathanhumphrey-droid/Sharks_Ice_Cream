"""Stage 7: assemble single summary report in markdown.

Output: results/report.md
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(r"D:/Sharks Ice Cream")
RESULTS = PROJECT_ROOT / "results"
REPORT_PATH = RESULTS / "report.md"


def main():
    print("=" * 80)
    print("STAGE 7: summary report")
    print("=" * 80)

    # Load all results
    agg = pd.read_csv(RESULTS / "aggregate_statistics.csv") \
            if (RESULTS / "aggregate_statistics.csv").exists() else None
    with open(RESULTS / "dispositions.json") as f:
        disps = json.load(f) if (RESULTS / "dispositions.json").exists() else {}
    rob = {}
    if (RESULTS / "robustness.json").exists():
        with open(RESULTS / "robustness.json") as f:
            rob = json.load(f)
    manifest_path = PROJECT_ROOT / "manifest.json"
    n_pulls = 0
    if manifest_path.exists():
        with open(manifest_path) as f:
            mf = json.load(f)
            n_pulls = len(mf.get("entries", []))

    md = []
    md.append("# Pipeline Summary Report\n")
    md.append(f"**Generated:** {datetime.now().isoformat(timespec='seconds')}\n")
    md.append(f"**Manifest entries (raw data files):** {n_pulls}\n")
    md.append("\n**Per PRE_REG v1.0 + v1.1 + v1.2 redlines** "
                "(see `PRE_REG_v1.0.md`, `PRE_REG_v1.1_redline.md`, `PRE_REG_v1.2_redline.md`).\n")
    md.append("\n---\n\n")
    md.append("## §5.3 Aggregate statistics + §5.4 dispositions (H1 primary)\n\n")
    if agg is not None and len(agg) > 0:
        # Restrict to GSAF primary per v1.1
        gsaf_only = agg[agg["shark_source"] == "gsaf"].copy()
        # Hemisphere annotation per v1.2
        SH = {"au_new_south_wales", "au_western_australia", "au_queensland",
              "au_south_australia", "au_victoria", "au_tasmania",
              "au_northern_territory", "za_western_cape", "za_eastern_cape",
              "za_kwazulu_natal", "nz"}
        gsaf_only["hemisphere"] = gsaf_only["region"].apply(
            lambda r: "SH" if r in SH else "NH")
        cols = ["region", "hemisphere", "n", "mean_delta_weeks",
                  "median_delta_weeks", "std_delta_weeks",
                  "ci_low_95", "ci_high_95", "frac_positive", "disposition_H1"]
        existing = [c for c in cols if c in gsaf_only.columns]
        gsaf_only = (gsaf_only.sort_values(["hemisphere", "region"])
                     [existing].round(3))
        md.append(gsaf_only.to_markdown(index=False))
        md.append("\n\n")
        # Disposition tally
        if "disposition_H1" in gsaf_only.columns:
            tally = gsaf_only["disposition_H1"].value_counts().to_dict()
            md.append(f"**Disposition tally (GSAF primary):** {tally}\n\n")
    else:
        md.append("_no aggregate_statistics.csv found_\n\n")

    md.append("## §6.1 Source-swap robustness (GSAF ↔ ISAF)\n\n")
    sw = rob.get("section_6_1_source_swap", {})
    if sw.get("status") == "deferred":
        md.append(f"**Status:** DEFERRED — {sw.get('reason', '')}\n\n")
    elif sw.get("status") == "computed":
        md.append(f"n_pairs={sw['n_pairs']}, exact agreement {sw['agreement_exact']:.3f}, "
                    f"within-1-week {sw['agreement_within_1_week']:.3f}, "
                    f"Cohen κ = {sw['cohen_kappa']:.3f}\n\n")
    else:
        md.append(f"_status: {sw.get('status', 'unknown')}_\n\n")

    md.append("## §6.2 Within-stratum correlation (temp-bin controlled)\n\n")
    sec62 = rob.get("section_6_2_within_stratum_correlation", {})
    summary_table = []
    for k, v in sec62.get("within_stratum", {}).items():
        if k.endswith("_summary"):
            summary_table.append({
                "region": k[:-len("_summary")],
                "uncond_r": v["uncond_r"],
                "within_mean_r": v["mean_within_r_weighted"],
                "delta_r": v["delta_uncond_minus_within"],
                "n_bins": v["n_bins_with_data"],
            })
    if summary_table:
        df = pd.DataFrame(summary_table).round(3)
        md.append(df.to_markdown(index=False))
        md.append("\n\nPositive `delta_r` = confound-induced inflation collapses under "
                   "temperature stratification (mechanism confirmation per pre-reg expectation).\n\n")
    else:
        md.append("_no within-stratum summary_\n\n")

    md.append("## §6.3 COVID sensitivity (2020 included)\n\n")
    sec63 = rob.get("section_6_3_covid_sensitivity", {})
    if sec63:
        rows = []
        for region, v in sec63.items():
            rows.append({"region": region, **v})
        df = pd.DataFrame(rows).round(3)
        md.append(df.to_markdown(index=False))
        md.append("\n")
    else:
        md.append("_no §6.3 results_\n\n")

    md.append("\n## Files\n")
    md.append("- `results/peak_phase.csv` — per (region, year, source) phase offset table\n")
    md.append("- `results/aggregate_statistics.csv` — per-region §5.3 statistics\n")
    md.append("- `results/dispositions.json` — H1 dispositions (SUPPORTED/PARTIAL/REFUTED per region)\n")
    md.append("- `results/robustness.json` — §6 outputs\n")
    md.append("- `figures/fig1_peak_phase_panels_nh.png` — NH headline diagnostic\n")
    md.append("- `figures/fig1_peak_phase_panels_sh.png` — SH companion diagnostic (v1.2 Change 6)\n")
    md.append("- `figures/fig2_delta_distribution.png` — per-season Δ distribution (NH+SH, hemisphere-separated)\n")
    md.append("- `figures/fig3_within_stratum_collapse.png` — §6.2 collapse visualization\n")
    md.append("- `figures/fig_alaska_elpaso_controls.png` — H2 + H3 substrate-ablation panels\n")
    md.append("- `manifest.json` — SHA-256 + retrieval log per raw file (pre-reg §3.5)\n")

    REPORT_PATH.write_text("\n".join(md), encoding="utf-8")
    print(f"  Wrote {REPORT_PATH}")
    print()
    print("Report preview:")
    print(REPORT_PATH.read_text(encoding="utf-8")[:2000])


if __name__ == "__main__":
    main()
