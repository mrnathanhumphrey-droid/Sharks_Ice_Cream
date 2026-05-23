# Sharks × Ice Cream — Peak-Phase Offset Diagnostic

A pre-registered analysis of the shark-attack / ice-cream-search-interest pair, plus a multi-iteration characterization of peak-phase offset as a confound diagnostic.

**Author:** Nathan Humphrey (independent)
**Status:** Through v1.6 dig (2026-05-23). Paper drafting is the author's lane; this repository contains the pipeline, pre-registrations, walk-backs, results, and figures.

---

## Headline result

In Florida, the annual peak week of ice-cream-related Google search interest precedes the annual peak week of shark attacks by **Δ̄ = +6.29 weeks** (95% bootstrap CI [+2.86, +9.43]), with 86% of qualifying years showing positive Δ (n=7, 2010-2024 excluding 2020). The disposition is **SUPPORTED** under the pre-registered v1.0 §5.4 gate. LOOCV-stable (no single year flips the disposition).

The result is mechanistically interpretable as a temperature-confound with two different lag pathways: ambient temperature drives ice-cream search interest on a sub-weekly latency, while water-temperature thermal mass + school-calendar effects push beach attendance — and the shark-human encounter rate that follows it — into late July and early August.

---

## Pre-registration history

All four iteration documents are committed in this repo. Each locks predictions before the analysis it covers fires.

| Doc | Date | Scope | Verdict |
|---|---|---|---|
| [PRE_REG_v1.0.md](PRE_REG_v1.0.md) | 2026-05-19 | 6 US coastal regions + 2 substrate-ablation controls (AK, El Paso DMA) | FL SUPPORTED |
| [PRE_REG_v1.1_redline.md](PRE_REG_v1.1_redline.md) | 2026-05-19 | ISAF→GSAF source swap; USDA validation drop | carries v1.0 verdict |
| [PRE_REG_v1.2_redline.md](PRE_REG_v1.2_redline.md) | 2026-05-20 | 23-region expansion (6 US + 7 AU + 3 ZA + 1 NZ) + SH focal-window | FL SUPPORTED; cross-region thin |
| [PRE_REG_v1.3_redline.md](PRE_REG_v1.3_redline.md) | 2026-05-23 | 8-probe calibration suite (3 classes, METHOD_VALIDATED gate) | METHOD_REFUTED under strict gate |
| [PRE_REG_v1.4_redline.md](PRE_REG_v1.4_redline.md) | 2026-05-23 | Sensitivity-envelope: resolution, Trends-source, reference-ablation, LOOCV, Tier 2 state-level | Mostly PASS; tier 2 DATA_UNAVAILABLE; reference-stability hypothesis advanced |
| [PRE_REG_v1.5_redline.md](PRE_REG_v1.5_redline.md) | 2026-05-23 | Test of v1.4 reference-stability hypothesis | V1.4_HYPOTHESIS_REFUTED; structural claim adopted |
| [PRE_REG_v1.6_redline.md](PRE_REG_v1.6_redline.md) | 2026-05-23 | Empirical peak-month variance + cross-source Probe 7 robustness | L_PARTIAL; K SOURCE_CONCORDANT |
| [PRE_REG_v1.7_redline.md](PRE_REG_v1.7_redline.md) | 2026-05-23 | Parameter sensitivity (smoothing window, focal boundary, min-count) | **scoped, not executed** — future work |

`walk_back.md` carries 14 entries documenting every post-lock pipeline-implementation decision, with timestamps and rationale.

---

## Diagnostic operating envelope (v1.0–v1.6 consolidated)

| Axis | Status |
|---|---|
| Weekly resolution, state-matched reference | **Works** — sharks SUPPORTED, flu + ski ANTI_PHASE_PASSED, LOOCV stable |
| Monthly resolution, probe peak-month varies year-over-year | **Works** — v1.4 A1 sharks-monthly +7.73 wk; A2 flu-monthly -21.34 wk |
| Monthly resolution, probe and reference both peak in same calendar month with low variance | **Structurally cannot discriminate** — v1.3 monthly MCOD probes (drowning, boating, heatstroke, sunburn) all peak July with σ_mo < 0.6; reference choice does not rescue (v1.5) |
| Sign discipline | **Confirmed** — C1, C2, C3 reference-ablation all passed in v1.4 |
| Reference-source magnitude robustness | **Mixed** — Google Trends and Wikipedia agree on sign and gate; magnitudes differ by ~2.5 wk for anti-phase probes |
| Single-year sensitivity | **Stable** — LOOCV passes for all 3 weekly probes (sharks, flu, ski) |
| Cross-source anti-phase robustness | **Confirmed** — v1.6 K: CDC flu mortality Δ̄=-23.11 wk vs Probe 7 ILINet -25.20 wk; diff +2.09 wk within ±3 wk gate (SOURCE_CONCORDANT) |
| Weekly negative-control discrimination test | **Untested** — public weekly state-level drowning/heatstroke data not accessible (v1.4 §2D + walk_back.md Entry 13) |

---

## Pipeline structure

The full pipeline lives in `src/`. Run order, with each module's role:

```
src/pull_data.py            # v1.0-v1.2 raw pull (Trends + GSAF + NOAA + USDA)
src/pull_probes.py          # v1.3 raw pull (NCHS MCOD + FluView + Wiki + ski + FWC + AU croc)
src/pull_state_vital.py     # v1.4 §2D Tier 2 attempt (CDC weekly state-cause + FL DOH + CA)

src/clean_data.py           # v1.0-v1.2 ISO-week aggregation

src/peak_phase.py           # v1.0 §5.1 + §5.2: peak ID + Δ_y per region per year
src/bootstrap.py            # v1.0 §5.3 + §5.4: aggregate stats + disposition
src/robustness.py           # v1.0 §6: within-stratum + COVID sensitivity
src/figures.py              # fig1, fig2, fig3, fig_alaska_elpaso
src/report.py               # results/report.md assembly

src/v1_3_probes.py          # v1.3 calibration suite end-to-end
src/v1_3_calibration_figure.py  # fig4_calibration.png
src/v1_4_dig.py             # v1.4 sensitivity-envelope characterization
src/v1_5_dig.py             # v1.5 reference-stability hypothesis test
src/v1_6_dig.py             # v1.6 peak-month variance + cross-source robustness

src/smoke_test_v1_2.py      # v1.2 region inclusion smoke test
```

End-to-end runtime: under 30 minutes for v1.0-v1.2; v1.3 adds ~5-10 minutes for NCHS MCOD parsing (1.6 GB across 14 years); v1.4-v1.6 are fast (uses cached data).

---

## Data layout

```
data/raw/
  trends/              # 26 region CSVs (US-state + AU/ZA/NZ + DMAs)
  trends_ski/          # 3 region CSVs (US national + CO + UT)
  sharks_gsaf/         # GSAF full spreadsheet
  noaa/                # GHCN-D per-state per-year JSONs
  nchs_mcod/           # 14 year zips (mort2010us.zip ... mort2023us.zip)
  fluview/             # Delphi Epidata national + HHS4
  wiki_pageviews/      # Wikimedia REST API per-article daily
  cdc_weekly_causes/   # data.cdc.gov weekly state-cause (v1.4 Tier 2 pull)

data/clean/
  trends_weekly.parquet
  sharks_gsaf_weekly.parquet
  noaa_weekly.parquet
  probes_monthly_mcod.parquet  # v1.3 MCOD-derived monthly counts per cause group

results/
  peak_phase.csv               # v1.0 §5.2 output
  aggregate_statistics.csv     # v1.0 §5.3 + §5.4
  dispositions.json
  robustness.json              # v1.0 §6
  report.md                    # v1.0-v1.2 assembly
  smoke_test_v1_2.{md,json}    # v1.2 inclusion smoke test
  v1_3_probe_deltas.csv
  v1_3_probe_dispositions.csv
  v1_3_dispositions.json
  v1_3_report.md
  v1_4_dig_results.json
  v1_4_report.md
  v1_5_dig_results.json
  v1_5_report.md
  v1_6_dig_results.json

figures/
  fig1_peak_phase_panels_nh.png     # v1.2 NH headline diagnostic
  fig1_peak_phase_panels_sh.png     # v1.2 SH companion
  fig2_delta_distribution.png       # per-season Δ distribution
  fig3_within_stratum_collapse.png  # §6.2 mechanism check
  fig_alaska_elpaso_controls.png    # H2 + H3 substrate-ablation panels
  fig4_calibration.png              # v1.3 8-probe calibration scatter
```

---

## Reproducibility

- All raw data is logged with SHA-256 hash, retrieval timestamp, source URL, and query parameters in `manifest.json` (~140 entries).
- All random seeds are fixed (seed=2026 across the bootstrap + permutation null + analyses).
- The full v1.0-v1.6 chain re-runs deterministically from clean data.
- `walk_back.md` (14 entries) records every post-lock pipeline-implementation decision.

### Dependencies

- Python 3.12
- `pandas`, `numpy`, `requests`, `pytrends`
- `zipfile-deflate64==0.2.0` — required for NCHS MCOD 2020+ Deflate64 compression (walk_back.md Entry 12)
- `matplotlib` for figures
- `.env` file holding `NOAA_API_TOKEN` (gitignored)

---

## Publication intent

Target venue per pre-registration §10: *The American Statistician* (primary), *Significance* (secondary), *Chance* (tertiary). arXiv `stat.ME` preprint concurrent with submission.

Paper drafting is in progress separately; this repository is the underlying research artifact.

---

## License

Code: MIT.
Data: per source license (NCHS PUF public domain; GSAF publicly downloadable; Google Trends results from public web service; Wikimedia CC-BY-SA; FluView/CDC public domain).

---

## Citation

(To be assigned at preprint.)
