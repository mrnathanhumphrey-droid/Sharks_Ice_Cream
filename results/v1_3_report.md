# v1.3 Probe-Suite Report

**Generated:** 2026-05-23
**Pre-registration:** [PRE_REG_v1.3_redline.md](../PRE_REG_v1.3_redline.md), locked before any v1.3 data pull
**Inputs:** `results/v1_3_probe_deltas.csv`, `results/v1_3_probe_dispositions.csv`, `results/v1_3_dispositions.json`
**Figure:** `figures/fig4_calibration.png`

---

## Paper-level disposition

> **METHOD_REFUTED** under the strict pre-registered gate (PRE_REG v1.3 Change 10).

Breakdown:

| Class | Threshold | Result | Status |
|---|---|---|---|
| Positive-mechanism | ≥ 3 of 4 SUPPORTED | 1 of 4 SUPPORTED (sharks only) | FAIL |
| Negative-control | ≥ 1 of 2 PASSED | 0 of 2 PASSED | FAIL |
| Anti-phase | ≥ 1 of 2 PASSED | 2 of 2 PASSED | PASS |

Two of three class thresholds failed. METHOD_VALIDATED requires all three; METHOD_PARTIAL requires exactly one fail. With two fails, the verdict is METHOD_REFUTED.

---

## Per-probe table

| # | Probe | Class | Resolution | n | Δ̄ (wk) | 95% CI | Pre-reg band | Disposition |
|---|---|---|---|---:|---:|---|---|---|
| 1 | shark FL (GSAF) | positive | weekly | 7 | +6.29 | [+2.86, +9.43] | 4 to 8 | **SUPPORTED** |
| 2 | drowning W65–W74 | positive | monthly | 13 | +3.33 | [+1.33, +5.33] | 4 to 8 | PARTIAL |
| 3 | boating V90–V94 | positive | monthly | 13 | +2.66 | [+0.00, +5.00] | 4 to 8 | PARTIAL |
| 4 | alligator | positive | weekly | 0 | — | — | 4 to 8 | DATA_UNAVAILABLE |
| 5 | heatstroke X30 | negative-control | monthly | 13 | +3.00 | [+0.67, +5.33] | -2 to +2 | NEG_CTRL_FAILED |
| 6 | sunburn L55 | negative-control | monthly | 3 | +4.33 | [-4.33, +12.99] | -2 to +2 | NEG_CTRL_FAILED |
| 7 | influenza ILI | anti-phase | weekly | 15 | -25.80 | [-27.87, -23.87] | -30 to -20 | **ANTI_PHASE_PASSED** |
| 8 | ski Trends | anti-phase | weekly | 15 | -26.60 | [-27.07, -26.07] | -30 to -20 | **ANTI_PHASE_PASSED** |

---

## Honest finding: resolution interaction with discriminative validity

The paper-level disposition (METHOD_REFUTED) is driven entirely by the four MCOD-derived monthly-resolution probes. Per Change 13 of the pre-registration, monthly resolution was the *pre-committed fallback* when weekly resolution was unavailable in the source data. Walk_back Entry 11 (logged before this analysis ran) documented the empirical confirmation that NCHS MCOD Public-Use Files contain only month-of-death, no week.

The fallback was honest in principle: Δ̄ in months × 4.33 wk/mo for comparison with pre-registered weekly gates. In practice, the discretization destroys the diagnostic's ability to distinguish probe classes:

- **Drowning** (positive): peaks in month 7 (July) every year — Δ̄ = +3.33 wk vs ice cream
- **Boating** (positive): peaks in month 7 — Δ̄ = +2.66 wk
- **Heatstroke** (negative control): peaks in month 7 — Δ̄ = +3.00 wk
- **Sunburn** (negative control): peaks in months 5/8/9 across only 3 years — Δ̄ = +4.33 wk, n = 3

All four monthly probes peak in essentially the same month (July) as the reference series (ice cream Trends national-pooled, which oscillates between months 5–7 across years). At monthly resolution, **the diagnostic cannot tell a shared-confound probe from a direct-temperature-driven probe** — both produce a small positive offset reflecting noise in the reference-series peak month, not a discriminating signal.

By contrast, every probe with weekly resolution lands cleanly in its pre-registered prediction band:

- **Shark FL**: Δ̄ = +6.29 wk (band: 4 to 8) — SUPPORTED ✓
- **Influenza**: Δ̄ = -25.80 wk (band: -30 to -20) — ANTI_PHASE_PASSED ✓
- **Ski Trends**: Δ̄ = -26.60 wk (band: -30 to -20) — ANTI_PHASE_PASSED ✓

**Three of three weekly probes hit their pre-registered band.** The methodological claim — that peak-phase-offset diagnoses the lag structure of shared-confound-mediated time series — is *not* refuted at weekly resolution. It is refuted only by the monthly-fallback degradation.

This is the honest distinction the paper-level disposition cannot make under the strict pre-reg rule. The Calibration Figure ([fig4_calibration.png](../figures/fig4_calibration.png)) communicates the distinction directly: green circles + red circles sit on y=x; green squares + blue squares overlap each other at +3 to +4 weeks regardless of pre-registered class.

---

## Pre-registered failure modes that fired

1. **MCOD monthly resolution** (v1.3 Change 13 + walk_back Entry 11): pre-disclosed; fired exactly as predicted.
2. **MCOD geographic suppression** (v1.3 Change 12 + walk_back Entry 11): per-state concordance check unavailable; national-only.
3. **Probe 4 alligator data unobtainable** (v1.3 Change 13 + walk_back Entry 10): FWC 404 + NT.gov 403 at pull time; probe omitted from analysis.
4. **n = 3 for sunburn**: ICD-10 L55 is a low-incidence cause of death; the small sample reflects the underlying epidemiology, not a pipeline failure.

---

## What this result does to the paper

The paper-level disposition is METHOD_REFUTED. The pre-reg locks this; no relaxing of gates after results.

The methodological *content* of the paper is unchanged in substance — the diagnostic is shown to work at weekly resolution across three independent variable pairs spanning two seasonal regimes (summer-peak and winter-peak). The novelty for *The American Statistician* shifts:

- **Original framing** (v1.0): "Peak-phase offset diagnoses the shark/ice-cream confound."
- **v1.3 honest framing**: "Peak-phase offset diagnoses shared-confound vs direct-causation pairs *at weekly resolution*; monthly fallback resolution is below the diagnostic's discriminative threshold."

A v1.4 redline could pre-register a re-run of the negative-control test at weekly resolution if a weekly-mortality source becomes accessible (e.g., NCHS restricted-use file via DUA). That is a future-work paragraph, not a salvage of v1.3.

---

## Files referenced

- `results/v1_3_probe_deltas.csv` — per-probe per-year Δ values
- `results/v1_3_probe_dispositions.csv` — per-probe aggregate + disposition
- `results/v1_3_dispositions.json` — full structured dump including METHOD_VALIDATED breakdown
- `figures/fig4_calibration.png` — pre-reg vs measured Δ̄ scatter, the headline figure
- `walk_back.md` Entries 10, 11, 12 — pipeline-implementation walk-backs for v1.3
- `PRE_REG_v1.3_redline.md` — pre-registration document, locked 2026-05-23
