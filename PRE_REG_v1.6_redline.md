# Pre-Registration v1.6 — Redline to v1.5

**Document:** Redline to PRE_REG_v1.5_redline.md.
**Date:** 2026-05-23
**Author:** Nathan Humphrey
**Status:** Pre-analysis for v1.6 dig. Locked on first commit.

**Cross-references:** [v1.0](PRE_REG_v1.0.md), [v1.1](PRE_REG_v1.1_redline.md), [v1.2](PRE_REG_v1.2_redline.md), [v1.3](PRE_REG_v1.3_redline.md), [v1.4](PRE_REG_v1.4_redline.md), [v1.5](PRE_REG_v1.5_redline.md)

---

## 1. Trigger

v1.5 refuted the v1.4 reference-stability hypothesis and replaced it with a structural claim: *the v1.3 monthly-MCOD-probe discriminative collapse occurs because all four NCHS PUF cause groups (drowning, boating, heatstroke, sunburn) peak in the same calendar month (7 = July) every year, against an ice-cream reference that also peaks in months 6–7. The diagnostic at monthly resolution has no within-month signal to extract.*

v1.6 (1) empirically tests this structural claim by computing per-probe peak-month variance directly, and (2) opens a cross-source robustness test on Probe 7 using CDC weekly state-cause influenza-and-pneumonia mortality data (already pulled in v1.4 §2D Tier 2).

---

## 2. Probes (locked)

### 2A. Probe L — Empirical test of v1.5 structural claim

For each of the four v1.3 monthly MCOD probes (drowning, boating, heatstroke, sunburn), compute:

- $\sigma_{\text{month}}^{\text{probe}}$: standard deviation of annual peak-month across 13 qualifying years (excluding 2020)
- Modal peak month + count of years at that month / total years
- $\sigma_{\text{month}}^{\text{probe}} - \sigma_{\text{month}}^{\text{FL ref}}$: how much more or less variable the probe is than the reference

**Pre-registered prediction (locked):** the v1.5 structural claim implies $\sigma_{\text{month}}^{\text{probe}} < 0.5$ months for all four probes. If any probe has $\sigma_{\text{month}}^{\text{probe}} > 1.0$ months, the v1.5 claim is contradicted for that probe and the corrected interpretation needs further revision.

**Disposition (locked):**
- **L_CONFIRMED** iff all four probes have $\sigma_{\text{month}}^{\text{probe}} < 0.5$ months.
- **L_PARTIAL** iff 2-3 of 4 probes meet the threshold.
- **L_REFUTED** iff fewer than 2 probes meet the threshold.

### 2B. Probe K — Cross-source Probe 7 robustness via CDC weekly mortality

Probe 7 (v1.3) used CDC FluView ILINet weighted percent-of-visits (symptom surveillance) as the influenza signal. v1.6 Probe K uses the orthogonal data source CDC NCHS weekly counts of deaths by influenza_and_pneumonia_J09–J18 (actual mortality, not symptoms), already pulled in v1.4 §2D.

K1: weekly national flu/pneumonia deaths vs national ice cream Trends, focal winter weeks, anti-phase gate.

K2: weekly FL flu/pneumonia deaths vs FL ice cream Trends, focal winter weeks, anti-phase gate (state-level concordance check).

**Pre-registered gates:**
- K1 ANTI_PHASE_PASSED iff $\bar\Delta \leq -15$ wk (same gate as Probe 7).
- K1 SOURCE_CONCORDANT iff $|\bar\Delta_{K1} - \bar\Delta_{P7}| \leq 3$ wk (the two sources agree within 3 wk).
- K2: descriptive (state-level concordance, n likely sparse).

**Hypothesis:** if Probe 7's ILINet-derived $\bar\Delta = -25.20$ wk reflects a real seasonal anti-phase mechanism, mortality data should give a similar value. If they disagree by > 3 wk, the ILI symptom surveillance and actual flu mortality have meaningfully different seasonal phasing, and Probe 7's value should be reported as ILINet-specific rather than "influenza" generally.

### 2C. Negative pre-commitments (locked)

- No additional probes beyond L and K.
- The $\sigma_{\text{month}}^{\text{probe}} < 0.5$ threshold for L is not relaxed after results.
- The $|\bar\Delta_{K1} - \bar\Delta_{P7}| \leq 3$ wk concordance gate for K is not relaxed.

---

## 3. Cross-references

All v1.0–v1.5 locks remain in force.

For Probe L, peak-month calculation uses the same method as v1.3/v1.5: monthly-aggregated counts per (year, month), peak month = argmax within the focal-month window {5–10}, ties broken to earliest month, computed over years 2010–2023 excluding 2020.

For Probe K, the CDC datasets pulled to `data/raw/cdc_weekly_causes/` (`weekly_2014_2019.json` and `weekly_2020_2023.json`) provide weekly state-cause mortality by MMWR week + jurisdiction. Aggregate to ISO week via MMWR-to-ISO conversion (MMWR weeks ≈ ISO weeks with offset of ≤1 week; treated as identical for the purposes of peak-week identification within the focal window).

---

**End v1.6 redline. Lock on commit. Further modification requires v1.7 redline.**
