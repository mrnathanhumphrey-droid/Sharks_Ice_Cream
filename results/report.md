# Pipeline Summary Report

**Generated:** 2026-05-23T15:34:21

**Manifest entries (raw data files):** 267


**Per PRE_REG v1.0 + v1.1 + v1.2 redlines** (see `PRE_REG_v1.0.md`, `PRE_REG_v1.1_redline.md`, `PRE_REG_v1.2_redline.md`).


---


## §5.3 Aggregate statistics + §5.4 dispositions (H1 primary)


| region                | hemisphere   |   n |   mean_delta_weeks |   median_delta_weeks |   std_delta_weeks |   ci_low_95 |   ci_high_95 |   frac_positive | disposition_H1   |
|:----------------------|:-------------|----:|-------------------:|---------------------:|------------------:|------------:|-------------:|----------------:|:-----------------|
| alabama               | NH           |   0 |            nan     |                nan   |           nan     |     nan     |      nan     |         nan     | nan              |
| california            | NH           |   3 |             -1.333 |                 -2   |             7.024 |      -8     |        6     |           0.333 | REFUTED          |
| florida               | NH           |   7 |              6.286 |                  9   |             4.855 |       2.857 |        9.429 |           0.857 | SUPPORTED        |
| georgia               | NH           |   0 |            nan     |                nan   |           nan     |     nan     |      nan     |         nan     | nan              |
| louisiana             | NH           |   0 |            nan     |                nan   |           nan     |     nan     |      nan     |         nan     | nan              |
| massachusetts         | NH           |   0 |            nan     |                nan   |           nan     |     nan     |      nan     |         nan     | nan              |
| new_jersey            | NH           |   0 |            nan     |                nan   |           nan     |     nan     |      nan     |         nan     | nan              |
| new_york              | NH           |   1 |            nan     |                  0   |           nan     |     nan     |      nan     |           0     | REFUTED          |
| north_carolina        | NH           |   1 |            nan     |                  8   |           nan     |     nan     |      nan     |           1     | PARTIAL          |
| oregon                | NH           |   0 |            nan     |                nan   |           nan     |     nan     |      nan     |         nan     | nan              |
| south_carolina        | NH           |   4 |              1     |                  0.5 |             4.243 |      -2.5   |        4.5   |           0.5   | PARTIAL          |
| texas                 | NH           |   1 |            nan     |                  2   |           nan     |     nan     |      nan     |           1     | PARTIAL          |
| au_new_south_wales    | SH           |   6 |              3.333 |                  1   |             8.733 |      -2.667 |        9.833 |           0.5   | PARTIAL          |
| au_northern_territory | SH           |   0 |            nan     |                nan   |           nan     |     nan     |      nan     |         nan     | nan              |
| au_queensland         | SH           |   4 |              0     |                  0.5 |             5.477 |      -4.75  |        4.25  |           0.5   | REFUTED          |
| au_south_australia    | SH           |   1 |            nan     |                -10   |           nan     |     nan     |      nan     |           0     | REFUTED          |
| au_tasmania           | SH           |   0 |            nan     |                nan   |           nan     |     nan     |      nan     |         nan     | nan              |
| au_victoria           | SH           |   0 |            nan     |                nan   |           nan     |     nan     |      nan     |         nan     | nan              |
| au_western_australia  | SH           |   3 |              4.333 |                  1   |            13.317 |      -7     |       19     |           0.667 | PARTIAL          |
| nz                    | SH           |   4 |             -5.75  |                 -6   |             2.217 |      -7.5   |       -4     |           0     | REFUTED          |
| za_eastern_cape       | SH           |   0 |            nan     |                nan   |           nan     |     nan     |      nan     |         nan     | nan              |
| za_kwazulu_natal      | SH           |   0 |            nan     |                nan   |           nan     |     nan     |      nan     |         nan     | nan              |
| za_western_cape       | SH           |   0 |            nan     |                nan   |           nan     |     nan     |      nan     |         nan     | nan              |



**Disposition tally (GSAF primary):** {'REFUTED': 5, 'PARTIAL': 5, 'SUPPORTED': 1}


## §6.1 Source-swap robustness (GSAF ↔ ISAF)


**Status:** DEFERRED — ISAF data is gated behind formal Data Request approval per v1.1 redline Change 1. GSAF-only results stand as primary. On ISAF access, re-run pipeline and append concordance table here.


## §6.2 Within-stratum correlation (temp-bin controlled)


| region         |   uncond_r |   within_mean_r |   delta_r |   n_bins |
|:---------------|-----------:|----------------:|----------:|---------:|
| alabama        |      0.014 |          nan    |   nan     |       10 |
| california     |     -0.005 |           -0.04 |     0.034 |        9 |
| florida        |      0.081 |          nan    |   nan     |        7 |
| georgia        |      0.078 |          nan    |   nan     |       10 |
| louisiana      |      0.018 |          nan    |   nan     |       10 |
| massachusetts  |      0.029 |          nan    |   nan     |       11 |
| new_jersey     |      0.05  |          nan    |   nan     |       12 |
| new_york       |      0.147 |          nan    |   nan     |       13 |
| north_carolina |      0.206 |          nan    |   nan     |       11 |
| oregon         |     -0.066 |          nan    |   nan     |       11 |
| south_carolina |      0.184 |          nan    |   nan     |       10 |
| texas          |     -0.012 |          nan    |   nan     |       10 |


Positive `delta_r` = confound-induced inflation collapses under temperature stratification (mechanism confirmation per pre-reg expectation).


## §6.3 COVID sensitivity (2020 included)


| region               |   n_seasons_incl_2020 |   mean_delta_weeks_incl_2020 |   frac_positive_incl_2020 |   delta_2020_only |
|:---------------------|----------------------:|-----------------------------:|--------------------------:|------------------:|
| au_new_south_wales   |                     6 |                        3.333 |                     0.5   |               nan |
| au_queensland        |                     4 |                        2.5   |                     0.75  |                 3 |
| au_south_australia   |                     1 |                      -10     |                     0     |               nan |
| au_western_australia |                     3 |                        4.333 |                     0.667 |               nan |
| california           |                     4 |                       -3.5   |                     0.25  |               -10 |
| florida              |                     8 |                        5.75  |                     0.875 |                 2 |
| new_york             |                     1 |                        0     |                     0     |               nan |
| north_carolina       |                     2 |                        4.5   |                     1     |                 1 |
| nz                   |                     3 |                       -6.667 |                     0     |               nan |
| south_carolina       |                     4 |                        1     |                     0.5   |               nan |
| texas                |                     1 |                        2     |                     1     |               nan |



## Files

- `results/peak_phase.csv` — per (region, year, source) phase offset table

- `results/aggregate_statistics.csv` — per-region §5.3 statistics

- `results/dispositions.json` — H1 dispositions (SUPPORTED/PARTIAL/REFUTED per region)

- `results/robustness.json` — §6 outputs

- `figures/fig1_peak_phase_panels_nh.png` — NH headline diagnostic

- `figures/fig1_peak_phase_panels_sh.png` — SH companion diagnostic (v1.2 Change 6)

- `figures/fig2_delta_distribution.png` — per-season Δ distribution (NH+SH, hemisphere-separated)

- `figures/fig3_within_stratum_collapse.png` — §6.2 collapse visualization

- `figures/fig_alaska_elpaso_controls.png` — H2 + H3 substrate-ablation panels

- `manifest.json` — SHA-256 + retrieval log per raw file (pre-reg §3.5)
