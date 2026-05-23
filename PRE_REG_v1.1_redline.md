# Pre-Registration v1.1 — Redline to v1.0

**Document:** Redline to PRE_REG_v1.0.md
**Date:** 2026-05-19
**Author:** Nathan Humphrey
**Status:** Post-data-pull redline per v1.0 §1 ("Any modification after first data retrieval requires v1.1 redline document with timestamp and rationale.")

**v1.0 reference:** [PRE_REG_v1.0.md](PRE_REG_v1.0.md), locked 2026-05-19.

**First data retrieval that triggered this redline:** GSAF spreadsheet pull on 2026-05-19, 5,529,088 bytes, SHA-256 `9790730e0dee...` (full hash in manifest.json).

---

## Changes from v1.0

### Change 1 — Shark source role swap (§3.2 ↔ §3.3)

**v1.0 statement:**
- §3.2 "International Shark Attack File (ISAF) — primary source"
- §3.3 "Global Shark Attack File (GSAF) — robustness source-swap"

**v1.1 statement:**
- **GSAF is the primary shark attack source**
- ISAF is the source-swap robustness check, **pending data access** via the Florida Museum's formal request process

**Reason:** ISAF data is not publicly downloadable. The Florida Museum requires submission of a formal Data Request form, with review processing time of approximately one month, restricted to "qualified academic scientists and physicians conducting approved research projects" (per https://www.floridamuseum.ufl.edu/shark-attacks/isaf-data-request/, accessed 2026-05-19). GSAF is publicly accessible via http://sharkattackfile.net/spreadsheets/GSAF5.xls (pulled successfully 2026-05-19) and has overlapping coverage of confirmed shark attacks.

**Methodological impact:**
- All §5 primary-analysis statistical procedures are unchanged. The peak-week identification rule (§5.1), phase offset calculation (§5.2), aggregate statistics (§5.3), and disposition rule (§5.4) are source-agnostic.
- §6.1 source-swap robustness is preserved structurally — both sources are still run, only the "primary" label swaps. The disposition tests remain symmetric: agreement between GSAF and ISAF on peak-week identification (Cohen's κ) is the same diagnostic whichever is labeled primary.
- §3.3 retains GSAF/ISAF non-identical inclusion criteria language; this still applies in reverse direction.
- If ISAF access is later granted, §6.1 is run as originally specified (ISAF↔GSAF source-swap) and any disagreement with the GSAF-primary v1.1 results is reported transparently.

### Change 2 — USDA validation dropped (§3.1 and §7.3)

**v1.0 statement (§3.1):**
> Validation cross-check: USDA Economic Research Service dairy consumption data at monthly resolution, where available, will be used to validate that Google Trends "ice cream" tracks real-world consumption seasonality. Pre-registered failure mode: if monthly Trends ↔ USDA dairy correlation r < 0.6, the Trends signal will be reported as a contested proxy and the primary analysis will note this limitation prominently.

**v1.0 statement (§7.3):**
> The Trends ↔ USDA monthly dairy concordance check (§3.1) is reported as a Section 7 result regardless of outcome. If r < 0.6 the primary analysis is flagged accordingly.

**v1.1 statement:**
- The USDA validation cross-check is **dropped from the analysis**.
- §9 limitations carry forward the unmitigated note that Google Trends is a search-attention proxy, not a sales measurement. With v1.0's planned USDA validation removed, this becomes an acknowledged limitation without an external cross-check.

**Reason:** USDA Economic Research Service's "Dairy products: Per capita consumption, United States" file is published at **annual** resolution only (verified at https://www.ers.usda.gov/data-products/dairy-data, accessed 2026-05-19). v1.0 §3.1 specified "monthly resolution, where available" — annual resolution does not meet the seasonal-validation purpose of the cross-check. A monthly Trends-vs-USDA-monthly correlation cannot be computed because the USDA-monthly data does not exist. The "where available" clause in v1.0 §3.1 anticipated this contingency by making the validation conditional; v1.1 makes the contingency outcome explicit by dropping the validation rather than substituting a degraded annual-resolution proxy that would not test the seasonal-tracking claim.

**Methodological impact:**
- §3.1 limitation language (Trends as relative search-interest proxy) carries forward to §9 without mitigation.
- §7.3 result item is removed.
- No other §5 or §6 procedures are affected.

### Change 3 — None

No other v1.0 sections are modified. §1 (background), §2 (H1-H4 hypotheses), §4 (geographic stratification), §5 (primary analysis), §6.1-6.3 except as noted in Change 1, §8 (methodological contribution), §9 (limitations, with carry-forward note from Change 2), §10 (publication target), §11 (authorship) all stand as v1.0.

---

## Summary of v1.0 → v1.1 deltas

| Section | v1.0 | v1.1 | Effect |
|---|---|---|---|
| §3.2 primary shark source | ISAF | **GSAF** | Source swap; analytical procedures unchanged |
| §3.3 robustness shark source | GSAF | **ISAF (pending access)** | Source swap; ISAF reserved for future re-run on approval |
| §3.1 USDA validation | Monthly check planned | **Dropped — annual-only USDA insufficient** | One validation removed; limitation §9 carries note |
| §7.3 USDA result item | Reported regardless | **Removed** | One reporting commitment removed |
| All other sections | — | Unchanged | — |

---

## Pre-commitments carried forward verbatim

All v1.0 pre-commitments from §5.4, §6, §7, §9, and §11 carry forward. The discipline rule is unchanged: any further modification requires v1.2 redline. The walk_back.md document for unregistered post-hoc decisions still applies, with v1.1 redline scope explicitly bounded to the three changes above.

---

**End v1.1 redline. Lock on commit. Any further modification requires v1.2 redline.**
