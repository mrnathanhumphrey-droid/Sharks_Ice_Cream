# Pre-Registration v1.0

**Title:** A pre-registered phase-offset analysis of the shark attack and ice cream consumption association, with geographic controls

**Principal Investigator:** Nathan Humphrey (independent)

**Pre-registration date:** 2026-05-19 (locked on first commit — do not modify after data pull)

**Status:** v1.0 — pre-data-pull. Any modification after first data retrieval requires v1.1 redline document with timestamp and rationale.

---

## 1. Background and motivation

The positive association between shark attack incidence and ice cream sales is a canonical pedagogical example of confounded correlation in observational data, widely cited in introductory statistics texts (e.g., Wheelan, *Naked Statistics*, 2013; Tabachnick & Fidell, *Using Multivariate Statistics*; the *Spurious Correlations* corpus of Vigen, 2014). The mechanism is well-understood at the textbook level: both variables respond to a shared seasonal confounder (ambient temperature, summer behavioral patterns). However, to our knowledge no peer-reviewed empirical decomposition of this association has been published, and the pedagogical example is typically invoked without reference to a primary source.

We provide the first pre-registered empirical treatment of the shark / ice cream pair using publicly available weekly time series. The contribution is methodological rather than substantive: we introduce *peak-phase analysis* as an operationalization-free diagnostic for confounding in observational time series, calibrated against a pair with known confound structure, and demonstrate the method's behavior under differential substrate ablation through geographic controls.

The work is positioned in the broader literature on identifying restrictions for confounded observational designs, where geographic and temporal substrate variation can serve as identification when direct adjustment is intractable or contested.

## 2. Research questions and hypotheses

### H1 (primary): Phase-offset structure in coastal regions

In coastal lower-48 regions with substantive shark exposure, the annual peak week of ice cream search interest will precede the annual peak week of shark attack incidence by a measurable temporal offset, consistent year-over-year, with mean offset $\Delta \geq 3$ weeks.

The mechanism: ambient temperature drives ice cream demand on a short (≤1 week) latency; ambient temperature drives water temperature on a multi-week thermal-mass latency; water temperature and school-calendar effects drive beach attendance peaking in late July through early August; shark-human encounter rate and resulting attack incidence lag beach attendance further. The two children of the shared temperature confounder are therefore expected to peak at different times within the same seasonal envelope.

### H2 (geographic substrate ablation, ice cream side): Alaska control

In Alaska, the temperature → ice cream search interest pathway will show measurably weaker coupling than in coastal lower-48, due to (a) shorter and lower-amplitude summer temperature variation, and (b) cultural and infrastructural differences in summer-driven consumption patterns. Shark attack incidence in Alaska, driven by salmon shark and Pacific sleeper shark populations with prey-migration-driven temporal patterns rather than human water-exposure-driven patterns, will show *structurally different* peak timing from coastal lower-48 — not merely lower magnitude.

### H3 (geographic substrate ablation, shark side): El Paso control

In El Paso TX, ice cream search interest will show normal temperature-driven seasonal structure, but no shark substrate exists for spurious pairing. This control verifies that the temperature → ice cream pathway operates as expected in inland hot-climate regions, isolating the absence of the second variable as the structural reason the spurious pair cannot form.

### H4 (operationalization-free diagnostic claim)

Peak-phase offset, measured without conditioning on weather covariates, will provide diagnostic information about confounding structure comparable to or stronger than within-stratum correlation analysis conditional on temperature. The peak-phase diagnostic does not require committing to a weather operationalization and is therefore more robust to specification choice than stratification-based methods.

## 3. Data sources

All data sources are publicly available without institutional access requirements. This is a deliberate design choice supporting reproducibility as a teaching artifact.

### 3.1 Ice cream consumption proxy: Google Trends

- **Variable:** Weekly relative search interest for the term `"ice cream"` (English).
- **Geographic resolution:** US state level and DMA level where supported.
- **Temporal resolution:** Weekly, 2010-01-01 through most recent complete week prior to data pull.
- **Retrieval:** Google Trends web interface or `pytrends` Python package. All API calls logged with timestamp, query parameters, and response hash.
- **Known limitations:** Google Trends provides *relative* search interest (0-100 within the queried geographic and temporal window), not absolute volume. Cross-region comparisons of magnitude are not valid; cross-region comparisons of *timing structure* (peak weeks, phase offsets) are valid because each region is independently normalized.
- **Validation cross-check:** USDA Economic Research Service dairy consumption data at monthly resolution, where available, will be used to validate that Google Trends "ice cream" tracks real-world consumption seasonality. Pre-registered failure mode: if monthly Trends ↔ USDA dairy correlation r < 0.6, the Trends signal will be reported as a contested proxy and the primary analysis will note this limitation prominently.

### 3.2 Shark attack incidence: International Shark Attack File (ISAF)

- **Variable:** Confirmed unprovoked shark attacks, date and location.
- **Source:** Florida Museum of Natural History, ISAF database, publicly available CSV download.
- **Geographic resolution:** Incident-level latitude/longitude where available; state-level aggregation for analysis.
- **Temporal resolution:** Daily incident dates aggregated to ISO weeks for primary analysis.
- **Inclusion criteria:** Unprovoked attacks only. Provoked encounters (fishing-related, attempted-feed, etc.) excluded as they reflect different exposure mechanism.
- **Year range:** 2010-2024 inclusive (final year subject to ISAF data availability at retrieval).

### 3.3 Shark attack incidence cross-validation: Global Shark Attack File (GSAF)

GSAF is used as an independent source for source-swap robustness (§6.1). GSAF and ISAF have non-identical inclusion criteria and reporting practices; concordance between them on peak-week identification is itself a robustness test.

### 3.4 Temperature data: NOAA

- **Variable:** Weekly mean ambient temperature, by state and by DMA where supported.
- **Source:** NOAA National Centers for Environmental Information, Global Historical Climatology Network – Daily (GHCN-D), aggregated to weekly state averages.
- **Use:** Sensitivity analysis only. Primary analysis does not condition on temperature (peak-phase analysis is operationalization-free). Temperature is used in §6.2 to demonstrate that conditioning on temperature collapses the spurious correlation, as a secondary confirmation of the mechanism.

### 3.5 Manifest

All retrieved data will be logged with SHA-256 hashes of the raw downloaded files, retrieval timestamps, and source URLs in `manifest.json`. The manifest is committed to the repository at the time of first data pull and is not modified subsequently. If data must be re-pulled (e.g., for ISAF annual updates), a new manifest entry is appended with a v1.x version designation.

## 4. Geographic stratification

### 4.1 Coastal lower-48 (primary analysis region)

The following states are designated as the *coastal active substrate* for H1:

- Florida (entire state, treated as single unit due to dominant shark attack share)
- North Carolina
- South Carolina
- Georgia
- California (note: Pacific coast distinct from Atlantic in shark species composition; reported separately in sensitivity)
- Texas (Gulf coast; note that this overlaps the El Paso state-level pull and requires DMA-level disaggregation if available)

Florida is the primary analysis state because (a) it contributes the largest fraction of US unprovoked shark attacks, providing the strongest signal, and (b) its summer temperature and ice cream seasonality is canonical. Other coastal states are reported for replication of the phase-offset finding.

### 4.2 Alaska (differential-substrate control for ice cream pathway)

Alaska is treated as a single geographic unit. Anchorage DMA is used for ice cream search interest where DMA-level Trends is available; statewide otherwise. Shark attacks in Alaska are sparse (estimated 1-3 per year on average) and the analysis is appropriately powered only for *peak timing structure* rather than rate-of-event comparison. If annual shark attack counts in Alaska average <2 over the study period, the H2 shark-side analysis will be reported as descriptive rather than inferential.

### 4.3 El Paso TX (absence-control for shark pathway)

El Paso DMA (Trends) and El Paso County (any other geographic data) are used. No coastal shark substrate exists; the shark-side analysis is necessarily null and is included as the trivial control demonstrating the temperature → ice cream pathway operates without a spurious-pairing partner.

## 5. Primary analysis: peak-phase offset

### 5.1 Peak-week identification rule (pre-registered)

For each year in the study period and each geographic region:

1. Take the weekly time series of the variable (ice cream Trends or shark attack counts).
1. Apply a 3-week centered rolling mean for smoothing.
1. Identify the week containing the smoothed maximum within the focal season (defined as weeks 18 through 40 of the calendar year, approximately late April through early October; this range is chosen pre-data to encompass plausible peaks for both variables without admitting winter noise).
1. **Ties:** If two or more weeks share the smoothed maximum within ±0.5 units (Trends scale) or share an identical smoothed attack count, the *earlier* week is taken as the peak. This rule is locked pre-data.
1. **Minimum-N threshold for shark peaks:** A peak week must contain at least 1 incident in the raw (unsmoothed) data to qualify. Years with zero shark attacks in the focal region are excluded from that year's phase-offset calculation but reported in §7 as zero-event years.

### 5.2 Phase offset calculation

For each year and each region, compute:
$$\Delta_y = \text{week}_{\text{shark peak}, y} - \text{week}_{\text{ice cream peak}, y}$$

Positive $\Delta_y$ indicates sharks peak *after* ice cream, as predicted by H1.

### 5.3 Aggregate statistics

For each region, report:

- Mean $\bar\Delta$ across study years
- Median $\tilde\Delta$
- Standard deviation $\sigma_\Delta$
- 95% bootstrap CI on $\bar\Delta$ with $B = 10{,}000$ resamples
- Count of years with $\Delta_y > 0$ vs. $\Delta_y \leq 0$ (sign-test framing)

### 5.4 Disposition rule for H1

H1 is *supported* in a region if:

- $\bar\Delta \geq 3$ weeks, AND
- 95% bootstrap CI excludes zero, AND
- sign-test indicates $\Delta_y > 0$ in at least 75% of qualifying years.

H1 is *refuted* in a region if:

- $\bar\Delta < 1$ week, OR
- sign-test indicates $\Delta_y > 0$ in fewer than 50% of qualifying years.

Intermediate outcomes are reported as *partial* support and discussed in §7 without dichotomous claim.

## 6. Robustness (three-axis structure, mirroring gun_violence paper)

### 6.1 Source-swap axis

Re-run the full analysis with GSAF in place of ISAF for the shark side. Report concordance on per-year peak-week identification (raw agreement and Cohen's $\kappa$ on peak-week assignment).

### 6.2 Specification axis: within-stratum correlation as secondary confirmation

Although the primary analysis is the operationalization-free peak-phase comparison, we report a secondary within-stratum analysis: weekly Pearson correlation between ice cream Trends and shark attack counts, stratified into temperature bins (NOAA weekly state mean temp in 5°F bands). Pre-registered expectation: unconditional correlation will be substantially positive in coastal regions; within-stratum correlation will be near zero. This is a confirmation of the temperature-as-confounder model, not the primary test.

### 6.3 Sample-resampling axis: COVID sensitivity

The primary analysis excludes calendar year 2020 due to pandemic-era confounding of both beach attendance patterns and consumer search behavior. Sensitivity analysis with 2020 included is reported separately in §7. The 2020 exclusion is pre-registered, not data-dependent.

## 7. Pre-specified secondary analyses and disclosures

### 7.1 Zero-event years

For Alaska and (in years with low shark activity) some lower-48 states, individual years may have zero qualifying shark attacks. These years are reported transparently and excluded from phase-offset means but not from descriptive statistics on shark attack frequency.

### 7.2 Pacific vs. Atlantic California

California Pacific coast attacks involve different shark species (predominantly white shark) and different beach-use patterns than Atlantic-coast states. California is reported as a separate region with a pre-registered note that its phase structure may differ from Atlantic regions for substantive ecological reasons, not as a failure of H1.

### 7.3 USDA Trends-validation result

The Trends ↔ USDA monthly dairy concordance check (§3.1) is reported as a Section 7 result regardless of outcome. If r < 0.6 the primary analysis is flagged accordingly.

### 7.4 Anything we did not pre-register

A `walk_back.md` document will accompany the final paper, listing every analytical decision made after the v1.0 lock that was not specified in this document, with timestamp, rationale, and effect on results. This follows the discipline of the gun_violence paper's redline protocol.

## 8. Methodological contribution claim

Beyond the empirical finding, this paper claims that *peak-phase analysis* — comparing the timing of seasonal peaks between two variables suspected of shared-confound association — provides a tractable diagnostic for confounding structure that:

1. Does not require committing to a weather (or other confounder) operationalization,
1. Is robust to measurement scale differences (relative vs. absolute, count vs. continuous),
1. Provides intuition for the *mechanism* of confounding (different mediating-pathway latencies producing different peak timings),
1. Is teachable as a single-figure diagnostic in undergraduate methodology courses.

The shark / ice cream pair is presented as a calibration case for the method, chosen because the underlying causal structure is uncontroversial. The method is expected to generalize to other suspected-confound pairs in observational time series with seasonal structure.

## 9. Limitations (pre-registered)

- Google Trends is a search-attention proxy, not a sales measurement. Validated against USDA where possible.
- Shark attack data has known reporting and definitional heterogeneity. Mitigated by source-swap robustness.
- Weekly resolution does not support intra-week lag decomposition. This is appropriate to the data-generating process (seasonal envelope is long relative to one week) but the paper does not claim daily-resolution causal-temporal decomposition.
- Geographic controls (Alaska, El Paso) are convenience selections based on substrate-ablation reasoning, not exhaustive. The method as proposed is expected to work for other substrate-ablation pairs; this paper does not demonstrate every such pair.
- The empirical N (≈15 years × regions) is modest. The method's value is in its diagnostic clarity per-region per-year, not in pooled statistical power.

## 10. Publication target

Primary target: *The American Statistician* (methodology-focused, accepts pedagogical methodology contributions). Secondary: *Significance* (RSS/ASA joint magazine, more permissive on tone). Tertiary: *Chance*. Pre-print: arXiv stat.ME concurrent with submission. Pre-registration and full data pipeline released on GitHub at time of pre-print.

## 11. Authorship and acknowledgments

Sole author: Nathan Humphrey. If a co-author is added (e.g., a stats-methods early-career collaborator), this section will be updated with v1.x redline noting timing and role.

Acknowledgments to be drafted at submission. Single deadpan line allowed; rest standard.

---

## Appendix A: Computational pipeline

The analysis pipeline is implemented as a single Python package with the following stages:

1. `pull_data.py` — retrieves Trends, ISAF, GSAF, NOAA. Logs all calls. Writes raw data to `data/raw/`. Computes SHA-256, writes `manifest.json`.
1. `clean_data.py` — applies inclusion criteria, aggregates to ISO weeks, produces analysis-ready frames in `data/clean/`.
1. `peak_phase.py` — implements §5.1 peak identification and §5.2 offset calculation. Produces `results/peak_phase.csv`.
1. `bootstrap.py` — §5.3 aggregate statistics with bootstrap CIs.
1. `robustness.py` — §6.1, §6.2, §6.3 analyses.
1. `figures.py` — produces all figures for the paper.
1. `report.py` — assembles a single summary report in markdown.

All random seeds are fixed and logged. The full pipeline runs end-to-end from a clean checkout of the repo. Estimated runtime: under 30 minutes on a laptop.

## Appendix B: Tone register

The paper is written in straight methodology-paper register throughout. The pedagogical history of the shark/ice cream example is acknowledged with full seriousness in §1. One mildly self-aware sentence in §1 is permitted ("the pedagogical example has achieved sufficient cultural saturation in statistical pedagogy that we considered the empirical question itself worth pursuing"). One deadpan line in acknowledgments is permitted. No other tonal departures from a standard methodology paper.

The seriousness is the contribution. The peak-phase method is a real diagnostic. The shark/ice cream pair is a real calibration case. The joke is that this is a real paper, and the joke completes when *The American Statistician* publishes it.

---

**End v1.0 pre-registration. Lock on first commit. Any modification requires v1.1 redline document.**
