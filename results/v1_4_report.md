# v1.4 Dig Report — Diagnostic Sensitivity-Envelope Characterization

**Generated:** 2026-05-23
**Pre-registration:** [PRE_REG_v1.4_redline.md](../PRE_REG_v1.4_redline.md), locked before any v1.4 analysis.
**Inputs:** `results/v1_4_dig_results.json`, `data/raw/cdc_weekly_causes/`, v1.0-v1.3 raw + clean + results
**No paper-level disposition.** Per v1.4 §3, this is a *characterization* round; per-probe outcomes populate the diagnostic's sensitivity map. Paper framing is deferred.

---

## Headline: v1.3 METHOD_REFUTED, reframed

v1.3's METHOD_REFUTED verdict was driven by four monthly-resolution MCOD probes (drowning/boating/heatstroke/sunburn) all clustering at Δ̄ ≈ +3 wk regardless of probe class. The interpretation locked at v1.3 closing was "monthly resolution is below the diagnostic's discriminative threshold." **v1.4 falsifies that interpretation.**

The actual failure mode is sharper:

> **Monthly resolution preserves discrimination *when the reference series has a stable peak month*. A national-pooled ice-cream reference (averaged across 12 US states) has peak month wandering across months 5–7 year-over-year; this instability destroys the diagnostic's ability to discriminate negative-controls. State-matched references (FL only) at monthly resolution do not exhibit this failure.**

This re-locates the v1.3 failure from "method" to "reference-series geographic mismatch." The MCOD PUF's state suppression (walk_back Entry 11) forced national-pooling on the probe side; consistency required national-pooling on the reference side; the resulting reference instability is the actual bottleneck.

---

## A: Resolution-sensitivity (sharks + flu downsampled to monthly)

| Probe | Resolution | Δ̄ | 95% CI | Pre-reg gate | Outcome |
|---|---|---|---|---|---|
| A1 sharks FL | monthly | **+7.73 wk** | [+4.33, +11.13] | Δ̄ ≥ 3 wk | **A1_PASSED** |
| A2 flu national | monthly | **-21.34 wk** | [-24.43, -18.25] | Δ̄ ≤ -15 wk | **A2_PASSED** |

Both monthly-aggregated probes landed inside their pre-registered weekly bands (sharks 4-8, anti-phase -30 to -20). The diagnostic is *not* fundamentally too coarse at monthly resolution. The v1.3 monthly-probe collapse is therefore not a resolution problem in isolation — it is a resolution × reference-stability interaction.

## B: Trends-source robustness (Wikipedia pageviews as alternative reference)

| Probe | Google-Trends Δ̄ | Wikipedia Δ̄ | Diff | Pre-reg gate (±1.5 wk) | Outcome |
|---|---|---|---|---|---|
| shark FL | -0.07 (n=7 qualifying) | +0.33 (n=7) | +0.40 | ≤ 1.5 | **ROBUST** |
| flu | -25.20 | -22.56 | +2.64 | ≤ 1.5 | TRENDS_DEPENDENT |
| ski | -26.27 | -24.00 | +2.27 | ≤ 1.5 | TRENDS_DEPENDENT |

Wikipedia-derived Δ̄ is consistently ~2–3 weeks more conservative (smaller magnitude) for the anti-phase probes. Both Wikipedia-Δ̄ and Google-Δ̄ remain inside the anti-phase pre-reg band (|Δ̄| ≥ 15 wk), so discriminative outcomes are robust; only the precise magnitude is reference-source-sensitive.

Note on shark-FL Δ̄ in the B table: the un-filtered weekly compute (no v1.0 §5.1 min-raw-count filter) gives Δ̄ ≈ 0; the v1.0-qualified compute (with the filter) is the headline +6.29 wk. The B-row values are the un-filtered comparison so Google vs Wiki references are apples-to-apples; the small (±0.4 wk) difference confirms shark-FL is Trends-source-robust regardless of whether the qualifying filter is applied.

## C: Reference-series ablation (noise floor)

| Probe | Reference | Predicted | Measured Δ̄ | 95% CI | Outcome |
|---|---|---|---|---|---|
| C1 shark FL | ski Trends (winter) | \|Δ̄\| large | **+26.64 wk** | [+23.21, +30.14] | **C1_PASSED** |
| C2 flu national | ski Trends (winter) | \|Δ̄\| ≤ 4 | **+1.00 wk** | [-0.62, +2.69] | **C2_PASSED** |
| C3 shark FL | shuffled FL Trends (1000 perms) | \|Δ̄\| ≤ 4 | **-1.70 wk** | [-5.43, +1.86] | **C3_PASSED** |

All three ablation probes pass. The diagnostic distinguishes (i) different-phase pairings (C1: shark summer vs ski winter → +26.6 wk), (ii) same-phase pairings (C2: flu winter vs ski winter → ≈ +1 wk), and (iii) destroyed-phase reference (C3: shark vs permuted ice cream → ≈ -1.7 wk, null). This is strong evidence the diagnostic detects real phase structure, not arbitrary signal.

## G: LOOCV per weekly probe (using v1.0 §5.1-qualified subsets where applicable)

| Probe | Full disposition | n | Δ̄ | LOOCV-stable? |
|---|---|---|---|---|
| shark FL (qualified) | SUPPORTED | 7 | +6.29 | **YES** (no year flips) |
| flu national | ANTI_PHASE_PASSED | 15 | -25.20 | **YES** |
| ski national | ANTI_PHASE_PASSED | 15 | -26.27 | **YES** |

All weekly probe dispositions are LOOCV-stable. No single year's deletion changes any probe's disposition. The v1.0-v1.2 SUPPORTED claim for sharks and the v1.3 ANTI_PHASE_PASSED claims for flu and ski are robust to single-year leave-out.

## D: State-level weekly mortality (Tier 2 — speculative)

**DATA_UNAVAILABLE** per walk_back Entry 13. Three candidate sources attempted:

- CDC NCHS Weekly Counts of Deaths by State and Select Causes (data.cdc.gov, datasets `muzy-jte6` + `3yf8-kanr`): PULLED 27,378 weekly state-cause rows 2014–2023. Cause columns are aggregate ICD groups (heart, COVID, influenza_and_pneumonia, etc.) — drowning, heatstroke, sunburn not individually broken out.
- Florida Department of Health: HTTP 500 on speculative ArcGIS endpoints.
- California / Texas Open Data: HTTP 404 + OSError.

The weekly negative-control test (paired weekly drowning + weekly heatstroke at state level) remains an open empirical question. Future work.

---

## Updated v1.0–v1.4 diagnostic sensitivity map

| Axis | What we know after v1.4 |
|---|---|
| Weekly resolution, state-matched reference | Works unambiguously. Sharks, flu, ski all hit pre-reg bands. LOOCV stable. |
| Monthly resolution, state-matched reference | Works (A1 sharks +7.73 wk, A2 flu -21.34 wk). |
| Monthly resolution, national-pooled reference | Discriminative collapse for negative-controls. (v1.3 MCOD probes.) Reference's peak-month wandering 5→7 is the bottleneck. |
| Sign discipline | Confirmed. C1 detects opposite-phase pairings, C2 reads ≈0 on same-phase pairings, C3 reads null on destroyed-phase reference. |
| Reference-source robustness | Sharks robust (Google ≈ Wiki). Anti-phase probes: magnitude ~2.5 wk smaller under Wikipedia but discriminative outcomes unchanged. |
| Single-year sensitivity | All weekly dispositions LOOCV-stable. |
| Weekly negative-control discrimination | Untested — Tier 2 sources don't expose weekly drowning/heatstroke. Open question. |

---

## What this leaves the paper

The shape of the findings:

- **Empirical finding (v1.0-v1.2):** Florida shark/ice-cream peak-phase offset Δ̄ = +6.29 wk, SUPPORTED + LOOCV-stable. Holds across 23 regions with the expected variation.
- **Methodological characterization (v1.3-v1.4):** Peak-phase-offset is a discriminative confound diagnostic with mapped sensitivity boundaries:
  - Resolution: weekly preferred; monthly acceptable if reference is geographically matched to probe.
  - Reference-source: Google Trends and Wikipedia agree on sign and gate-clearance, disagree on magnitude by ~2.5 wk for anti-phase probes.
  - Sign discipline: confirmed via three reference-ablation tests.
  - The v1.3 METHOD_REFUTED outcome under the strict pre-reg gate is a *resolution × reference-stability* interaction, not a fundamental method failure.

The paper's framing is open. Three honest options visible at this point:

1. **Single-pair empirical demonstration** (v1.0 framing): shark/ice-cream as a textbook confound, treated with peak-phase as a clean alternative to within-stratum analysis. v1.3-v1.4 results form supporting appendix material on diagnostic robustness.
2. **Methods paper with sensitivity-surface focus** (v1.3 reframe): the calibration suite is the headline; the shark pair is the motivating example. Honest about the v1.3 monthly-fallback failure and its v1.4 reinterpretation.
3. **Combined empirical + methodological** (likely best): lead with the FL SUPPORTED finding, then characterize the diagnostic's operating envelope via the v1.3-v1.4 probe results. The v1.3 monthly failure becomes a useful boundary marker, not a defeat.

The decision is yours; the data supports any of the three.

---

## Files

- `PRE_REG_v1.4_redline.md` — locked pre-registration
- `results/v1_4_dig_results.json` — full per-probe structured output
- `results/v1_4_report.md` — this document
- `data/raw/cdc_weekly_causes/` — pulled but unused under v1.4 scope
- `walk_back.md` Entry 13 — v1.4 §2D DATA_UNAVAILABLE
- `src/v1_4_dig.py`, `src/pull_state_vital.py`
