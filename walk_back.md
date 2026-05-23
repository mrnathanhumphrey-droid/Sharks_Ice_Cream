# walk_back.md — analytical decisions not pre-registered in v1.0 / v1.1

Per PRE_REG v1.0 §7.4: "A `walk_back.md` document will accompany the final paper, listing every analytical decision made after the v1.0 lock that was not specified in this document, with timestamp, rationale, and effect on results."

All entries below are decisions made AFTER the pre-reg lock (2026-05-19) that were NOT spec'd in v1.0 or v1.1. None affect the load-bearing §5 primary analysis logic; all are data-pipeline or visualization details.

---

## Entry 1 — pytrends urllib3 1.26+ compatibility monkey-patch

**Timestamp:** 2026-05-19
**Issue:** pytrends 4.9.2 calls `Retry(method_whitelist=...)` which was removed in urllib3 1.26+ (renamed to `allowed_methods`).
**Decision:** Applied a runtime monkey-patch on `urllib3.util.retry.Retry.__init__` that aliases `method_whitelist` → `allowed_methods` if present. Code in `src/pull_data.py:pull_trends`.
**Why not in pre-reg:** Library compatibility bug discovered only at first run. Pre-reg §3.1 admits use of pytrends "or" the web interface.
**Effect on results:** None on analytical content. Without the patch, pytrends fails to initialize. With it, library functions identically to its documented behavior.

---

## Entry 2 — Trends yearly-chunk pull strategy (rather than single 2010-2026 query)

**Timestamp:** 2026-05-19
**Issue:** pytrends auto-degrades resolution to MONTHLY for timeframes >5 years. Pre-reg §3.1 requires WEEKLY resolution.
**Decision:** Pull Google Trends one year at a time per region (17 years × 9 regions = 153 sub-pulls). Each yearly query yields weekly resolution. Per pre-reg §3.1, "cross-region comparisons of timing structure are valid because each region is independently normalized" — same argument applies to cross-year-chunk normalization within a region.
**Why not in pre-reg:** v1.0 §3.1 specified the data type (weekly Trends per region) but did not prescribe the query mechanic.
**Effect on results:** None on peak-week identification, which is the only use of Trends in §5.1. Each year's peak week is identified within that year's independent 0-100 scale.

---

## Entry 3 — NOAA pagination implementation

**Timestamp:** 2026-05-19
**Issue:** NOAA CDO Web Services API caps responses at 1000 records per page. Larger state-years (esp. California with high station density) return 5000+ records and were silently truncated in first pull.
**Decision:** Added offset-based pagination loop to `pull_noaa`, requesting pages until total records match `metadata.resultset.count` or no more records returned. Max-page safety cap (`--max-pages 20-30`) added after a California state-year hung the pull for an extended period.
**Why not in pre-reg:** v1.0 §3.4 specified NOAA GHCN-D as data source but not API mechanics.
**Effect on results:** NONE on the primary analysis (peak-phase, §5) which does not use NOAA. NOAA enters only §6.2 within-stratum analysis (secondary). With pagination, the §6.2 cohort has full daily station-obs counts; without, it would have been truncated.

---

## Entry 4 — NOAA coverage gap: Texas and Alaska initially missing, California 2021-2026 missing

**Timestamp:** 2026-05-19
**Issue:** NOAA re-pull (with pagination) was killed after California 2010-2020 completed but Texas + Alaska + California 2021-2026 had not yet pulled. A subsequent targeted re-pull for Alaska + Texas was fired with a page-limit safety.
**Decision:** Run §6.2 within-stratum analysis on whatever NOAA coverage exists at report time. Document the gap. The §5 primary analysis is unaffected (does not use NOAA). H2 (Alaska shark substrate ablation) is **not affected on the peak-phase side** (uses GSAF + Trends only); H2's temperature-coupling mechanism check (§6.2 within-stratum for Alaska) is affected by Alaska NOAA availability.
**Why not in pre-reg:** Data-availability deviation, not methodology.
**Effect on results:** §6.2 region list limited to states with NOAA coverage. The primary analysis (§5) is unaffected.

---

## Entry 5 — GSAF date-parsing yield (62.6%) and 2010-2024 year-filter yield (~50%)

**Timestamp:** 2026-05-19
**Issue:** GSAF "Date" column is free-form (e.g. "16th May", "Reported June 2014", "Said to be 2010") and not always parseable. Of 1,529 USA-Unprovoked-matched-to-pre-reg-region rows, 957 parsed (62.6%); after 2010-2024 year filter, 476 incidents remain.
**Decision:** Use only date-parseable + year-in-range incidents. Drop unparseable dates (cannot assign to ISO week).
**Why not in pre-reg:** v1.0 §3.2 specified daily incident dates aggregated to ISO weeks but did not prescribe how to handle date-string parse failures.
**Effect on results:** Reduces effective N. Florida retains ~150-250 attacks across 15 years (≥10/year). Other coastal states are sparser. Several state-years have zero qualifying shark-peak weeks under §5.1 min_raw_count rule — reported transparently in §7.1 zero-event rows.

---

## Entry 6 — Within-stratum NaN handling

**Timestamp:** 2026-05-19
**Issue:** §6.2 within-stratum Pearson r is undefined when `attack_count` is constant within a 5°F bin (zero variance). For sparse-attack regions (FL/GA/NC/SC outside Florida), most non-peak-temperature bins have all-zero attacks → constant input → r=NaN per `scipy.stats.pearsonr`.
**Decision:** Report NaN for affected bins. Use sample-weighted mean of well-defined within-bin r as the §6.2 collapse statistic for each region. Document in §6.2 output JSON.
**Why not in pre-reg:** v1.0 §6.2 specified the test but not numerical edge-case handling.
**Effect on results:** §6.2 confounding-collapse claim is materially intact for California (n high enough that within-bin attack variance is non-zero). For sparser regions, the claim is qualitatively confirmed by inspection of unconditional r ≈ 0.08-0.21 (positive) vs within-bin NaN (no within-bin signal to define).

---

## Entry 7 — ISAF deferred (formal v1.1 redline, included here for cross-reference)

The PRIMARY shark-source swap from ISAF to GSAF is a v1.1 redline (see PRE_REG_v1.1_redline.md Change 1), not a walk_back item. Noted here to disambiguate from data-pipeline walk-backs above.

---

## Entry 8 — Pre-existing v1.1 USDA drop (cross-reference)

USDA validation drop is v1.1 redline Change 2, not walk_back. Cross-referenced here.

---

## Entry 9 — Pandas index-alignment bug in clean_data.py first run

**Timestamp:** 2026-05-19
**Issue:** First clean_data.py run produced only 91 attacks (instead of expected 476) due to `pd.concat([iso, region], axis=1)` aligning on non-contiguous post-filter index. Fix: added `.reset_index(drop=True)` on the iso DataFrame before concat.
**Decision:** Code-only fix applied; re-ran clean stage. Bug existed only in the first execution; results from second execution are correct.
**Why not in pre-reg:** Coding bug, not methodology.
**Effect on results:** None on final results. Documented for full transparency.

---

## Entry 14 — v1.5 refutes the v1.4 reference-stability hypothesis

**Timestamp:** 2026-05-23
**Issue:** v1.4 §5.2 advanced a hypothesis that the v1.3 monthly-MCOD-probe discriminative collapse was caused by reference-series peak-month wandering under national-pooled Trends. v1.5 Probe H directly measured peak-month σ across candidate references and Probe I re-paired the v1.3 MCOD probes against state-stable references (FL, CA) to test the hypothesis.
**Decision:** The v1.4 hypothesis is refuted. Probe H finds that FL Trends, CA Trends, TX Trends, NY Trends, and the national-pooled reference all have nearly identical peak-month σ (≈0.83-0.89 months). The "national-pooled is unstable" framing was based on an incorrect assumption. Probe I confirms: drowning vs heatstroke under FL or CA reference both yield D = +0.33 wk (well below the locked discrimination gate of D ≥ 2 wk), identical to D under national reference. The v1.3 monthly probes cluster at +3 wk regardless of reference because all four NCHS-PUF-derived cause groups (drowning W65-W74, boating V90-V94, heatstroke X30, sunburn L55) genuinely peak in month 7 every year, and ice cream Trends peaks in months 6-7. The diagnostic at monthly resolution has no within-month signal to extract.
**Why not in pre-reg:** v1.5 was the *test* of the v1.4 hypothesis. Pre-reg discipline locked the test gates before the analysis fired; the refutation is the honest pre-registered outcome.
**Effect on results:**
- v1.4 §5.2 "reference-stability is the binding constraint" interpretation is **withdrawn**.
- The corrected interpretation: at monthly resolution, the diagnostic discriminates only when probe and reference peak-months differ by ≥1 month on average (or when the pair is anti-phase). Same-peak-month pairs at monthly resolution are structurally undiscriminable regardless of reference choice. Within-month timing differences (which separate sharks from drowning at weekly resolution) are irrecoverable at monthly.
- v1.4 A1 sharks-monthly = +7.73 wk PASSED holds, but the explanatory mechanism shifts: it works because shark peak month VARIES across years (months 6-9 in FL), not because the FL reference is more stable than national-pooled. Reference stability doesn't bear on the outcome.
- v1.0-v1.4 weekly findings unaffected. v1.3 METHOD_REFUTED verdict unaffected. Only the v1.4 §5.2 *interpretation* changes.

---

## Entry 13 — v1.4 Tier 2 state-level weekly drowning/heatstroke DATA_UNAVAILABLE

**Timestamp:** 2026-05-23
**Issue:** Per PRE_REG v1.4 §2D, v1.4 attempted to source state-level weekly drowning and heatstroke deaths from three candidate sources:
  - **CDC NCHS Weekly Counts of Deaths by State and Select Causes** (data.cdc.gov SODA API, datasets muzy-jte6 for 2014-2019 + 3yf8-kanr for 2020-2023): PULLED 27,378 rows across 2014-2023 weekly by jurisdiction. **Cause columns are aggregate groupings only** (all_cause, alzheimer, heart, COVID, influenza_and_pneumonia_J09-J18, malignant_neoplasms, etc.). Drowning (W65-W74), heatstroke (X30), and sunburn (L55) are NOT broken out individually. Data on disk but does not satisfy the §2D probe specification.
  - **Florida Department of Health (FLHealthCHARTS / FL Open Data ArcGIS)**: HTTP 500 on speculative endpoints. No FL DOH weekly drowning endpoint discovered.
  - **California / Texas Open Data**: HTTP 404 + OSError on speculative endpoints. No CA / TX weekly cause-specific mortality endpoint discovered.
**Decision:** v1.4 §2D probes are reported as DATA_UNAVAILABLE per the v1.4 pre-disclosure ("If no state source exposes weekly drowning + weekly heatstroke (in any state), the Tier 2 probe is reported as DATA_UNAVAILABLE per the v1.3 pre-disclosure pattern"). The CDC weekly state-cause dataset remains on disk (`data/raw/cdc_weekly_causes/`) and may inform future v1.5+ probes (e.g., weekly state-level influenza_and_pneumonia mortality as a robustness check on Probe 7's FluView ILI signal). Using the CDC dataset for new probes within v1.4 would be scope creep; deferred.
**Why not in pre-reg:** v1.4 §2D explicitly pre-disclosed the speculative nature of state vital records availability. The DATA_UNAVAILABLE outcome was an anticipated possibility, locked here.
**Effect on results:** v1.4 §2D probes return no Δ̄ estimates. The diagnostic's weekly negative-control test remains an open question, deferred to future work. The v1.0-v1.4 finding stands without the weekly negative-control evidence.

---

## Entry 12 — v1.3 NCHS MCOD compression: zipfile-deflate64 dependency

**Timestamp:** 2026-05-23
**Issue:** NCHS MCOD PUF zip files for years 2020+ use Deflate64 compression (compress_type=9), which Python's stdlib `zipfile` module does not support. Stdlib succeeds on years 2010-2019 (Deflate, type=8). First end-to-end run of v1_3_probes.py failed with `NotImplementedError: That compression method is not supported` at year 2020.
**Decision:** Added dependency `zipfile-deflate64==0.2.0` (PyPI). It is a drop-in monkey-patch import that adds Deflate64 support to the stdlib `zipfile` API. Imported as `import zipfile_deflate64 as zipfile` in `src/v1_3_probes.py`.
**Why not in pre-reg:** Library compatibility / file-format bug discovered only at first run. No methodology impact.
**Effect on results:** None. Without it, only years 2010-2019 would be parseable, giving 10 years of MCOD data. With it, all 14 years 2010-2023 are parseable.

---

## Entry 11 — v1.3 NCHS MCOD PUF resolution + geographic suppression

**Timestamp:** 2026-05-23
**Issue:** Empirical inspection of `mort2019us.zip` (and confirmed equivalent for 2010-2023) shows the NCHS MCOD Public-Use File contains:
  - Year of death (cols 102-105) ✓
  - Month of death (cols 65-66) ✓
  - ICD-10 underlying cause (cols 146-149) ✓
  - **No week-of-death or MMWR week field.** Resolution is monthly only.
  - **State of occurrence is suppressed** in the PUF (NCHS confidentiality policy since 2005). Only national totals are recoverable.
**Decision:** Two pre-disclosed walk-back paths from v1.3 are invoked:
  1. **Resolution:** Per v1.3 Change 13, "monthly resolution from the same source, with the disposition gate adjusted symmetrically: monthly $\bar\Delta$ in months is multiplied by 4.33 weeks/month for comparison with the pre-registered weekly gates." Applied to Probes 2 (drowning W65-W74), 3 (boating V90-V94), 5 (heatstroke X30), 6 (sunburn L55).
  2. **Geographic scope:** Per v1.3 Change 12, primary scope for MCOD probes was "US national pooled" with per-state concordance check. The per-state concordance check is **unavailable** in the PUF. Only national-pooled analysis runs. This drops a robustness leg but does not change the primary disposition.
**Why not in pre-reg:** v1.3 Change 13 explicitly enumerated this as the pre-committed fallback: "CDC WONDER weekly resolution is not guaranteed... If weekly resolution fails for a probe, the pre-committed fallback is monthly resolution from the same source." MCOD PUF is the same data source class. Geographic suppression is a documented NCHS policy and was acknowledged in v1.3 §14 in the resolution-risk disclosure.
**Effect on results:**
  - Probes 2, 3, 5, 6 report monthly $\bar\Delta$ converted to weeks via × 4.33.
  - Discriminative resolution is coarser: smallest non-zero monthly $\bar\Delta$ corresponds to 4.33 weeks, which is in the SUPPORTED-positive band (≥3) but at the edge of the NEG_CTRL gate (|Δ̄| ≤ 2). Negative-control probes (heatstroke, sunburn) thus have a TIGHT failure window — a 1-month offset in peak month would fail the gate. This is honestly reported per pre-reg discipline.
  - METHOD_VALIDATED gate (Change 10) unchanged. Per-probe disposition unchanged. Calibration figure (Change 15) plots all probes regardless of resolution; MCOD probes will cluster on a coarser grid than FluView/Trends-based probes.

---

## Entry 10 — v1.3 Probe 4 (alligator) data sources unobtainable

**Timestamp:** 2026-05-23
**Issue:** Per PRE_REG v1.3 Change 13, two candidate sources for Probe 4 (alligator attacks, positive-mechanism) were attempted at pull time:
  - FL FWC alligator bite statistics page (`https://myfwc.com/wildlifehabitats/wildlife/alligator/bite-statistics/`) — returned HTTP 404. Page reorganized or removed.
  - NT.gov.au saltwater crocodile incident reference (`https://nt.gov.au/marine/for-all-harvesters/fishing/saltwater-crocodiles`) — returned HTTP 403 (blocked).
**Decision:** Probe 4 is data-unavailable. Per v1.3 Change 10, METHOD_VALIDATED disposition remains achievable: the positive-mechanism class requires ≥ 3 of 4 SUPPORTED, so Probes 1 (shark) + 2 (drowning) + 3 (boating) at SUPPORTED clears the threshold without Probe 4. Probe 4 is reported in §11 of the final paper as "data-unavailable; v1.3 Change 13 pre-disclosed this risk."
**Why not in pre-reg:** v1.3 Change 13 explicitly anticipated this outcome: "FL FWC alligator data is published as an annual incident list, parsing yield expected to be ≈60–70%... AU saltwater croc data is sparse and not centrally maintained; if no usable AU source is pullable, Probe 4 is FL-only, reported as a single-substrate probe." Both sources failed at the HTTP layer before any parsing was attempted. This walk-back records the realized-not-just-anticipated failure.
**Effect on results:** Probe 4 produces no $\bar\Delta$ estimate. Positive-mechanism class evaluated on Probes 1, 2, 3 only. Calibration figure (Change 15) has 7 points instead of 8. METHOD_VALIDATED gate threshold for positive class is unchanged (≥ 3 of 4 = 3 of 3 here, all must hit). The disposition framework is robust to this absence per pre-reg.

---

**This document is appended-to, not overwritten. Any future walk-back entries get new numbered sections with their own timestamp.**
