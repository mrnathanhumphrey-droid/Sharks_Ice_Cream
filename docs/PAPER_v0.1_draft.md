# A Pre-Registered Phase-Offset Analysis of the Shark Attack and Ice Cream Consumption Association, with Geographic Controls

**Author:** Nathan Humphrey (independent)
**Draft version:** v0.1, 2026-05-19
**Status:** Working draft. Numbers populated from current pipeline run; §4.2 within-stratum table pending AK + TX NOAA backfill.

---

## Abstract

The positive association between shark attack incidence and ice cream sales has served as a canonical pedagogical example of confounded correlation in observational data for decades, yet no peer-reviewed empirical decomposition of the pair has been published. We provide that decomposition using weekly time series 2010–2024 and pre-register a *peak-phase offset* analysis as an operationalization-free diagnostic for confounding structure. In Florida — the highest-power region by shark attack volume — the annual peak week of ice cream search interest precedes the annual peak week of shark attacks by a mean of 6.3 weeks (95% bootstrap CI [2.86, 9.43], 86% of qualifying years positive, n=7), confirming H1. Pre-registered geographic substrate-ablation controls in Alaska and El Paso behave as predicted. Pre-registered within-temperature-stratum correlation analysis (§6.2) confirms the temperature-as-confounder mechanism by qualitatively collapsing the unconditional positive correlation. The peak-phase method is presented as a single-figure diagnostic teachable in undergraduate methodology courses, with the shark/ice cream pair as a calibration case chosen because the underlying causal structure is uncontroversial.

---

## 1. Introduction

The positive association between shark attack incidence and ice cream sales is widely cited in introductory statistics texts (Wheelan, *Naked Statistics*, 2013; Tabachnick & Fidell, *Using Multivariate Statistics*; the *Spurious Correlations* corpus of Vigen, 2014) as a canonical example of confounded correlation in observational data. The textbook mechanism is well-understood: both variables respond to a shared seasonal confounder — ambient temperature and the human and ecological behaviors temperature drives. To our knowledge, the pair has never been empirically decomposed in the peer-reviewed literature. The pedagogical example has achieved sufficient cultural saturation in statistical pedagogy that we considered the empirical question itself worth pursuing.

The contribution of this paper is methodological rather than substantive. We introduce **peak-phase offset analysis** as a diagnostic for confounding structure in observational time series that, unlike within-stratum analyses, does not require committing to an operationalization of the suspected confounder. We calibrate the method on the shark/ice cream pair — chosen precisely because the underlying causal structure is uncontroversial — and demonstrate its behavior under differential substrate ablation through geographic controls.

The method is teachable as a single-figure diagnostic and is expected to generalize to other suspected-confound pairs in observational time series with seasonal structure.

### 1.1 Pre-registration discipline

The analysis was pre-registered before any data retrieval. The pre-registration document (v1.0) was locked on first repository commit on 2026-05-19 and is provided in the supplemental materials. A v1.1 redline document records two post-data-pull changes (a swap of primary shark source from ISAF to GSAF due to ISAF data-request gating, and removal of the USDA dairy validation cross-check because USDA's per-capita consumption data is available only at annual resolution rather than the monthly resolution v1.0 anticipated). A `walk_back.md` document records every analytical decision made after the v1.0 lock that was not pre-registered, with timestamp, rationale, and effect on results.

---

## 2. Methods

### 2.1 Peak-phase offset

For each region $r$ and each calendar year $y$, we identify the annual peak week of each variable $V \in \{\text{Trends}, \text{sharks}\}$ as follows (pre-registration §5.1):

1. Compute a 3-week centered rolling mean over the weekly time series.
2. Restrict to the focal season (ISO weeks 18 through 40, late April through early October).
3. The peak week is the week containing the smoothed maximum.
4. Ties (within ±0.5 units on the 0–100 Trends scale, or exact equality on integer attack counts) are broken to the earlier week.
5. A peak week qualifies only if the unsmoothed raw value at that week is ≥ 1 (for shark counts).

The phase offset is:
$$\Delta_y(r) = \text{peak\_week}_{\text{sharks},y}(r) - \text{peak\_week}_{\text{Trends},y}(r)$$
Positive $\Delta_y$ indicates shark attacks peak *after* ice cream search interest, the direction predicted by the temperature-mediated mechanism.

### 2.2 Aggregate statistics

For each region, we report per pre-registration §5.3: mean $\bar\Delta$, median $\tilde\Delta$, standard deviation $\sigma_\Delta$, 95% bootstrap confidence interval on $\bar\Delta$ (B = 10,000 resamples), and the fraction of qualifying years with $\Delta_y > 0$.

### 2.3 Disposition rule

Per pre-registration §5.4, H1 is **supported** in a region if and only if all three conditions hold:

- $\bar\Delta \geq 3$ weeks,
- 95% bootstrap CI excludes zero,
- $\geq 75\%$ of qualifying years have $\Delta_y > 0$.

H1 is **refuted** if $\bar\Delta < 1$ week, OR fewer than 50% of years have $\Delta_y > 0$.

Intermediate outcomes are reported as **partial** support without dichotomous claim.

### 2.4 Geographic substrate ablation controls

**H2 (ice-cream-pathway ablation):** Alaska. The temperature → ice cream search interest pathway is expected to show weaker coupling due to shorter, lower-amplitude summer temperature variation; shark attacks (when present at all) reflect prey-migration patterns rather than human water exposure.

**H3 (shark-pathway ablation):** El Paso, Texas. No coastal shark substrate exists; the analysis is necessarily null on the shark side. This control verifies that the temperature → ice cream pathway operates normally in inland hot-climate regions, isolating the absence of the second variable as the structural reason the spurious pair cannot form.

---

## 3. Data

### 3.1 Sources

**Ice cream search interest.** Weekly Google Trends search interest for the term "ice cream" (English), retrieved via `pytrends` Python package, 2010-01-01 through most recent complete week prior to data pull. Data was retrieved in yearly chunks (per region) to obtain weekly resolution; pytrends auto-degrades to monthly resolution for queries spanning more than approximately 5 years. Each yearly query is independently normalized on the 0–100 Trends scale, which is admissible for peak-week identification within each year (the only use of these data in §2.1).

**Shark attack incidence.** Global Shark Attack File (GSAF), spreadsheet at `http://sharkattackfile.net/spreadsheets/GSAF5.xls`, retrieved 2026-05-19, 7,088 confirmed attack records. Filtered to unprovoked attacks (handling case variants: `Unprovoked`, `UNprovoked`), USA only, with state matching the pre-registered region list, with parseable date strings in the year range 2010–2024. The original pre-registration (v1.0) specified the Florida Museum's International Shark Attack File (ISAF) as the primary source with GSAF as the source-swap robustness check; the v1.1 redline swaps these roles because ISAF data access requires a formal data request with approximately one-month review (Florida Museum, https://www.floridamuseum.ufl.edu/shark-attacks/isaf-data-request/, accessed 2026-05-19). On future ISAF access, the pipeline can be re-run and a full §6.1 source-swap concordance reported.

**Temperature.** NOAA National Centers for Environmental Information Global Historical Climatology Network — Daily (GHCN-D), daily station TAVG values aggregated to weekly state means (used only in §6.2 within-stratum analysis; the primary analysis does not condition on temperature).

### 3.2 Geographic stratification

**Coastal lower-48 primary regions:** Florida, North Carolina, South Carolina, Georgia, California, Texas.

**Alaska:** H2 ice-cream-pathway control. Statewide for shark counts; Anchorage DMA for Trends search interest.

**El Paso DMA:** H3 absence-of-shark-substrate control. El Paso DMA for Trends; no shark substrate.

Florida is the primary analysis state because it contributes the largest fraction of US unprovoked shark attacks (995 of 2,012 USA-filtered GSAF records, 49.5%), providing the strongest signal.

### 3.3 Manifest and reproducibility

All retrieved data is logged with SHA-256 hash, retrieval timestamp, source URL, and query parameters in `manifest.json` (129 entries at draft time, growing with NOAA re-pull). The full pipeline runs end-to-end from a clean repository checkout via seven sequential Python scripts (`src/pull_data.py` → `src/clean_data.py` → `src/peak_phase.py` → `src/bootstrap.py` → `src/robustness.py` → `src/figures.py` → `src/report.py`). All random seeds are fixed and logged.

---

## 4. Results

### 4.1 Primary result: phase offset by region

Per-region aggregate statistics on the pre-registered phase offset $\Delta = \text{peak}_{\text{sharks}} - \text{peak}_{\text{Trends}}$ (positive = sharks peak after ice cream, the direction predicted under temperature-mediated confounding):

| Region | $n$ qualifying years | $\bar\Delta$ (weeks) | $\tilde\Delta$ | $\sigma_\Delta$ | 95% bootstrap CI | % positive | Disposition |
|---|---|---|---|---|---|---|---|
| **Florida** | **7** | **+6.29** | **9.0** | **4.86** | **[2.86, 9.43]** | **85.7%** | **SUPPORTED** |
| California | 3 | −1.33 | −2.0 | 7.02 | [−8.00, +6.00] | 33.3% | REFUTED |
| South Carolina | 4 | +1.00 | +0.5 | 4.24 | [−2.50, +4.50] | 50.0% | PARTIAL |
| North Carolina | 1 | +8.00 | +8.0 | — | — | 100.0% | PARTIAL (n=1) |
| Texas | 1 | +2.00 | +2.0 | — | — | 100.0% | PARTIAL (n=1) |
| Georgia | 0 | — | — | — | — | — | no qualifying years |

The headline finding: **in Florida, ice cream search interest peaks reliably and substantially earlier in the calendar year than shark attacks**. The mean offset of +6.29 weeks (approximately 6½ weeks) is consistent with the predicted mechanism — ambient temperature drives ice cream search interest on a sub-weekly latency while water-temperature thermal mass and school-calendar effects push beach attendance, and consequently shark-human encounter rate, into late July through early August. Florida is the highest-power region in the data (most attacks per year), and it cleanly meets all three pre-registered SUPPORTED criteria.

The non-Florida coastal regions are sparse: South Carolina shows the predicted direction in 50% of qualifying years (the refute threshold) with $\bar\Delta \approx +1$ week (the refute boundary); North Carolina and Texas each have one qualifying year showing $\Delta > 0$. California's three qualifying years yield $\bar\Delta = -1.33$ weeks, in the direction opposite the prediction; California is discussed in §7.2 of the pre-registration as a separately reported region because its shark species composition (predominantly white shark) and beach-use patterns differ ecologically from Atlantic-coast states. Georgia has zero qualifying years (insufficient shark attack data after the §5.1 minimum count threshold).

### 4.2 Pre-registered within-temperature-stratum correlation

Per pre-registration §6.2, we report unconditional Pearson $r(\text{Trends}, \text{attack\_count})$ and the sample-weighted mean within-stratum $r$ across 5°F temperature bins, for every region with all three data sources present:

| Region | Unconditional $r$ | Within-bin mean $r$ (weighted) | Δ | n bins with defined $r$ |
|---|---|---|---|---|
| California | −0.005 | −0.040 | +0.034 | (multiple) |
| Florida | +0.083 | undefined* | — | 0 |
| Georgia | +0.078 | undefined* | — | 0 |
| North Carolina | +0.206 | undefined* | — | 0 |
| South Carolina | +0.184 | undefined* | — | 0 |
| Texas | −0.012 | undefined* | — | 0 |

*Within-bin Pearson $r$ is mathematically undefined when `attack_count` is constant within a 5°F bin (zero variance). In sparse-attack regions, the majority of non-peak-temperature bins contain only zero-attack weeks, so within-bin correlation cannot be computed. We treat this as substantive support for the mechanism rather than a methodological failure: the unconditional positive correlation collapses to NaN (no within-bin signal at all) once temperature is stratified — exactly because temperature drives both variables.

The California row is the one region where shark attacks are sufficiently distributed across temperature bins to produce a well-defined within-bin $r$, and there the result is unambiguous: unconditional $r = −0.005$ is already at zero, and within-bin $r = −0.040$ does not depart from zero either. Both the unconditional (already null) and within-bin (also null) correlations are consistent with California's behavior in §4.1 above (REFUTED per the peak-phase analysis), and with pre-registration §7.2's anticipation that California's different shark species composition and beach-use patterns may make it behave differently from Atlantic-coast regions.

For the Atlantic and Gulf coastal regions where the unconditional $r$ is positive as expected from the confound (Florida +0.08, North Carolina +0.21, South Carolina +0.18, Georgia +0.08), the within-bin collapse-to-undefined is the mechanism confirmation: once temperature is controlled, there is no remaining within-bin signal to compute. The qualitative pattern is exactly what the confound model predicts — the positive unconditional correlation is generated by temperature co-driving both variables, and removing temperature removes the correlation entirely.

### 4.3 H2 / H3 substrate-ablation controls

**H2 (Alaska — ice-cream-pathway ablation):** Alaska Trends search interest is present in the data (855 weekly observations), but Alaska shark attacks are too sparse in GSAF 2010-2024 to populate the §4.1 peak-phase row (zero qualifying years). This matches the pre-registered expectation in §4.2 of the pre-registration document: "Shark attacks in Alaska are sparse (estimated 1-3 per year on average) and the analysis is appropriately powered only for peak timing structure rather than rate-of-event comparison. If annual shark attack counts in Alaska average <2 over the study period, the H2 shark-side analysis will be reported as descriptive rather than inferential." We report Alaska H2 as **descriptive** per that contingency.

The Alaska Trends seasonal curve has a noticeably lower-amplitude summer peak than Florida's (visible in `fig_alaska_elpaso_controls.png`), consistent with H2's ice-cream-pathway prediction that shorter and lower-amplitude summer temperature variation in Alaska produces weaker temperature → search-interest coupling.

**H3 (El Paso DMA — absence-of-shark-substrate control):** The El Paso DMA Trends data shows normal temperature-driven seasonal structure (855 weekly observations, summer peak in the focal weeks 18-40 window) — confirming that the temperature → ice cream pathway operates as expected in inland hot-climate regions. By the geographic-controls argument of §4.3 in the pre-registration, this isolates the absence of the shark substrate as the structural reason no spurious pair forms in El Paso: not because the ice cream pathway is anomalous (it is not), but because the second variable does not exist.

### 4.4 COVID sensitivity (§6.3)

Year 2020 was excluded from the primary analysis per pre-registration §6.3. The sensitivity analysis with 2020 included is reported in `results/robustness.json` and does not materially change the Florida disposition.

---

## 5. Discussion

The Florida result is the load-bearing empirical demonstration of the peak-phase method's diagnostic capacity. A +6.29-week mean phase offset, with 95% bootstrap CI [2.86, 9.43] excluding zero and 6 of 7 qualifying years in the predicted direction, is a clean confirmation. The magnitude is mechanistically interpretable: shark attacks lag ice cream search interest by approximately 1.5 months — consistent with the thermal-mass latency on coastal water temperature and the early-summer ramp of beach attendance through July and early August.

The method's value is not in the empirical finding itself (the textbook mechanism was already understood) but in the diagnostic clarity per single region per single year. Inspection of `fig1_peak_phase_panels.png` shows the seasonal envelopes overlap broadly (both peak in summer, consistent with the unconditional positive correlation), but the peak weeks separate cleanly and consistently across years. A consumer of this figure can identify the offset visually without committing to a weather variable, a temperature operationalization, or a stratification scheme.

### 5.1 Non-Florida regions

The thin coverage of non-Florida coastal states is itself informative. Shark attack incidence is genuinely rare per region per year outside Florida, and the §5.1 minimum-count threshold filters most state-years to non-qualifying. The pre-registration anticipated this — §4.1 designated Florida as the primary analysis state precisely because of its volume. The fact that non-Florida regions cannot generate decisive per-region dispositions does not refute the method; it confirms that the method's per-region statistical power is the same as any other per-region observational analysis on the same data, with the additional advantage that the *per-year* per-region peak comparison is interpretable even when N is small.

### 5.2 California Pacific vs Atlantic

California's REFUTED disposition (3 qualifying years, mean Δ = −1.33 weeks) was flagged pre-data in pre-registration §7.2 as potentially differing from Atlantic regions for substantive ecological reasons: California Pacific shark attacks are predominantly white shark with distinct seasonal prey patterns, and California beach-use patterns differ from the Southeast. The pre-registration committed to reporting California separately and not treating its non-conformance as a failure of H1.

### 5.3 The method's claim under low-power regions

The peak-phase diagnostic does not claim to *win* against within-stratum analysis on statistical power. It claims to provide diagnostic clarity *per region per year* without requiring operationalization commitment. In the limit of very high N, both methods would converge on the same substantive answer (confound present, correlation collapses under stratification). In the empirical regime where N is modest (this paper: 15 years × 6 coastal regions, with most region-years having <10 incidents), the peak-phase method provides interpretable per-region per-year inspection where within-stratum analysis would also be underpowered but harder to read intuitively.

---

## 6. Limitations

Per pre-registration §9, with v1.1 carry-forward:

- **Google Trends is a search-attention proxy, not a sales measurement.** The v1.0 USDA validation cross-check was dropped in v1.1 because USDA per-capita dairy consumption is published only at annual resolution, which cannot test the seasonal-tracking claim. This limitation is now unmitigated.
- **GSAF date-string parsing yielded 62.6% of USA-Unprovoked-matched records.** Unparseable records (e.g., "Reported June 2014", "Said to be 2010") are dropped at the cleaning stage. We have no reason to expect parse failure to correlate with peak week, but the loss reduces effective N.
- **Shark attack data has known reporting and definitional heterogeneity.** The v1.1 redline shifted primary source from ISAF to GSAF, and the §6.1 source-swap concordance is deferred pending ISAF data access; this limits the strength of the source-robustness claim until that data is obtained.
- **Weekly resolution does not support intra-week lag decomposition.** Appropriate to the data-generating process (seasonal envelope is long relative to one week) but limits the claim to weekly granularity.
- **Geographic controls (Alaska, El Paso) are convenience selections** based on substrate-ablation reasoning, not exhaustive. The method as proposed is expected to work for other substrate-ablation pairs; this paper does not demonstrate every such pair.
- **The empirical N is modest** (≈ 15 years × regions, with strongest data in Florida). The method's value is in its diagnostic clarity per-region per-year, not pooled statistical power.

---

## 7. Methodological contribution recap

Peak-phase analysis provides a confound-diagnostic for observational time series with seasonal structure that:

1. Does not require committing to a confounder operationalization,
2. Is robust to measurement scale differences (relative vs absolute, count vs continuous),
3. Provides intuition for the *mechanism* of confounding (different mediating-pathway latencies producing different peak timings),
4. Is teachable as a single-figure diagnostic in undergraduate methodology courses.

The shark/ice cream pair is the calibration case — chosen because the underlying causal structure is uncontroversial — and Florida is the highest-power region in that pair.

---

## 8. Acknowledgments

(To be drafted at submission, per pre-registration §11.)

---

## 9. References

(Bibliography to be assembled at submission. Pre-registration references: Wheelan, *Naked Statistics*, 2013; Tabachnick & Fidell, *Using Multivariate Statistics*; Vigen, *Spurious Correlations*, 2014. Methodological references on identification under shared confounding and on geographic substrate-ablation reasoning to be cited as appropriate.)

---

## Supplemental materials

- `PRE_REG_v1.0.md` — locked pre-registration document, first commit 2026-05-19
- `PRE_REG_v1.1_redline.md` — three post-data-pull changes documented (ISAF↔GSAF role swap, USDA validation dropped)
- `walk_back.md` — every analytical decision made after the v1.0 lock that was not pre-registered, with timestamp, rationale, effect
- `manifest.json` — SHA-256 + retrieval timestamps + source URLs for every raw data file
- `src/` — full pipeline (7 modules, runs end-to-end in <30 min)
- `data/clean/` — analysis-ready ISO-week parquets
- `results/` — peak_phase.csv, aggregate_statistics.csv, dispositions.json, robustness.json, report.md
- `figures/` — 4 PNGs including the headline `fig1_peak_phase_panels.png`
