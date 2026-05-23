"""Stage 6: figures per PRE_REG v1.0 §8 (single-figure diagnostic) + supporting.

Output to figures/:
  - fig1_peak_phase_panels.png: per-region panels showing trends + shark seasonal curves
                                 with peak weeks marked. The headline diagnostic.
  - fig2_delta_distribution.png: bootstrap distribution of Δ per region
  - fig3_within_stratum_collapse.png: §6.2 visualization (unconditional vs within-bin r)
  - fig_alaska_elpaso_controls.png: H2 + H3 substrate-ablation comparison
"""
from __future__ import annotations

import sys
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(r"D:/Sharks Ice Cream")
CLEAN = PROJECT_ROOT / "data" / "clean"
RESULTS = PROJECT_ROOT / "results"
FIGS = PROJECT_ROOT / "figures"
FIGS.mkdir(parents=True, exist_ok=True)

# Hemisphere classification per v1.2 Change 6
SOUTHERN_HEMISPHERE_REGIONS = {
    "au_new_south_wales", "au_western_australia", "au_queensland",
    "au_south_australia", "au_victoria", "au_tasmania", "au_northern_territory",
    "za_western_cape", "za_eastern_cape", "za_kwazulu_natal",
    "nz",
}


def normalize_0_100(s: pd.Series) -> pd.Series:
    if s.max() == s.min():
        return pd.Series([50.0] * len(s), index=s.index)
    return (s - s.min()) / (s.max() - s.min()) * 100


def _shift_for_sh(week_series: pd.Series) -> pd.Series:
    """Map ISO week → display position with SH summer (Dec-Feb) centered:
    weeks 27..53 → 1..27, weeks 1..26 → 28..53. SH summer (week 50-ish iso)
    ends up around display position 24."""
    return week_series.apply(lambda w: w - 26 if w >= 27 else w + 27)


def _plot_one_panel(ax, trends_df, sharks_df, peak_phase_df, region: str):
    """Plot one region panel onto ax. Hemisphere-aware x-axis shifting for SH."""
    is_sh = region in SOUTHERN_HEMISPHERE_REGIONS
    t = trends_df[trends_df["region"] == region]
    s = sharks_df[sharks_df["region"] == region]
    t_pool = (t[t["iso_year"] != 2020]
              .groupby("iso_week")["value"].mean().reset_index())
    s_pool = (s[s["iso_year"] != 2020]
              .groupby("iso_week")["attack_count"].mean().reset_index())
    if is_sh:
        t_pool["xpos"] = _shift_for_sh(t_pool["iso_week"])
        s_pool["xpos"] = _shift_for_sh(s_pool["iso_week"])
    else:
        t_pool["xpos"] = t_pool["iso_week"]
        s_pool["xpos"] = s_pool["iso_week"]
    t_pool = t_pool.sort_values("xpos")
    s_pool = s_pool.sort_values("xpos")
    if len(t_pool):
        ax.plot(t_pool["xpos"], normalize_0_100(t_pool["value"]),
                  label="ice cream Trends", color="#1f77b4", lw=2.2)
    if len(s_pool):
        ax.plot(s_pool["xpos"], normalize_0_100(s_pool["attack_count"]),
                  label="shark attacks (GSAF)", color="#d62728", lw=2.2)
    rp = peak_phase_df[peak_phase_df["region"] == region]
    qualifying = rp[rp["both_qualify"]]
    if len(qualifying) > 0:
        mean_t_pk = float(qualifying["trends_peak_week"].mean())
        mean_s_pk = float(qualifying["shark_peak_week"].mean())
        # Δ is on season-order axis (already in peak_phase.csv from v1.2)
        if "delta_weeks" in qualifying.columns:
            mean_delta = float(qualifying["delta_weeks"].mean())
        else:
            mean_delta = mean_s_pk - mean_t_pk
        if is_sh:
            t_xpos = _shift_for_sh(pd.Series([mean_t_pk])).iloc[0]
            s_xpos = _shift_for_sh(pd.Series([mean_s_pk])).iloc[0]
        else:
            t_xpos, s_xpos = mean_t_pk, mean_s_pk
        ax.axvline(t_xpos, color="#1f77b4", ls="--", alpha=0.5)
        ax.axvline(s_xpos, color="#d62728", ls="--", alpha=0.5)
        ax.set_title(f"{region.replace('_', ' ').title()}: "
                      f"Δ = {mean_delta:+.1f} wk  (n={len(qualifying)} seasons)",
                      fontsize=9)
    else:
        ax.set_title(f"{region.replace('_', ' ').title()}: no qualifying seasons",
                      fontsize=9)
    # Focal season axvspan: NH weeks 18-40 directly; SH = display positions
    # corresponding to iso weeks 44-53 ∪ 1-16 = display 18-27 ∪ 28-43.
    # That's a contiguous display block 18-43 — clean visual band.
    if is_sh:
        ax.axvspan(18, 43, alpha=0.05, color="green", label="SH focal season")
        ax.set_xlabel("display week (SH-centered: Jul=1, Jan=27)")
    else:
        ax.axvspan(18, 40, alpha=0.05, color="green", label="NH focal season")
        ax.set_xlabel("ISO week")
    ax.set_ylabel("normalized (0-100)")
    ax.set_xlim(1, 53)
    ax.legend(loc="upper left", fontsize=7)
    ax.grid(alpha=0.3)


def _fig_grid(regions, trends, sharks, peak_phase, out_path: Path,
              suptitle: str, cols: int = 3):
    n = len(regions)
    if n == 0:
        print(f"  {out_path.name}: no regions to plot")
        return
    rows = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(4.4 * cols, 3.2 * rows),
                              squeeze=False)
    for i, region in enumerate(regions):
        _plot_one_panel(axes[i // cols, i % cols], trends, sharks, peak_phase, region)
    for j in range(n, rows * cols):
        axes[j // cols, j % cols].axis("off")
    fig.suptitle(suptitle, fontsize=12, y=1.00)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(f"  Wrote {out_path}")


def fig1_peak_phase_panels():
    """Per-region panels split by hemisphere (v1.2 Change 6). NH and SH each get
    their own figure for clarity; full 23-region grid is the appendix."""
    trends = pd.read_parquet(CLEAN / "trends_weekly.parquet")
    sharks = pd.read_parquet(CLEAN / "sharks_gsaf_weekly.parquet")
    peak_phase = pd.read_csv(RESULTS / "peak_phase.csv")
    peak_phase = peak_phase[peak_phase["shark_source"] == "gsaf"]
    all_regions = sorted(set(trends["region"].unique())
                            & set(sharks["region"].unique()))
    nh_regions = [r for r in all_regions if r not in SOUTHERN_HEMISPHERE_REGIONS]
    sh_regions = [r for r in all_regions if r in SOUTHERN_HEMISPHERE_REGIONS]
    # Filter controls (anchorage_dma, el_paso_dma) off NH headline fig
    nh_primary = [r for r in nh_regions if not r.endswith("_dma")]
    _fig_grid(nh_primary, trends, sharks, peak_phase,
              FIGS / "fig1_peak_phase_panels_nh.png",
              "Peak-phase diagnostic — Northern Hemisphere (NH summer focal, 2020 excluded)")
    _fig_grid(sh_regions, trends, sharks, peak_phase,
              FIGS / "fig1_peak_phase_panels_sh.png",
              "Peak-phase diagnostic — Southern Hemisphere (SH summer focal, 2020 excluded)")


def fig2_delta_distribution():
    """Per-region Δ distribution, ordered by hemisphere then mean."""
    peak_phase = pd.read_csv(RESULTS / "peak_phase.csv")
    peak_phase = peak_phase[(peak_phase["shark_source"] == "gsaf") &
                              peak_phase["both_qualify"]]
    if len(peak_phase) == 0:
        print("  fig2: nothing to plot")
        return
    # Order: NH ascending mean Δ, then SH ascending mean Δ (separated visually)
    means = (peak_phase.groupby("region")["delta_weeks"].mean()
              .reset_index().rename(columns={"delta_weeks": "mean_delta"}))
    means["hemisphere"] = means["region"].apply(
        lambda r: "SH" if r in SOUTHERN_HEMISPHERE_REGIONS else "NH")
    means = means.sort_values(["hemisphere", "mean_delta"])
    regions = means["region"].tolist()
    hemispheres = means["hemisphere"].tolist()
    fig, ax = plt.subplots(figsize=(12, max(5, 0.45 * len(regions))))
    y_positions = list(range(len(regions)))
    for i, (region, hemi) in enumerate(zip(regions, hemispheres)):
        deltas = peak_phase[peak_phase["region"] == region]["delta_weeks"].values
        color = "#1f77b4" if hemi == "NH" else "#ff7f0e"
        ax.scatter(deltas, [i] * len(deltas), alpha=0.45, s=70, color=color)
        mean_d = float(np.mean(deltas))
        ax.scatter([mean_d], [i], color="black", s=160, marker="|", zorder=5)
    # Hemisphere separator
    sep_idx = sum(1 for h in hemispheres if h == "NH") - 0.5
    if 0 <= sep_idx < len(regions) - 1:
        ax.axhline(sep_idx + 0.5, color="grey", lw=0.4, ls=":")
    ax.axvline(0, color="grey", ls="-", lw=0.8)
    ax.axvline(3, color="green", ls="--", lw=0.8, label="H1 threshold (Δ≥3)")
    ax.set_yticks(y_positions, [
        f"{r.replace('_', ' ').title()} ({h})"
        for r, h in zip(regions, hemispheres)])
    ax.set_xlabel("phase offset Δ in weeks (shark peak − ice cream peak, season-ordered)")
    ax.set_title("Per-season phase offsets by region (GSAF primary, 2020 excluded)\n"
                 "Black bar = mean. Blue=NH, Orange=SH.")
    ax.legend()
    ax.grid(alpha=0.3, axis="x")
    fig.tight_layout()
    fig.savefig(FIGS / "fig2_delta_distribution.png", dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(f"  Wrote {FIGS / 'fig2_delta_distribution.png'}")


def fig3_within_stratum_collapse():
    """§6.2: unconditional r vs within-bin mean r per region."""
    try:
        with open(RESULTS / "robustness.json") as f:
            rob = json.load(f)
    except FileNotFoundError:
        print("  fig3: robustness.json not yet present")
        return
    summary = rob.get("section_6_2_within_stratum_correlation", {}).get("within_stratum", {})
    regions = [k[:-len("_summary")] for k in summary if k.endswith("_summary")]
    if not regions:
        print("  fig3: no within-stratum summary entries")
        return
    uncond = [summary[r + "_summary"]["uncond_r"] for r in regions]
    within = [summary[r + "_summary"]["mean_within_r_weighted"] for r in regions]
    x = np.arange(len(regions))
    fig, ax = plt.subplots(figsize=(11, 5))
    w = 0.35
    ax.bar(x - w/2, uncond, w, label="Unconditional r", color="#d62728")
    ax.bar(x + w/2, within, w, label="Within-temp-bin r (weighted mean)", color="#1f77b4")
    ax.axhline(0, color="black", lw=0.5)
    ax.set_xticks(x, [r.replace("_", " ").title() for r in regions], rotation=20)
    ax.set_ylabel("Pearson r (Trends, attacks)")
    ax.set_title("Confounding-collapse diagnostic: unconditional vs within-stratum "
                 "correlation\n(temperature controlled in 5°F bins per pre-reg §6.2)")
    ax.legend()
    ax.grid(alpha=0.3, axis="y")
    fig.tight_layout()
    fig.savefig(FIGS / "fig3_within_stratum_collapse.png", dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(f"  Wrote {FIGS / 'fig3_within_stratum_collapse.png'}")


def fig_controls():
    """Alaska (H2) + El Paso (H3) controls vs Florida benchmark."""
    trends = pd.read_parquet(CLEAN / "trends_weekly.parquet")
    sharks = pd.read_parquet(CLEAN / "sharks_gsaf_weekly.parquet")
    panels = [
        ("florida", "Florida (benchmark — coastal substrate)"),
        ("alaska", "Alaska (H2 ice-cream-pathway control)"),
        ("el_paso_dma", "El Paso DMA (H3 absence-of-shark control)"),
        ("anchorage_dma", "Anchorage DMA (Alaska Trends)"),
    ]
    fig, axes = plt.subplots(len(panels), 1, figsize=(11, 3.0 * len(panels)),
                                squeeze=False)
    for i, (region, title) in enumerate(panels):
        ax = axes[i, 0]
        t = trends[(trends["region"] == region) & (trends["iso_year"] != 2020)]
        s = sharks[(sharks["region"] == region) & (sharks["iso_year"] != 2020)] \
              if region in sharks["region"].unique() else pd.DataFrame()
        if len(t):
            t_pool = t.groupby("iso_week")["value"].mean()
            ax.plot(t_pool.index, normalize_0_100(t_pool), color="#1f77b4",
                      lw=2.0, label="Trends (norm)")
        if len(s):
            s_pool = s.groupby("iso_week")["attack_count"].mean()
            ax.plot(s_pool.index, normalize_0_100(s_pool), color="#d62728",
                      lw=2.0, label="Sharks (norm)")
        else:
            ax.text(0.5, 0.5, "No shark substrate (region not in coastal panel)",
                     transform=ax.transAxes, ha="center", va="center",
                     fontsize=11, color="grey")
        ax.set_title(title)
        ax.set_xlabel("ISO week")
        ax.axvspan(18, 40, alpha=0.05, color="green")
        ax.legend(loc="upper left", fontsize=8)
        ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGS / "fig_alaska_elpaso_controls.png", dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(f"  Wrote {FIGS / 'fig_alaska_elpaso_controls.png'}")


def main():
    print("=" * 80)
    print("STAGE 6: figures")
    print("=" * 80)
    fig1_peak_phase_panels()
    fig2_delta_distribution()
    fig3_within_stratum_collapse()
    fig_controls()


if __name__ == "__main__":
    main()
