# v1.5 Dig Report — v1.4 hypothesis test

**Generated:** 2026-05-23
**Pre-registration:** [PRE_REG_v1.5_redline.md](../PRE_REG_v1.5_redline.md), locked before any v1.5 analysis fired.
**Headline:** v1.4 reference-stability hypothesis **REFUTED**. Corrected interpretation locked.

---

## H. Reference peak-stability quantification

| Reference | σ peak week | σ peak month | (months × 4.33 wk) |
|---|---|---|---|
| FL Trends | 1.16 wk | 0.83 mo | 3.61 wk |
| CA Trends | 1.06 wk | 0.83 mo | 3.61 wk |
| TX Trends | 1.54 wk | 0.85 mo | 3.70 wk |
| NY Trends | 1.37 wk | 0.89 mo | 3.83 wk |
| National pooled | 0.99 wk | 0.85 mo | 3.70 wk |
| Wikipedia "Ice_cream" | 4.90 wk | 1.30 mo | 5.64 wk |
| National ski | 6.72 wk | 1.82 mo | 7.89 wk |

**State-level and national-pooled Google Trends references have essentially identical peak-month variability** (σ ≈ 0.83-0.89 months). The v1.4 §5.2 framing — "national-pooled reference's peak-month wanders, destabilizing the diagnostic" — was based on an incorrect assumption. National-pooled is no less stable than FL or CA.

The two non-Google references show genuinely higher peak variability: Wikipedia (σ_wk = 4.9 vs Google's ~1) and ski Trends (σ_mo = 1.82 reflecting winter seasonality). These higher σ values explain v1.4's finding that Wikipedia gives different anti-phase magnitudes than Google Trends.

## I. V1.3 MCOD probes re-paired with state-stable references

| Probe | vs FL ref | vs CA ref | vs national (v1.3) |
|---|---|---|---|
| Drowning W65-W74 | +2.66 [+0.67, +4.66] | +2.66 [+0.67, +4.66] | +3.33 [+1.33, +5.33] |
| Heatstroke X30 | +2.33 [+0.00, +4.66] | +2.33 [+0.00, +4.66] | +3.00 [+0.67, +5.33] |
| Boating V90-V94 | +2.00 [-0.67, +4.33] | +2.00 [-0.67, +4.33] | +2.66 [+0.00, +5.00] |
| Sunburn L55 (n=3) | +4.33 [-4.33, +12.99] | +4.33 [-4.33, +12.99] | +4.33 [-4.33, +12.99] |

**Discrimination test** D = $\bar\Delta_{\text{drowning}} - \bar\Delta_{\text{heatstroke}}$, locked gate D ≥ 2 wk:

| Reference | D | Gate |
|---|---|---|
| FL | +0.33 wk | **FAIL** |
| CA | +0.33 wk | **FAIL** |
| National | +0.33 wk | **FAIL** |

**V1.4_HYPOTHESIS_REFUTED.** Drowning and heatstroke are *indistinguishable* at monthly resolution under any reference choice. The v1.3 failure was not a reference-instability artifact.

## J. NZ anomaly investigation (descriptive)

NZ shark peak-week distribution across SH summer envelope (8 seasons with data):

- Early (Nov-Dec, order 0-8): 3/8
- Mid (Jan-mid Feb, order 9-17): 3/8
- Late (mid Feb-Apr, order 18+): 2/8

Reasonably distributed across the SH summer envelope. The v1.2 N=4 qualifying subset that produced $\bar\Delta = -5.75$ was a small-sample fluctuation. n=4 too small to conclude ecology vs artifact; descriptive only per v1.5 §2C.

---

## Corrected interpretation locked

The v1.3 monthly-MCOD-probe discriminative collapse is now understood as:

> **All four NCHS-PUF-derived cause groups (drowning W65-W74, boating V90-V94, heatstroke X30, sunburn L55) genuinely peak in calendar month 7 (July) every year, against an ice-cream reference that also peaks in months 6–7. The diagnostic at monthly resolution has no within-month signal to extract because there is no within-month signal *to* extract at the probe-resolution level. Within-month timing (which distinguishes shark peaks at week 30 from ice-cream peaks at week 27 at weekly resolution) is irrecoverable from monthly-aggregated data.**

This is a structural property of the data + the diagnostic at monthly resolution, **not** a reference-instability artifact. The corrected interpretation is locked in `walk_back.md` Entry 14.

The v1.4 §5.2 reference-instability interpretation is withdrawn. The v1.4 A1 sharks-monthly = +7.73 wk PASSED outcome still holds — but the explanatory mechanism shifts: it works because shark peak month **varies across years** in FL (months 6-9), giving the diagnostic a non-zero average difference against the ice-cream reference (mostly month 6-7). Sharks pass; drowning doesn't, because drowning peak-month is invariant across years.

---

## Updated diagnostic operating envelope (v1.0–v1.5)

| Axis | Status |
|---|---|
| Weekly resolution | **Works.** 3/3 weekly probes hit pre-reg bands; LOOCV-stable. |
| Monthly resolution, probe peak-month varies across years and/or differs from reference peak-month on average ≥ 1 month | **Works.** A1 sharks +7.73; A2 flu -21.34. |
| Monthly resolution, probe and reference both consistently peak in same calendar month | **Cannot discriminate.** Drowning/heatstroke/boating/sunburn all peak month 7; cannot be separated from each other or from null at monthly resolution. **Reference choice does not rescue this.** |
| Sign discipline (reference ablation) | **Confirmed.** C1, C2, C3 all passed in v1.4. |
| Reference-source magnitude robustness | **Mixed.** Google Trends and Wikipedia agree on sign and gate-clearance; magnitude differs by ~2.5 wk for anti-phase. |
| Single-year sensitivity | **Stable.** LOOCV passes for all 3 weekly probes. |
| Weekly negative-control discrimination | **Untested.** Source data not publicly accessible. |

---

## What this leaves the paper

The methodological claim is now sharper and more falsifiable:

> Peak-phase offset diagnoses confound structure when probe and reference exhibit either (a) phase difference greater than the resolution scale or (b) peak-month variability across years that produces year-on-year offsets averaging > 0. When probe and reference are *invariant* and *coincident* in their peak month, monthly-resolution data cannot extract the diagnostic's signal — this is a structural limitation, not a reference-choice problem.

The v1.4-vintage paper framing should be updated: the diagnostic's limitation isn't about reference-series engineering, it's about whether the underlying probe and reference *have* a discriminable peak-time difference at the available resolution.

---

## Files

- `PRE_REG_v1.5_redline.md` — locked pre-registration
- `results/v1_5_dig_results.json` — full structured output
- `walk_back.md` Entry 14 — v1.4 interpretation withdrawal
- `src/v1_5_dig.py`
