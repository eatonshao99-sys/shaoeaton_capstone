"""Chart 3: the 40 large regions as a forest plot.

Each row is a region with 100+ usable ZCTAs, labelled with the main place in it (region_names.py): its within-region Spearman r between walkability
(no transit) and walk share, with a 95% interval from resampling ZCTAs inside the region.
Reads output/large_regions_ci.csv from 03_robustness.R.

From the capstone folder:
    python chart_code/chart3_large_regions.py output/large_regions_ci.csv charts/chart3_large_regions.png
"""
import os
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from region_names import NAMES

src, out = sys.argv[1], sys.argv[2]
B = pd.read_csv(src).sort_values("r_walk").reset_index(drop=True)
NYC = "40 -74"
comb = (B.r_walk * B.n).sum() / B.n.sum()

INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE, GRAY = "#257de0", "#d4691e", "#b3b3b3"

def label(cell, n):
    return f"{NAMES[cell]}  ({n})"

fig, ax = plt.subplots(figsize=(8.6, 10), dpi=150)
ax.axvline(0, color=INK2, lw=1, zorder=1)
ax.axvline(comb, color=INK2, lw=1, ls=(0, (4, 3)), zorder=1)
ax.text(comb, len(B) - 0.2, f" 40 regions combined\n (by ZCTA count) {comb:+.2f}",
        fontsize=8, color=INK2, va="bottom")
for i, row in B.iterrows():
    is_nyc = row.CELL == NYC
    clear = row.lo > 0
    col = ORANGE if is_nyc else (BLUE if clear else GRAY)
    ax.plot([row.lo, row.hi], [i, i], color=col, lw=2, solid_capstyle="round", zorder=2)
    ax.scatter([row.r_walk], [i], s=36, color=col, edgecolor="white", linewidth=1, zorder=3)
ax.set_yticks(range(len(B)))
ax.set_yticklabels([label(c, n) for c, n in zip(B.CELL, B.n)], fontsize=8, color=INK)
for t, c in zip(ax.get_yticklabels(), B.CELL):
    if c == NYC:
        t.set_fontweight("bold")
ax.set_ylim(-0.8, len(B) + 0.8)
ax.set_xlim(-0.75, 0.9)
ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(axis="x", colors=INK2, labelsize=9)
ax.tick_params(axis="y", length=0)
ax.set_xlabel("Inside the region: walkability vs share who walk to work (Spearman r, 95% interval)",
              fontsize=9.5, color=INK)
n_pos, n_clear = int((B.r_walk > 0).sum()), int((B.lo > 0).sum())
fig.suptitle(f"In {n_pos} of {len(B)} large regions, walking to work rises with walkability",
             x=0.02, ha="left", fontsize=12, color=INK)
fig.text(0.02, 0.952, f"Each row is a 1x1 degree region with 100+ ZCTAs, named for the main place in it (ZCTA count in brackets).\n"
         f"Blue: interval clear of zero ({n_clear}). Gray: interval crosses zero. Orange: New York City & Long Island.",
         fontsize=8, color=INK2, va="top")
fig.text(0.01, 0.005, "Intervals: 2,000 resamples of ZCTAs within each region. Sources: EPA Smart "
         "Location Database v3, ACS 2020-2024 B08301.", fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.015, 1, 0.925))
fig.savefig(out)
print(f"wrote {out}: {len(B)} regions, {n_pos} positive, {n_clear} clear of zero, combined {comb:+.3f}")
