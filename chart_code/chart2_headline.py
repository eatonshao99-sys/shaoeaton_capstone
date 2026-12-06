"""Chart 2, the headline: one dot per region, comparing the two within-region links.

x: within-region Spearman r, walkability (no transit) vs physical inactivity (PLACES, modelled)
y: within-region Spearman r, walkability (no transit) vs walk-to-work share (ACS, surveyed)
Both on the same ZCTAs. Reads output/regions_walkshare.csv from 02_falsification_test.R.

From the capstone folder:
    python chart_code/chart2_headline.py output/regions_walkshare.csv charts/chart2_headline.png
Needs pandas and matplotlib (as A5's chart code).
"""
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

src, out = sys.argv[1], sys.argv[2]
R = pd.read_csv(src).dropna(subset=["r_ws", "r_lpa"])
big = R[R.n >= 100]
small = R[R.n < 100]
comb = lambda r, w: (r * w).sum() / w.sum()
cx, cy = comb(R.r_lpa, R.n), comb(R.r_ws, R.n)

INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, GRAY = "#257de0", "#b3b3b3"

fig, ax = plt.subplots(figsize=(8, 7), dpi=150)
for v in (0,):
    ax.axhline(v, color=INK2, lw=1, zorder=1)
    ax.axvline(v, color=INK2, lw=1, zorder=1)
ax.grid(color=GRID, lw=0.8, zorder=0)
ax.scatter(small.r_lpa, small.r_ws, s=small.n * 0.9, color=GRAY, alpha=0.6,
           edgecolor="white", linewidth=0.5, zorder=2, label=f"Regions with 20-99 ZCTAs ({len(small)})")
ax.scatter(big.r_lpa, big.r_ws, s=big.n * 0.9, color=BLUE, alpha=0.85,
           edgecolor="white", linewidth=0.8, zorder=3, label=f"Regions with 100+ ZCTAs ({len(big)})")
ax.scatter([cx], [cy], marker="X", s=160, color=INK, edgecolor="white", linewidth=1.2, zorder=4)
ax.annotate(f"All regions combined\ninactivity {cx:+.2f}, walk share {cy:+.2f}",
            (cx, cy), xytext=(0.62, 0.10), textcoords="data", fontsize=9, color=INK,
            bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=GRID),
            arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))

lim = 1.0
ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
ax.set_xlabel("Inside a region: walkability vs physical inactivity (Spearman r)", color=INK, fontsize=10)
ax.set_ylabel("Inside a region: walkability vs share who walk to work (Spearman r)", color=INK, fontsize=10)
ax.text(0.98, 0.98, "walk share rises\nwith walkability", transform=ax.transAxes,
        ha="right", va="top", fontsize=9, color=INK2)
ax.text(0.98, 0.02, "walk share falls\nwith walkability", transform=ax.transAxes,
        ha="right", va="bottom", fontsize=9, color=INK2)
ax.set_title("Inside regions, walking to work tracks walkability; modelled inactivity does not",
             loc="left", fontsize=12, color=INK, pad=24)
ax.text(0, 1.015, f"{len(R)} regions (1x1 degree cells with 20+ ZCTAs), {int(R.n.sum()):,} ZCTAs. "
        "Dot size = number of ZCTAs.", transform=ax.transAxes, fontsize=8.5, color=INK2)
for sp in ax.spines.values():
    sp.set_visible(False)
ax.tick_params(colors=INK2, labelsize=9)
ax.legend(loc="lower left", fontsize=8.5, frameon=False, markerscale=0.6)
fig.text(0.01, 0.005, "Sources: EPA Smart Location Database v3 (walkability without transit), "
         "CDC PLACES 2025 (inactivity), ACS 2020-2024 B08301 (walk to work).",
         fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.02, 1, 1))
fig.savefig(out)
print(f"wrote {out}: {len(R)} regions, combined inactivity {cx:+.3f}, walk share {cy:+.3f}")
