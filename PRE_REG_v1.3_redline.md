# Pre-Registration v1.3 — Redline to v1.2

**Document:** Redline to PRE_REG_v1.2_redline.md (which redlines v1.1, which redlines v1.0).
**Date:** 2026-05-23
**Author:** Nathan Humphrey
**Status:** Pre-data-pull for v1.3 probe suite. Locked on first commit. All predictions, disposition gates, and analysis rules below are pre-registered and not modifiable post-pull. The shark/ice-cream pipeline (v1.0–v1.2) is unaffected by this redline; v1.3 adds a multi-probe calibration suite alongside.

**Cross-references:**
- [PRE_REG_v1.0.md](PRE_REG_v1.0.md) — locked 2026-05-19
- [PRE_REG_v1.1_redline.md](PRE_REG_v1.1_redline.md) — locked 2026-05-19
- [PRE_REG_v1.2_redline.md](PRE_REG_v1.2_redline.md) — locked 2026-05-20

---

## 1. Trigger for v1.3

v1.0–v1.2 calibrated the peak-phase-offset diagnostic on the shark / ice-cream pair across 23 regions. Florida headline: $\bar\Delta = +6.29$ wk, 95% CI [2.86, 9.43], frac_positive = 0.857, n = 7 qualifying years — **H1 SUPPORTED**. Other regions split across SUPPORTED / PARTIAL / REFUTED per substrate and N. The paper as currently drafted (v0.1) is a single-pair demonstration: the method's diagnostic claim (§8 of v1.0) is asserted but not externally validated.

**The methodological question v1.3 answers:** *Does the peak-phase-offset diagnostic produce the predicted sign and magnitude across other suspected-confound pairs, including cases where the mechanism predicts no offset (negative control) and cases where the mechanism predicts opposite-phase peaks (anti-phase control)?*

A single positive replication (drowning, expected $\bar\Delta > 0$) would show the method generalizes. A *three-class probe matrix* — positive-mechanism + negative-control + anti-phase — converts the claim from "the method worked on a second example" to "the method's sign and magnitude track the mechanism's prediction across all three predicted regimes." The latter is the calibration evidence the methods-paper framing needs.

This is **not** a re-running of v1.2 with more data on the same hypothesis. The v1.0–v1.2 hypothesis space (H1–H4 on sharks vs ice cream) is closed. v1.3 introduces a *new and separate* set of hypotheses (H5–H11 below) on different variable pairs, each with its own pre-registered prediction and disposition gate. The shark result is preserved as the motivating example; the probe suite is the calibration.

---

## 2. Changes from v1.2

### Change 8 — Probe matrix (new §10)

Eight probes total. The shark/ice-cream pair (FL primary) carries forward as Probe 1; v1.3 adds Probes 2–8.

| # | Probe (incident series) | Reference series | Class | Pre-reg sign | Pre-reg $\bar\Delta$ (weeks) | Hypothesis |
|---|---|---|---|---|---|---|
| 1 | Shark attacks, FL (GSAF) | "ice cream" Trends | positive-mechanism | + | 4 to 8 | H1 (carries forward from v1.0 §2.1) |
| 2 | Drowning deaths, W65–W74 | "ice cream" Trends | positive-mechanism | + | 4 to 8 | H5 |
| 3 | Boating fatalities, V90–V94 | "ice cream" Trends | positive-mechanism | + | 4 to 8 | H6 |
| 4 | Alligator attacks, FL FWC | "ice cream" Trends | positive-mechanism | + | 4 to 8 | H7 |
| 5 | Heatstroke deaths, X30 | "ice cream" Trends | negative-control | 0 | −2 to +2 | H8 |
| 6 | Sunburn / UV deaths, L55 | "ice cream" Trends | negative-control | 0 | −2 to +2 | H9 |
| 7 | Influenza-like illness (FluView ILINet) | "ice cream" Trends | anti-phase | − | −20 to −30 | H10 |
| 8 | Ski/snowboard injuries (Trends "ski" interest as injury proxy) | "ice cream" Trends | anti-phase | − | −20 to −30 | H11 |

**The reference series is "ice cream" Google Trends search interest in all probes.** This is deliberate: each probe asks whether the *seasonal-confound-mediated lag structure* of a second variable against ice cream produces the predicted offset. By holding the reference fixed, the probe series's mechanism is the only thing varying, and the diagnostic's discriminative validity is testable across the three classes.

### Change 9 — Mechanism predictions, locked

**H5 (Drowning):** Drowning deaths peak after ice cream by mean Δ ≥ 3 weeks, CI excluding zero, ≥75% of qualifying years positive. Mechanism: ambient temperature drives ice cream search on short latency (≤1 wk); water temperature drives recreational water exposure on multi-week thermal-mass latency + summer-vacation calendar effects; drowning incidence tracks exposure. Same two-pathway structure as sharks, broader and higher-N substrate. Expected magnitude band: 4–8 weeks, mirroring sharks.

**H6 (Boating):** Boating fatalities peak after ice cream by mean Δ ≥ 3 weeks, CI excluding zero, ≥75% positive. Mechanism: ambient temperature drives ice cream; water temperature + season + holiday-weekend recreational-boating concentration drives boating exposure on multi-week lag. Expected band: 4–8 weeks.

**H7 (Alligator):** Alligator attacks in FL peak after ice cream by mean Δ ≥ 3 weeks, CI excluding zero, ≥75% positive. Mechanism: ambient temperature drives ice cream; water temperature + reptilian thermoregulation (alligators are more active at warmer water temperatures) + human water/shoreline exposure drives encounter rate on multi-week lag. Expected band: 4–8 weeks. *Note:* alligator incident counts are sparse (≈8–10 per year nationally per FWC); the gate is unchanged but a no-qualifying-years outcome is reported descriptively rather than as REFUTED, per v1.0 §7.1 zero-event convention.

**H8 (Heatstroke — negative control):** Heatstroke deaths peak with $|\bar\Delta| \leq 2$ weeks against ice cream. Mechanism: heatstroke is a *direct* causal response to ambient temperature, not a confounded pairing. Both ice cream and heatstroke respond to ambient temperature on short latency. Predicted offset is near-zero or slightly negative (heatstroke may lag temperature by 0–1 weeks via cumulative-exposure / dehydration effects). **This is the discriminative test of the diagnostic.** If the method reads heatstroke as $\bar\Delta = +5$, the method would be a positive-bias detector (always finds positive offsets); reading $\bar\Delta \approx 0$ on heatstroke confirms the method discriminates *shared-confound with different latencies* from *shared causal driver with no latency separation*.

**H9 (Sunburn — negative control):** Sunburn / UV-related deaths peak with $|\bar\Delta| \leq 2$ weeks against ice cream. Mechanism: sunburn (L55) is a direct UV-exposure response with hours-to-days latency; ice cream is a direct temperature/UV-correlated response with days-to-week latency. No multi-week separation expected. Replicates H8 with a different direct-response variable.

**H10 (Influenza — anti-phase):** Influenza-like illness (ILINet weekly percent-of-visits) peaks with $\bar\Delta \leq -15$ weeks against ice cream. Mechanism: ice cream peaks late July / early August (NH); ILI peaks January / February. Difference: 5–6 months. Expressed as week-difference: $\bar\Delta = -20$ to $-30$ weeks. This is a sign-discipline test: the diagnostic must produce a strongly negative offset when the probe's seasonal peak is in winter.

**H11 (Ski/snowboard — anti-phase):** Google Trends search interest for "ski" peaks with $\bar\Delta \leq -15$ weeks against "ice cream" Trends. Mechanism: skiing peaks Jan–Feb; ice cream peaks Jul–Aug. Trends-vs-Trends pair avoids any external incident-source dependency. Treated as a methodological null-pair-with-opposite-phase. Expected band: −20 to −30 weeks.

### Change 10 — Calibration disposition (paper-level claim, new §11)

The paper-level methodological claim from v1.0 §8 is operationalized as a single disposition over the v1.3 probe suite. **METHOD_VALIDATED** iff *all three* hold:

1. **Positive-mechanism class:** ≥ 3 of 4 positive-mechanism probes (Probes 1, 2, 3, 4) meet the SUPPORTED gate ($\bar\Delta \geq 3$, CI excluding zero, ≥75% positive years).
2. **Negative-control class:** ≥ 1 of 2 negative-control probes (Probes 5, 6) meet the NEG_CTRL_PASSED gate ($|\bar\Delta| \leq 2$).
3. **Anti-phase class:** ≥ 1 of 2 anti-phase probes (Probes 7, 8) meet the ANTI_PHASE_PASSED gate ($\bar\Delta \leq -15$).

**METHOD_PARTIAL** if exactly one class fails its threshold. **METHOD_REFUTED** if two or more classes fail. The specific probe-level failures are enumerated in §11 of the final paper regardless of overall disposition.

**Pre-committed:** the disposition is computed *once*, on the locked pipeline output, after all probes have run end-to-end. No re-running of an individual probe after seeing its result. No swapping in alternative ICD codes, alternative Trends keywords, or alternative geographic scopes once the v1.3 pull has fired and v1.3 results are read.

### Change 11 — Trends-source robustness (new §12)

To address single-source dependency on Google Trends, **Wikipedia pageviews** is pulled as a second search-interest proxy for the reference series:

- Articles: `Ice_cream` (en.wikipedia.org), daily pageviews via Wikimedia REST API.
- Time range: 2015-07-01 (API floor) to 2024-12-31.
- Aggregation: daily → ISO week sum.
- Use: for each probe with SUPPORTED disposition, recompute $\bar\Delta$ using Wikipedia pageviews in place of Google Trends as the reference series. Report concordance.

**Trends-source-robustness gate:** A probe's SUPPORTED disposition is considered Trends-source-robust if the Wikipedia-substituted $\bar\Delta$ falls within ±1.5 weeks of the Google-Trends $\bar\Delta$. Probes failing this gate are flagged as *Trends-source-dependent* but are not retroactively downgraded — the disposition gate is locked on the Google-Trends primary analysis.

**Limitation acknowledged pre-pull:** Wikipedia pageviews start mid-2015, so the Wikipedia-substituted analysis covers fewer years than the Google-Trends primary. Reported as-is.

### Change 12 — Geographic scope per probe (new §13)

| Probe | Primary geographic scope | Concordance scope |
|---|---|---|
| 1 Shark | FL state (per v1.0) | Carried from v1.2 (23 regions) |
| 2 Drowning | US national pooled (CDC WONDER) | Per-state: FL, NC, SC, GA, CA, TX, plus v1.2 US additions |
| 3 Boating | US national pooled | Per-state subset above |
| 4 Alligator | FL (FWC primary jurisdiction) | AU saltwater croc as cross-substrate (if data available; see Change 14) |
| 5 Heatstroke | US national pooled | Per-state subset above |
| 6 Sunburn | US national pooled | Per-state subset above |
| 7 Influenza | US national (CDC FluView ILINet) | HHS Region 4 (FL-containing) |
| 8 Ski/snowboard | US national (Google Trends US) | CO, UT (ski-state subset) |

**Rationale:** National pooling maximizes statistical power for the calibration claim. Per-state concordance check confirms the calibration is not an artifact of a single geographic substrate. CDC WONDER caps low-N geographic strata via cell suppression; per-state CDC WONDER results will report which states are suppressed and which are above the reporting threshold.

### Change 13 — Resolution-risk disclosure (new §14)

Pre-pull resolution feasibility honestly stated:

- **CDC WONDER weekly resolution is not guaranteed.** The public WONDER Underlying Cause of Death database supports MMWR-week grouping but cells may be suppressed for low counts (n < 10). If weekly resolution fails for a probe, the pre-committed fallback is monthly resolution from the same source, with the disposition gate adjusted symmetrically: monthly $\bar\Delta$ in months is multiplied by 4.33 weeks/month for comparison with the pre-registered weekly gates. This monthly fallback is locked here; no later re-computation after seeing results.
- **HCUP NEDS (ED visits) is restricted access.** Heatstroke ED visits would have been the strongest negative-control instrument but require institutional access. v1.3 uses heatstroke *deaths* (X30) only, with N-power limitation honestly reported.
- **FL FWC alligator data** is published as an annual incident list, parsing yield expected to be ≈60–70% mirroring GSAF (per `walk_back.md` Entry 5).
- **AU saltwater croc data** is sparse and not centrally maintained; if a usable AU source is not pullable, Probe 4 is FL-only, reported as a single-substrate probe.

### Change 14 — Year-wise LOOCV per probe (new §15)

For every probe with N ≥ 5 qualifying years, the analysis is re-run under leave-one-year-out: drop calendar year $y$, recompute $\bar\Delta$, repeat for all years. A probe is **LOOCV-stable** if its disposition (SUPPORTED / PARTIAL / REFUTED, or PASSED for controls) is invariant under any single-year deletion. LOOCV-unstable probes are flagged but not retroactively downgraded; the locked disposition is the full-data result.

### Change 15 — Calibration figure (new §16)

A new headline figure (`figures/fig4_calibration.png`) is produced: scatter of pre-registered $\bar\Delta$ midpoint (x-axis, per Change 8 table) vs measured $\bar\Delta$ with 95% bootstrap CI (y-axis), one point per probe. The unity line y = x is drawn. A probe's measured-vs-predicted match is the per-probe calibration evidence; the across-probe slope and intercept summarize the diagnostic's predictive validity.

### Change 16 — Paper repositioning (§ titles only; content rules unchanged)

The v0.1 paper draft is shark-only and titled "A pre-registered phase-offset analysis of the shark attack and ice cream consumption association." The v0.2 draft (post-v1.3 pipeline) is repositioned to:

> *"Peak-phase offset as a method for distinguishing shared-confound from direct-causation in epidemiologic time series: calibration against eight pairs."*

The shark/ice-cream pair is the motivating example (kept verbatim from v0.1). The probe suite is the calibration. Publication target unchanged: *The American Statistician*. Secondary / tertiary unchanged.

### Change 17 — Pull-then-freeze discipline

The data pulls for Probes 2–8 are fired *after* this v1.3 redline is committed, mirroring the v1.0 §1 / v1.2 lock-then-pull discipline. The manifest entries for v1.3 raw data carry retrieval timestamps after the commit hash of this document.

---

## 3. Summary of v1.2 → v1.3 deltas

| Section | v1.2 | v1.3 | Effect |
|---|---|---|---|
| Hypothesis set | H1–H4 (sharks vs ice cream) | + H5–H11 (7 new probes) | 8-probe matrix |
| Disposition rule | Per-region SUPPORTED/PARTIAL/REFUTED on H1 | + Per-probe disposition + paper-level METHOD_VALIDATED | Calibration claim added |
| Reference series | "ice cream" Trends (one series) | "ice cream" Trends + Wikipedia (robustness) | Trends-source robustness |
| Data sources | Trends + GSAF + NOAA + USDA | + CDC WONDER + FluView + Wikipedia + FL FWC | 4 new sources |
| Geographic scope | 23 regions (sharks) | + national pooled + per-state concordance per probe | Two-scope per probe |
| Figures | fig1 (NH/SH) + fig2 + fig3 + alaska/elpaso | + fig4_calibration | Headline calibration plot |
| Paper title | shark/ice-cream descriptive | methods paper, calibration-suite framing | Repositioning |

---

## 4. Pre-commitments carried forward verbatim

All v1.0 + v1.1 + v1.2 pre-commitments stand. Specifically:

- v1.0 §5.1 peak-week identification rule (3-week centered rolling mean, focal weeks 18–40 NH / 44–52 ∪ 1–16 SH per v1.2 Change 6, tie → earlier week, min raw count ≥ 1).
- v1.0 §5.3 bootstrap CI procedure (B = 10,000 resamples, fixed seed).
- v1.0 §6.3 COVID 2020 exclusion in primary, included as sensitivity (§6.3 applies to all probes uniformly).
- v1.0 §7.4 walk_back.md discipline for any unregistered post-hoc decisions.

For Probes 2–8, the same peak-identification rule (§5.1) and bootstrap procedure (§5.3) apply. The focal-week window for NH-only probes 2–6 is weeks 18–40 (matches NH sharks). For Probes 7–8 (winter-peak series), the focal window is symmetrically widened to ISO weeks **{44..52} ∪ {1..16}** to capture winter peaks, mirroring v1.2 Change 6's SH-window construction. This is locked here pre-pull.

---

## 5. Negative pre-commitments (locked)

- The probe list above is closed. No probes added after v1.3 pipeline fires. If post-result inspection suggests additional probes (e.g., "lightning strikes would be informative"), that requires a v1.4 redline with explicit justification.
- The disposition gates in Change 8 are not relaxed. Heatstroke threshold $|\bar\Delta| \leq 2$ is not widened to 3 or 4 after seeing results.
- The ICD-10 code lists are locked: W65–W74 for drowning (W65 drowning while in bath-tub through W74 unspecified drowning), V90–V94 for boating (V90 accident to watercraft causing drowning through V94 other and unspecified water transport accidents), X30 for excessive natural heat, L55 for sunburn. No code substitution after pull.
- The reference series is "ice cream" — no swapping to "ice cream sundae" or "ice cream sandwich" or alternative variants.
- METHOD_VALIDATED is computed exactly once on the locked output.

---

## 6. Walk-back applicability

Any post-pull pipeline decision not registered above (CDC WONDER pagination strategy, FluView format quirks, Wikipedia API redirect handling, FL FWC PDF parsing edge cases) follows v1.0 §7.4 — appended to `walk_back.md` with timestamp, rationale, and effect on results. Walk-back is for *pipeline implementation details*; methodology decisions live in this document and require a v1.4 redline.

---

**End v1.3 redline. Lock on commit. Any further methodology modification requires v1.4 redline.**
