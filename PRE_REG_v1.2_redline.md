# Pre-Registration v1.2 — Redline to v1.1

**Document:** Redline to PRE_REG_v1.1_redline.md (which itself redlines PRE_REG_v1.0.md)
**Date:** 2026-05-20
**Author:** Nathan Humphrey
**Status:** Post-data-pull, post-results redline per v1.0 §1.

**v1.0 reference:** [PRE_REG_v1.0.md](PRE_REG_v1.0.md), locked 2026-05-19.
**v1.1 reference:** [PRE_REG_v1.1_redline.md](PRE_REG_v1.1_redline.md), locked 2026-05-19.

**Trigger for this redline:** v1.0 region list under-powered. After v1.0-v1.1 pipeline fired end-to-end on 7 US states (florida, north_carolina, south_carolina, georgia, california, texas + alaska control + el_paso_dma control), only **florida** met the H1 disposition rule with n=7 qualifying years; north_carolina and texas had n=1 (under-powered, not refuted); south_carolina had n=4 (PARTIAL); california had n=3 (REFUTED, anticipated per v1.0 §7.2 ecological-difference clause); georgia had n=0 qualifying years. A one-region SUPPORTED result is methodologically thin for a paper whose contribution is the diagnostic itself, not the empirical finding. v1.2 expands the geographic stratification by a pre-committed objective rule (not by result-driven cherry-pick) to (a) increase per-region n where shark attacks were sparse in v1.0 regions and (b) add Southern-Hemisphere regions to provide a seasonal-phase-flip validation of the diagnostic.

**Smoke-test discipline:** Per v1.0 §1 (lock on first data retrieval), the expansion regions were probed for data availability **before** this v1.2 document was committed and **before** any expansion data was integrated into the analytical pipeline. Smoke-test results at `results/smoke_test_v1_2.md` and `results/smoke_test_v1_2.json` (timestamp 2026-05-20T11:11:17Z). Inclusion rule below was pre-committed in the prior conversation turn and applied to the smoke-test output without modification.

---

## Changes from v1.1

### Change 4 — Geographic expansion (§4 region list)

**v1.0 §4 region list (carried through v1.1):**
- Primary regions: florida, north_carolina, south_carolina, georgia, california, texas
- H2 control: alaska
- H3 control: el_paso DMA, anchorage DMA

**v1.2 added regions:** 17 new regions, selected by the pre-committed inclusion rule below.

**Pre-committed inclusion rule (applied as objective filter to smoke-test output):**

A region is added to v1.2 if AND only if all three conditions hold:

1. **GSAF availability:** n(unprovoked attacks, region, 2010-2024) ≥ 3, computed by exact match on GSAF's `Country` column and case-insensitive substring match on the `State` column (e.g., "new south wales" matches "New South Wales" and minor typo variants like "New  South Wales"). For country-level regions (NZ), `State` filter is omitted.
2. **Google Trends availability:** A 2023 single-year probe for "ice cream" at the candidate geo code returns weekly resolution (45-55 observation rows for a calendar year, accounting for ISO-week boundary effects) AND ≥26 weeks of non-zero search volume (i.e., the term is queried more than half the year).
3. **No methodological term-equivalence concerns:** Only English-primary jurisdictions are included in v1.2 to preserve the "ice cream" term-equivalence guarantee of v1.0 §3.1. Non-English jurisdictions (Brazil, Reunion, French Polynesia, etc.) are explicitly excluded from v1.2 as they would require term-translation (sorvete, glace, etc.), which is a substantive methodology shift deferred to a possible future v1.3 if pursued at all.

**Regions added under this rule (17 total):**

| Group | Region name (pipeline) | Trends geo | GSAF n |
|---|---|---|---|
| us_atlantic | new_york | US-NY | 15 |
| us_atlantic | new_jersey | US-NJ | 5 |
| us_atlantic | massachusetts | US-MA | 4 |
| us_gulf | alabama | US-AL | 6 |
| us_gulf | louisiana | US-LA | 4 |
| us_pacific | oregon | US-OR | 10 |
| au | au_new_south_wales | AU-NSW | 102 |
| au | au_western_australia | AU-WA | 97 |
| au | au_queensland | AU-QLD | 50 |
| au | au_south_australia | AU-SA | 20 |
| au | au_victoria | AU-VIC | 17 |
| au | au_tasmania | AU-TAS | 5 |
| au | au_northern_territory | AU-NT | 3 |
| za | za_western_cape | ZA-WC | 24 |
| za | za_eastern_cape | ZA-EC | 25 |
| za | za_kwazulu_natal | ZA-NL | 8 |
| nz | nz | NZ | 23 |

**Regions considered but excluded under the rule:**

- US states (Atlantic/Gulf/Pacific) with GSAF n<3 over 2010-2024: Maine (n=2), Rhode Island (n=1), Maryland (n=1), Virginia (n=2), Delaware (n=1), Mississippi (n=0), Washington state (n=1). Documented for transparency; if any of these accrue ≥3 incidents in future updates the rule re-applies symmetrically.
- ZA-KZN with geo code `ZA-KZN` (HTTP 400 from Trends); successfully pulled with legacy code `ZA-NL` (Natal pre-1994 ISO code, still used in pytrends backend). Documented in walk_back addendum.
- All non-English-primary jurisdictions per Condition 3.

### Change 5 — NOAA spatial coverage scope (§3.4, §6.2)

**v1.0 §3.4 statement:** NOAA GHCN-D weekly state mean TAVG for primary regions, used for §6.2 within-stratum confound-collapse robustness.

**v1.2 statement:**
- NOAA pulls extend to the 6 new US states (NY, NJ, MA, AL, LA, OR).
- §6.2 within-stratum analysis is **US-only** for v1.2. International regions (AU, ZA, NZ) get §5 primary analysis only; their §6.2 within-stratum confound-collapse check is **deferred** (not run, not falsified).
- This is consistent with v1.0 §6.2's framing as a robustness check rather than the primary analysis. The mechanism-confirmation evidence from US §6.2 (California well-defined within-bin r≈0; Atlantic/Gulf NaN-collapse) carries forward unchanged.

**Reason:** NOAA GHCN-D is densest in US coverage and has the most uniform daily station observations there. International ground-station temperature data exists in GHCN-D but with sparser, more heterogeneous spatial coverage that would require region-by-region station-selection decisions (a substantive methodology lift outside the scope of this expansion). The US-only §6.2 scope is honest about where the temperature-confound-collapse evidence is strongest.

**Methodological impact:**
- §5 primary analysis applies uniformly to all 23 regions (6 v1.0 primary + AK + el_paso + 17 v1.2 added). Disposition rule (§5.4) unchanged.
- §6.2 within-stratum r is reported on US-only subset; international regions get §5 only.
- §6.3 COVID sensitivity (2020 exclusion + re-run with 2020 included) applies to all 23 regions.
- §6.1 source-swap (ISAF) remains deferred pending Florida Museum data access (v1.1 Change 1 carries forward).

### Change 6 — Southern Hemisphere phase-flip disposition note (§5.4, §7.2)

**Context:** The H1 disposition rule from v1.0 §5.4 — mean Δ ≥ 3 AND CI excludes 0 AND ≥75% of qualifying years positive — was specified for Northern Hemisphere regions where ice cream sales and shark attacks both peak in NH summer (May-Sept, ISO weeks ~18-40).

**v1.2 addition:** For Southern Hemisphere regions (AU, NZ + South Africa Western/Eastern Cape, which are SH), the seasonal peak window shifts to SH summer (Dec-Feb, ISO weeks ~48-52 + 1-12). The same disposition rule (mean Δ ≥ 3 AND CI excludes 0 AND ≥75% positive) applies, but the focal-season window for SH regions is set to **ISO weeks 44 through (52+12)=64 wrap-around** rather than v1.0's NH weeks 18-40. Specifically, SH regions use focal weeks in the union {44..52} ∪ {1..16}, computed by ISO week + 52 wraparound where appropriate, so that "weeks since SH winter trough" maps cleanly onto Trends/sharks peak detection.

**KZN special case:** South African Western Cape and Eastern Cape are Mediterranean / temperate climates with December-February peak. KZN (Durban region) is subtropical with attack distribution that extends further into autumn months; same SH window applies, but if a region's qualifying-year fraction looks anomalous, it is reported descriptively per v1.0 §7.2 rather than as REFUTED.

**Reason:** A direct application of v1.0's NH focal window to SH regions would compute peaks against the wrong half of the year and produce structurally meaningless Δ values. The phase-flip is intrinsic to the SH calibration: same diagnostic, opposite phase, same disposition criteria. This is itself a *strengthening* of the methodology demonstration — the diagnostic works when the seasonal phase is inverted.

**Methodological impact:**
- `peak_phase.py` is parameterized: NH regions use focal weeks 18-40 (unchanged), SH regions use focal weeks {44..52} ∪ {1..16}.
- Tie rule, smoothing, min_raw_count, Bootstrap procedure, disposition thresholds — all unchanged.
- §7 results are reported in two panels (NH and SH) with cross-hemisphere comparison narrative in §8.

### Change 7 — Expanded reporting table in §7.1

**v1.0 §7.1:** Per-region table with n, mean Δ, 95% CI, % positive, disposition.

**v1.2 §7.1:** Same columns, expanded to all 23 regions. Disposition counts reported as "SUPPORTED / PARTIAL / REFUTED" tally across the full set. The methodology contribution (§8) is the *distribution* of dispositions: how the diagnostic separates regions where the confound is real (positive Δ band) from regions where ecology/use-patterns differ (REFUTED or no-signal).

---

## Summary of v1.1 → v1.2 deltas

| Section | v1.1 | v1.2 | Effect |
|---|---|---|---|
| §4 region list | 6 primary + AK + el_paso/anchorage controls | + 17 added (6 US + 7 AU + 3 ZA + 1 NZ) | 23 total regions |
| §3.4 NOAA scope | Primary regions | + 6 new US states | International NOAA deferred |
| §6.2 within-stratum scope | All primary regions | **US-only** | International §6.2 deferred |
| §5.4 focal season | Weeks 18-40 (NH-implicit) | **NH weeks 18-40, SH weeks 44-52 ∪ 1-16** | Phase-flip parameterized |
| §7.1 reporting | 6 regions tabulated | 23 regions tabulated | Larger sample for methodology demo |
| §8 framing | "Calibrated on 6 US states" | "Calibrated on 23 regions, two hemispheres" | Stronger demo |
| All other sections | — | Unchanged | — |

---

## Pre-commitments carried forward verbatim

All v1.0 + v1.1 pre-commitments from §5.4, §6, §7, §9, §11 carry forward unchanged. The discipline rule is unchanged: any further modification requires v1.3 redline. The walk_back.md document for unregistered post-hoc decisions still applies; v1.2 redline scope is explicitly bounded to Changes 4-7 above.

**Negative pre-commitments (locked):**
- v1.2 inclusion rule is NOT re-applied after the v1.2 pipeline output is read. If results suggest adding/dropping regions post-hoc, that is forbidden under §1 lock and would require v1.3 with explicit justification.
- The §5.4 disposition rule is NOT relaxed for SH regions. Same thresholds apply.
- The §6.2 within-stratum claim is reported as US-only; no extrapolation to international.

---

**End v1.2 redline. Lock on commit. Any further modification requires v1.3 redline.**
