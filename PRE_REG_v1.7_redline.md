# Pre-Registration v1.7 — Redline to v1.6

**Document:** Redline to PRE_REG_v1.6_redline.md.
**Date:** 2026-05-23
**Author:** Nathan Humphrey
**Status:** Pre-analysis for v1.7 sensitivity dig. Locked on first commit.

**Cross-references:** v1.0, v1.1, v1.2, v1.3, v1.4, v1.5, v1.6 redlines.

---

## 1. Trigger

The v1.0 Florida headline (Δ̄=+6.29 wk, SUPPORTED) was computed under specific pre-registered parameters: 3-week centered rolling mean smoothing, focal weeks 18-40, tie rule earlier-week, min_raw_count ≥ 1. These were locked pre-data per v1.0 §5.1. v1.7 tests whether the v1.0 disposition is **robust to perturbations of these parameter choices**.

The question is methodologically important: a pre-registered diagnostic whose disposition depends on a specific (and arbitrary-seeming) parameter choice would be less trustworthy than one whose disposition is robust under parameter perturbation. Pre-reg discipline forbids us from optimizing the parameter choice to make the result come out a particular way — but we can characterize the parameter-sensitivity surface.

---

## 2. Probes (locked)

### 2A. Probe M — Smoothing window sensitivity

Recompute Florida shark Δ̄ at smoothing windows 1, 3, 5, 7 weeks (with 3 being the v1.0 lock).

**Pre-registered prediction (locked):** the v1.0 SUPPORTED disposition is robust if Δ̄ remains in [3, 9] wk for all four window settings AND the CI continues to exclude zero AND ≥ 75% positive years.

**Disposition (locked):**
- **M_ROBUST** iff all 4 window settings give Δ̄ ∈ [3, 9] AND CI excludes zero AND ≥ 75% positive years (SUPPORTED criteria hold across all four).
- **M_FRAGILE** iff any window setting causes the disposition to flip to PARTIAL or REFUTED.

### 2B. Probe N — Focal-window boundary sensitivity

Recompute Florida shark Δ̄ at focal-week windows:
- N1: weeks 18-40 (v1.0 lock)
- N2: weeks 16-42 (wider)
- N3: weeks 20-38 (narrower)
- N4: weeks 14-44 (much wider)
- N5: weeks 22-36 (much narrower)

**Pre-registered prediction (locked):** the v1.0 SUPPORTED disposition is robust if Δ̄ remains in [3, 9] wk for at least 4 of 5 boundary settings. A single boundary causing the disposition to flip is acceptable (parameter-edge artifact); 2+ boundaries flipping indicates fragility.

**Disposition (locked):**
- **N_ROBUST** iff ≥4 of 5 windows give SUPPORTED disposition.
- **N_FRAGILE** iff ≤3 of 5 windows give SUPPORTED.

### 2C. Probe O — Min-raw-count threshold sensitivity

Recompute Florida shark Δ̄ with min_raw_count ∈ {0, 1, 2, 3}. The v1.0 lock is min_raw_count=1.

**Pre-registered prediction:**
- min_raw_count=0: includes years where the smoothed-peak week had zero raw attacks (noise). Δ̄ may shift.
- min_raw_count=2: excludes single-attack weeks. Reduces n.
- min_raw_count=3: stricter still. May leave n too small.

**Disposition (locked):**
- **O_ROBUST** iff the SUPPORTED disposition holds at min_raw_count ∈ {0, 1, 2} (at min 3 the n may be too small for the bootstrap CI to clear zero).

### 2D. Negative pre-commitments

- The v1.0 pre-registered parameter (3-week smoothing, weeks 18-40, min_raw_count=1) remains the headline result. v1.7 only characterizes sensitivity; it does NOT replace v1.0.
- v1.0 SUPPORTED is the locked verdict regardless of v1.7 outcome. v1.7 informs the limitations section, not the headline.

---

**End v1.7 redline.**
