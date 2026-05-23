"""v1.3 calibration figure (fig4_calibration.png) per PRE_REG_v1.3 Change 15.

Scatter: pre-registered Δ̄ midpoint (x) vs measured Δ̄ with 95% CI (y), one
point per probe. Unity line y = x drawn. Points are colored by probe class
(positive / negative-control / anti-phase) and marker-shaped by resolution
(weekly / monthly), so the reader can see at a glance whether weekly-resolution
probes track the predictions and monthly-resolution probes collapse to a
narrow band.

Output: figures/fig4_calibration.png
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_ROOT = Path(r"D:/Sharks Ice Cream")
RESULTS = PROJECT_ROOT / "results"
FIGURES = PROJECT_ROOT / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)


CLASS_COLOR = {
    "positive":  "#2E7D32",  # green
    "negative":  "#1565C0",  # blue
    "antiphase": "#C62828",  # red
}
CLASS_LABEL = {
    "positive":  "positive-mechanism",
    "negative":  "negative-control",
    "antiphase": "anti-phase",
}
RES_MARKER = {"weekly": "o", "monthly": "s"}


def main():
    d = pd.read_csv(RESULTS / "v1_3_probe_dispositions.csv")
    d = d.dropna(subset=["mean_delta_weeks"]).copy()
    d["pre_mid"] = (d["pre_reg_low"] + d["pre_reg_high"]) / 2.0

    fig, ax = plt.subplots(figsize=(9, 7), dpi=140)

    # Unity line first (so points draw on top)
    lo, hi = -32, 12
    ax.plot([lo, hi], [lo, hi], color="0.7", lw=1.2, linestyle="--",
            label="y = x  (perfect calibration)")
    ax.axhline(0, color="0.85", lw=0.8, zorder=0)
    ax.axvline(0, color="0.85", lw=0.8, zorder=0)

    # Pre-reg band rectangles, light shading
    seen_labels = set()
    for _, r in d.iterrows():
        ax.add_patch(plt.Rectangle(
            (r.pre_reg_low, r.pre_reg_low),
            r.pre_reg_high - r.pre_reg_low,
            r.pre_reg_high - r.pre_reg_low,
            fill=False, edgecolor="0.85", linewidth=0.5, zorder=0))
        # Vertical bar showing pre-reg band on x-axis at y=measured
        ax.plot([r.pre_reg_low, r.pre_reg_high],
                [r.mean_delta_weeks, r.mean_delta_weeks],
                color="0.8", lw=2.5, zorder=1, alpha=0.6)

    # Points + CIs
    for _, r in d.iterrows():
        color = CLASS_COLOR[r["class"]]
        marker = RES_MARKER[r["resolution"]]
        class_label = CLASS_LABEL[r["class"]]
        res_label = r["resolution"]
        label_key = (class_label, res_label)
        leg_label = f"{class_label} ({res_label})" if label_key not in seen_labels else None
        if leg_label:
            seen_labels.add(label_key)
        # Vertical CI bar
        ax.plot([r.pre_mid, r.pre_mid], [r.ci_low_95, r.ci_high_95],
                color=color, lw=1.2, alpha=0.7, zorder=2)
        ax.plot([r.pre_mid - 0.4, r.pre_mid + 0.4],
                [r.ci_low_95, r.ci_low_95], color=color, lw=1.2, alpha=0.7, zorder=2)
        ax.plot([r.pre_mid - 0.4, r.pre_mid + 0.4],
                [r.ci_high_95, r.ci_high_95], color=color, lw=1.2, alpha=0.7, zorder=2)
        ax.scatter([r.pre_mid], [r.mean_delta_weeks], s=140, c=color,
                    marker=marker, edgecolors="white", linewidths=1.5,
                    zorder=3, label=leg_label)
        # Probe label
        ax.annotate(
            r.probe_id.split("_", 1)[1].replace("_", " "),
            (r.pre_mid, r.mean_delta_weeks),
            xytext=(8, 6), textcoords="offset points",
            fontsize=8, color=color, zorder=4)

    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_xlabel("Pre-registered Δ̄ midpoint (weeks)", fontsize=11)
    ax.set_ylabel("Measured Δ̄ (weeks, ± 95% bootstrap CI)", fontsize=11)
    ax.set_title("v1.3 calibration: predicted vs measured Δ̄ per probe\n"
                  "  Resolutions: o = weekly  ◾ = monthly  (monthly probes "
                  "limited by ×4.33 wk/mo conversion)",
                  fontsize=11)
    ax.legend(loc="upper left", fontsize=8, framealpha=0.9)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.25)

    out_path = FIGURES / "fig4_calibration.png"
    plt.tight_layout()
    plt.savefig(out_path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
