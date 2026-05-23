# Pre-Registration v1.4 — Redline to v1.3

**Document:** Redline to PRE_REG_v1.3_redline.md (which redlines v1.2/v1.1/v1.0).
**Date:** 2026-05-23
**Author:** Nathan Humphrey
**Status:** Pre-data-pull for v1.4 dig probes. Locked on first commit. The v1.0–v1.3 results stand unchanged; v1.4 *characterizes the diagnostic's discriminative envelope* rather than re-asserting validity.

**Cross-references:**
- [PRE_REG_v1.0.md](PRE_REG_v1.0.md) — locked 2026-05-19
- [PRE_REG_v1.1_redline.md](PRE_REG_v1.1_redline.md) — locked 2026-05-19
- [PRE_REG_v1.2_redline.md](PRE_REG_v1.2_redline.md) — locked 2026-05-20
- [PRE_REG_v1.3_redline.md](PRE_REG_v1.3_redline.md) — locked 2026-05-23

---

## 1. Trigger for v1.4 — reframing from validation to characterization

v1.3 produced an honest **METHOD_REFUTED** verdict under its strict pre-registered gate, driven entirely by monthly-resolution probes (NCHS MCOD). Every weekly-resolution probe (sharks Δ̄=+6.29, flu Δ̄=-25.80, ski Δ̄=-26.60) landed inside its pre-registered band. The diagnostic's *resolution sensitivity* — not its *mechanism sensitivity* — explains the negative result.

v1.4 stops asking "does the method work?" and asks "**what is the diagnostic's discriminative envelope as a function of resolution, reference series, and probe class?**" The framing of the paper (sensitivity-surface methods paper, single-pair confound demonstration, or a hybrid) is *not committed pre-v1.4*. v1.4 fills in the sensitivity map; the map informs the paper shape.

This is not a relaxing of v1.3's locked verdict. v1.3 METHOD_REFUTED stays committed to memory. v1.4 is a parallel characterization study that uses the v1.0-v1.3 data plus targeted new pulls.

---

## 2. Probe matrix (locked predictions)

### 2A. Resolution-sensitivity probes (uses existing data)

Test whether monthly-fallback aggregation *necessarily* destroys discrimination, or whether the failure is specific to negative-controls.

| Probe ID | Source data | Operation | Pre-reg outcome | Disposition gate |
|---|---|---|---|---|
| A1 | Shark FL weekly (v1.0-v1.2 frame) | Aggregate to monthly counts per year, find peak month, compute Δ̄ in months × 4.33 | Δ̄ ≥ 3 wk | A1_PASSED iff Δ̄ ≥ 3 wk |
| A2 | Flu ILI national weekly | Aggregate to monthly | Δ̄ ≤ -15 wk | A2_PASSED iff Δ̄ ≤ -15 wk |

**Discriminative-collapse hypothesis (locked here):** if A1 PASSES and A2 PASSES, then monthly resolution preserves positive-mechanism and anti-phase discrimination but loses *only* negative-control discrimination. The v1.3 monthly-probe cluster (drowning/heatstroke/sunburn/boating all at Δ̄ ≈ +3 wk) becomes interpretable: monthly resolution forces all summer-peaking variables to look identical against an ice-cream reference whose peak month wanders across calendar months 5–7 year-over-year. The diagnostic's failure mode is *reference-series month-wander*, not a mechanism-blindness.

If A1 FAILS, the failure mode is more structural: monthly resolution destroys all discrimination, not just negative-control. The v1.3 result is then less informative about the diagnostic and more about the data source.

### 2B. Trends-source robustness (Change 11 of v1.3 carry-forward — never analyzed)

| Probe ID | Reference series | Pre-reg outcome |
|---|---|---|
| B1 | Wikipedia pageviews "Ice_cream" (2015-07 → 2024-12), daily → ISO-weekly | Re-compute Δ̄ for shark FL, flu, ski with Wikipedia reference; compare to Google-Trends-Δ̄ |

**Robustness gate:** a probe is Trends-source-robust if its Wikipedia-Δ̄ falls within ±1.5 weeks of its Google-Trends-Δ̄. Failing this gate, the probe is *Trends-source-dependent* and the diagnostic claim is restricted to Google-Trends-based reference series.

### 2C. Reference-series ablation (noise-floor calibration)

Tests whether the diagnostic measures phase difference vs arbitrary signal in the reference series.

| Probe ID | Probe series | Reference series | Pre-reg outcome | Disposition gate |
|---|---|---|---|---|
| C1 | Shark FL (summer-peak) | ski Trends national (winter-peak) | large negative Δ̄ | C1_PASSED iff Δ̄ ≤ -15 wk (sharks peak ~+25 wk after winter ski peak, expressed as -27 in the same convention as v1.3 anti-phase probes) |
| C2 | Flu ILI national (winter-peak) | ski Trends national (winter-peak) | small \|Δ̄\| | C2_PASSED iff \|Δ̄\| ≤ 4 wk |
| C3 | Shark FL | RANDOMLY-PERMUTED ice cream Trends (shuffle week values within season) | Δ̄ near 0, wide CI | C3_PASSED iff \|Δ̄\| ≤ 4 wk on 1000-permutation mean |

C3's permutation procedure (locked here): for each of 1000 permutations, randomly permute the within-season week ordering of the ice-cream-Trends FL series independently per year, recompute peak week, recompute Δ̄ across years. Report the mean and 95% interval of permutation-Δ̄. The null hypothesis is "the diagnostic detects no signal when the reference's seasonal phase is destroyed." Random seed: 2026.

### 2D. State-level weekly mortality (Tier 2 — new pulls)

Tests the negative-control gate at weekly resolution by attempting to source state vital records that include weekly drowning, heatstroke, and ice-cream-Trends-comparable cause-of-death series.

| Probe ID | Candidate source | Status pre-pull |
|---|---|---|
| D1 | Florida DOH FLHealthCHARTS / FL Vital Statistics weekly mortality | unknown; pull will attempt to recover weekly drowning |
| D2 | California OpenData portal (data.ca.gov) — Death Profiles by County | unknown; likely monthly |
| D3 | Texas DSHS Vital Statistics | unknown; likely monthly |

**Pre-commit:** these are speculative pulls. If no state source exposes weekly drowning + weekly heatstroke (in any state), the Tier 2 probe is reported as DATA_UNAVAILABLE per the v1.3 pre-disclosure pattern. If at least one state source delivers weekly resolution, the analysis re-runs the negative-control gate (|Δ̄| ≤ 2 wk for heatstroke; Δ̄ ≥ 3 wk for drowning) at weekly resolution. A successful weekly negative-control test would distinguish "method works at weekly resolution" from "negative-control mechanism doesn't exist as I framed it."

Pre-registered gates same as v1.3 Change 8:
- Positive-mechanism (drowning, weekly): Δ̄ ≥ 3 wk, CI excludes 0, ≥75% positive years → STATE_POSITIVE_SUPPORTED
- Negative-control (heatstroke, weekly): |Δ̄| ≤ 2 wk → STATE_NEG_CTRL_PASSED

### 2E. LOOCV per probe (Change 14 of v1.3 carry-forward — never computed)

For every weekly probe with n ≥ 5 qualifying years (shark FL n=7, flu n=15, ski n=15), drop one year y, recompute Δ̄, repeat. A probe is **LOOCV-STABLE** iff its disposition (SUPPORTED/PARTIAL/REFUTED for positive-class, PASSED/FAILED for negative-control and anti-phase) is invariant under any single-year deletion. LOOCV-UNSTABLE probes are flagged with which year(s) flip the disposition.

---

## 3. Disposition discipline

**No paper-level disposition for v1.4.** Each probe (A1, A2, B1×3, C1, C2, C3, D1-3 if available, LOOCV per weekly probe) gets a per-probe outcome reported on the sensitivity map. No METHOD_VALIDATED-style aggregate gate is locked here.

**The paper-shape decision is deferred until after v1.4 results are read.** v1.0-v1.2 shark/ice-cream pair (FL SUPPORTED) is a real finding regardless of v1.4 outcome. v1.3 METHOD_REFUTED is a real finding regardless of v1.4 outcome. v1.4 maps where exactly the diagnostic's discriminative envelope sits; the paper framing will be selected post-v1.4 to honestly represent the union of v1.0-v1.4 results.

**Locked anti-tactics:**
- Probes added after v1.4 fires require a v1.5 redline.
- Reference-ablation procedure (C3 permutation seed = 2026, n_perm = 1000) is locked here; no re-seeding after results.
- LOOCV implementation: drop one year, recompute Δ̄ with the same B = 10,000 bootstrap procedure as v1.0 §5.3.
- Wikipedia robustness gate (±1.5 wk window) is not re-defined after results.

---

## 4. Cross-references to existing pre-reg discipline

All v1.0-v1.3 locks remain in force:

- v1.0 §5.1 peak-week identification rule (3-week centered rolling mean, focal weeks 18-40 NH / 44-52 ∪ 1-16 SH, tie → earliest week)
- v1.0 §6.3 COVID 2020 exclusion in primary
- v1.0 §7.4 walk_back.md discipline for unregistered post-hoc decisions
- v1.3 §6 monthly-fallback Δ̄ × 4.33 wk/mo conversion (applies to A1, A2)
- v1.3 §11 METHOD_VALIDATED disposition is NOT recomputed under v1.4 (v1.3 outcome is locked)

For A1, A2 the focal-MONTH window for NH-summer probes is May-October (months 5-10); winter focal-MONTH window is Nov-April (months 11, 12, 1, 2, 3, 4), mirroring the focal-week windows.

For C3, the permutation procedure permutes the within-season FL ice-cream-Trends weekly values *within each calendar year independently*, preserving the year's value distribution but destroying the within-season ordering. Sharks FL series is untouched.

---

## 5. Negative pre-commitments (locked)

- The v1.4 probe list above is closed. No additional v1.4 probes after first analysis fires.
- No paper-level aggregate disposition. The "sensitivity envelope" map IS the v1.4 finding.
- v1.3 strict METHOD_REFUTED remains the v1.3 verdict regardless of v1.4 outcomes. v1.4 adds context; it does not retroactively flip v1.3.
- v1.0-v1.2 shark/ice-cream FL SUPPORTED remains the v1.0-v1.2 verdict.
- No relaxation of v1.3 negative-control gate (|Δ̄| ≤ 2 wk) for the state-level (D) probes if they are sourceable at weekly resolution.

---

## 6. Walk-back applicability

Any post-pull pipeline decision not registered above follows v1.0 §7.4 — appended to `walk_back.md` with timestamp, rationale, and effect on results.

---

**End v1.4 redline. Lock on commit. Any further methodology modification requires v1.5 redline.**
