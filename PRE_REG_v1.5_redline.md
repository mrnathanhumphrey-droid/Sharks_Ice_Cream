# Pre-Registration v1.5 — Redline to v1.4

**Document:** Redline to PRE_REG_v1.4_redline.md (which redlines v1.3/v1.2/v1.1/v1.0).
**Date:** 2026-05-23
**Author:** Nathan Humphrey
**Status:** Pre-data-pull / pre-analysis for v1.5 dig. Locked on first commit. v1.0–v1.4 verdicts stand unchanged.

**Cross-references:**
- [PRE_REG_v1.0.md](PRE_REG_v1.0.md), [v1.1](PRE_REG_v1.1_redline.md), [v1.2](PRE_REG_v1.2_redline.md), [v1.3](PRE_REG_v1.3_redline.md), [v1.4](PRE_REG_v1.4_redline.md)

---

## 1. Trigger — directly testing the v1.4 reference-stability hypothesis

v1.4 reframed the v1.3 METHOD_REFUTED outcome as a *resolution × reference-stability* interaction: monthly aggregation preserves discrimination when the reference series has a stable peak month (A1 sharks vs FL Trends monthly → Δ̄ = +7.73 wk PASSED), but the v1.3 national-pooled monthly reference had peak-month wandering across years that destroyed negative-control discrimination.

The hypothesis is testable. v1.5 does two things:

1. **Quantify reference-stability** (probe H): compute the year-over-year SD of peak month for each candidate reference series. The hypothesis predicts that negative-control gates (|Δ̄| ≤ 2 wk) require reference peak-month SD << 2 wk / 4.33 wk-per-month ≈ 0.46 months. Anti-phase gates (|Δ̄| ≥ 15 wk) tolerate reference SD up to several months.

2. **Re-pair v1.3 MCOD probes with state-stable references** (probe I): the v1.3 monthly MCOD probes (drowning, boating, heatstroke, sunburn) were paired with national-pooled Trends. v1.5 re-pairs them with single-state Trends references (FL, CA) which have lower peak-month SD. The predictive question: does negative-control gate clear when the reference is stable?

Pre-registered before the analysis fires. Pre-reg discipline forbids re-pairing after seeing results.

---

## 2. Probes (locked)

### 2A. Probe H — Reference peak-stability quantification

For each candidate reference series, compute:

- $\sigma_{\text{week}}$: standard deviation of annual peak week across years (weekly resolution).
- $\sigma_{\text{month}}$: standard deviation of annual peak month across years (monthly resolution).

Candidate references:
- Google Trends "ice cream" FL only
- Google Trends "ice cream" CA only
- Google Trends "ice cream" national (mean across 12 US states — v1.3's reference)
- Wikipedia pageviews "Ice_cream"
- Google Trends "ski" national

**Pre-registered predictions:**
- FL has lower $\sigma_{\text{month}}$ than national-pooled (the v1.4 hypothesis).
- Wikipedia has different (likely smaller) $\sigma_{\text{month}}$ than Google Trends — broader seasonal envelope.

**No disposition gate for H.** It is purely descriptive of the references; results inform the predictions for probe I.

### 2B. Probe I — V1.3 MCOD probes re-paired with state-stable references

Six monthly-resolution analyses, identical probe series to v1.3 (national MCOD by ICD-10 group) but with single-state Trends as reference:

| Probe ID | Probe series (national MCOD) | Reference | Class | Pre-reg gate |
|---|---|---|---|---|
| I1 | Drowning W65–W74 | FL Trends monthly | positive-mechanism | $\bar\Delta \geq 3$ wk → I1_SUPPORTED |
| I2 | Drowning W65–W74 | CA Trends monthly | positive-mechanism | $\bar\Delta \geq 3$ wk → I2_SUPPORTED |
| I3 | Heatstroke X30 | FL Trends monthly | negative-control | $\|\bar\Delta\| \leq 2$ wk → I3_NEG_CTRL_PASSED |
| I4 | Heatstroke X30 | CA Trends monthly | negative-control | $\|\bar\Delta\| \leq 2$ wk → I4_NEG_CTRL_PASSED |
| I5 | Boating V90–V94 | FL Trends monthly | positive-mechanism | $\bar\Delta \geq 3$ wk → I5_SUPPORTED |
| I6 | Sunburn L55 | FL Trends monthly | negative-control | $\|\bar\Delta\| \leq 2$ wk → I6_NEG_CTRL_PASSED |

**The critical comparison (locked here):** discrimination between positive-mechanism and negative-control probes is measured by:

$$D_{\text{FL}} = \bar\Delta(\text{I1: drowning vs FL}) - \bar\Delta(\text{I3: heatstroke vs FL})$$

Pre-registered prediction under the v1.4 hypothesis:
- If v1.4 is right (reference-stability is the binding constraint), state-stable references should produce $D_{\text{FL}} \geq 2$ wk (drowning lags heatstroke by ≥ 2 wk under FL reference).
- If v1.4 is wrong (the diagnostic genuinely can't discriminate at monthly resolution regardless of reference), $|D_{\text{FL}}| < 2$ wk — drowning and heatstroke remain indistinguishable.

**Locked disposition for the hypothesis:**
- **V1.4_HYPOTHESIS_CONFIRMED** iff $D_{\text{FL}} \geq 2$ wk AND ($\bar\Delta(\text{I3}) - \bar\Delta(\text{I1})$ ≤ 0 also tested with CA: $D_{\text{CA}} \geq 2$ wk for cross-state confirmation).
- **V1.4_HYPOTHESIS_REFUTED** iff $|D_{\text{FL}}| < 2$ wk AND $|D_{\text{CA}}| < 2$ wk. Diagnostic genuinely can't discriminate at monthly resolution.
- **V1.4_HYPOTHESIS_PARTIAL** otherwise.

### 2C. Probe J — Investigate the NZ anomaly

v1.2 produced an unexpected SH finding: **NZ $\bar\Delta = -5.75$ wk** (n=4, 0% positive years, REFUTED). NZ shark attacks appear to peak earlier than NZ ice cream in the SH summer envelope, opposite the lag-mechanism direction.

v1.5 investigates whether this is:

- **J1 - data artifact:** GSAF NZ records may include high-confidence + low-confidence incidents with non-uniform reporting calendars (e.g., delayed-reporting bias in winter months when surfing/diving activity is lower but attack reporting catches up). Test by examining per-year per-week distribution of NZ attacks.
- **J2 - ecology:** NZ has predominantly white shark activity along the South Island, with prey-migration patterns potentially driving early-summer (Nov–Dec) shark presence before human water-recreation peaks in late-Dec/Jan. Test by examining whether shark peak weeks cluster in early or mid-SH-summer.

**No new data pulls for probe J.** Uses existing GSAF + Trends NZ data.

**Disposition:** J is descriptive, not a gate. Report which mechanism is more consistent with the data; do not conclude one way or the other definitively (n=4 is too small).

### 2D. Negative pre-commitments (locked)

- No additional probes beyond H, I, J after v1.5 analysis fires.
- The $D_{\text{FL}} \geq 2$ wk gate is not relaxed if drowning lands at +2.9 vs heatstroke at +1.0 — that's $D = 1.9$, fails the gate as locked.
- v1.4 reference-stability hypothesis is given ONE confirmation test (I1/I3 + I2/I4). No re-running on different state references after results.
- NZ probe J is descriptive only — no post-hoc inferential claim regardless of finding.

---

## 3. Cross-references to existing pre-reg

All v1.0–v1.4 locks remain in force. Same peak-identification rules (§5.1), bootstrap procedure (§5.3), COVID-2020 exclusion (§6.3), walk-back protocol (§7.4). Monthly Δ̄ uses the ×4.33 wk/mo conversion locked in v1.3 Change 13.

For Probe I monthly analyses, the focal-month window is May–October (months 5–10) for both probe and reference. Peak-month tie rule: earliest month wins.

For Probe H reference-stability metrics, $\sigma_{\text{week}}$ is computed over all qualifying years 2010–2024 excluding 2020; $\sigma_{\text{month}}$ uses the same year set on monthly-aggregated series.

---

## 4. What v1.5 does NOT do

- Does not re-test v1.3's overall METHOD_VALIDATED disposition. v1.3's strict gate locked METHOD_REFUTED; v1.5 only tests the *mechanism* of the v1.3 monthly-probe failure, not the v1.3 verdict.
- Does not add state-level mortality data (v1.4 §2D found DATA_UNAVAILABLE; v1.5 does not retry).
- Does not generate new figures (calibration figure remains v1.3-vintage).
- Does not modify the v1.4 sensitivity-envelope map; v1.5 either confirms or refutes one specific claim in that map.

---

**End v1.5 redline. Lock on commit. Any further methodology modification requires v1.6 redline.**
