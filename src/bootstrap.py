"""Stage 4: aggregate statistics + bootstrap CIs per PRE_REG v1.0 §5.3-5.4.

Inputs: results/peak_phase.csv (from peak_phase.py)
Output: results/aggregate_statistics.csv + results/dispositions.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(r"D:/Sharks Ice Cream")
RESULTS = PROJECT_ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

BOOT_N = 10_000
SEED = 2026
RNG = np.random.default_rng(SEED)

# Pre-reg §5.4 thresholds
H1_DELTA_THRESHOLD = 3.0   # mean ≥ 3 weeks
H1_SIGN_FRAC_SUPPORT = 0.75
H1_SIGN_FRAC_REFUTE = 0.50
H1_REFUTE_DELTA = 1.0


def bootstrap_mean_ci(values: np.ndarray, b: int = BOOT_N,
                        seed: int = SEED) -> tuple[float, float, float]:
    rng = np.random.default_rng(seed)
    n = len(values)
    if n < 2:
        return float("nan"), float("nan"), float("nan")
    boots = np.array([rng.choice(values, n, replace=True).mean() for _ in range(b)])
    return (float(values.mean()), float(np.quantile(boots, 0.025)),
              float(np.quantile(boots, 0.975)))


def main():
    print("=" * 80)
    print("STAGE 4: aggregate statistics per PRE_REG v1.0 §5.3-5.4")
    print("=" * 80)

    peak_phase = pd.read_csv(RESULTS / "peak_phase.csv")
    print(f"  Loaded {len(peak_phase)} phase-offset rows")

    rows = []
    dispositions = {}
    for (region, source), grp in peak_phase.groupby(["region", "shark_source"]):
        qualifying = grp[grp["both_qualify"]].copy()
        n = len(qualifying)
        if n == 0:
            rows.append({"region": region, "shark_source": source, "n": 0,
                          "verdict": "no_qualifying_years"})
            dispositions.setdefault(source, {})[region] = "INSUFFICIENT_DATA"
            continue
        deltas = qualifying["delta_weeks"].astype(float).values
        mean_d, ci_lo, ci_hi = bootstrap_mean_ci(deltas)
        median_d = float(np.median(deltas))
        std_d = float(np.std(deltas, ddof=1)) if n > 1 else float("nan")
        frac_positive = float((deltas > 0).mean())

        # §5.4 disposition
        if (mean_d >= H1_DELTA_THRESHOLD and ci_lo > 0 and
                frac_positive >= H1_SIGN_FRAC_SUPPORT):
            disp = "SUPPORTED"
        elif mean_d < H1_REFUTE_DELTA or frac_positive < H1_SIGN_FRAC_REFUTE:
            disp = "REFUTED"
        else:
            disp = "PARTIAL"

        rows.append({
            "region": region, "shark_source": source, "n": n,
            "mean_delta_weeks": mean_d,
            "median_delta_weeks": median_d,
            "std_delta_weeks": std_d,
            "ci_low_95": ci_lo, "ci_high_95": ci_hi,
            "frac_positive": frac_positive,
            "n_positive": int((deltas > 0).sum()),
            "n_zero_or_negative": int((deltas <= 0).sum()),
            "disposition_H1": disp,
        })
        dispositions.setdefault(source, {})[region] = {
            "n": n, "mean_delta_weeks": mean_d, "ci_95": [ci_lo, ci_hi],
            "frac_positive": frac_positive, "disposition": disp,
        }

    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / "aggregate_statistics.csv", index=False)
    print(f"\n=== Aggregate per (region × source) ===")
    print(out.to_string(index=False))

    with open(RESULTS / "dispositions.json", "w") as f:
        json.dump(dispositions, f, indent=2, default=str)
    print(f"\nWrote {RESULTS / 'aggregate_statistics.csv'} + dispositions.json")


if __name__ == "__main__":
    main()
