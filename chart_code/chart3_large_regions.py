"""Chart 3: the 40 large regions as a forest plot.

Each row is a region with 100+ usable ZCTAs, labelled with the main place in it (region_names.py): its within-region Spearman r between walkability
(no transit) and walk share, with a 95% interval from resampling ZCTAs inside the region.
Reads output/large_regions_ci.csv from 03_robustness.R. With --compact as a third argument, draws
only the 5 strongest and 5 weakest regions and New York, with one row standing for the other 29.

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
COMPACT = "--compact" in sys.argv[3:]   # 5 strongest, 5 weakest, New York, and one row for the rest
B = pd.read_csv(src).sort_values("r_walk").reset_index(drop=True)
NYC = "40 -74"
comb = (B.r_walk * B.n).sum() / B.n.sum()

INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE, GRAY = "#257de0", "#d4691e", "#b3b3b3"

def label(cell, n):
    return f"{NAMES[cell]}  ({n})"

if COMPACT:   # bottom: New York + the 5 weakest; one row for the middle; top: the 5 strongest
    low, mid, high = B.iloc[:6], B.iloc[6:-5], B.iloc[-5:]
    S = pd.concat([low, high]).reset_index(drop=True)
    S["y"] = list(range(6)) + list(range(7, 12))
    GAP_Y = 6
else:
    S = B.copy(); S["y"] = range(len(B))
top = int(S.y.max())

fig, ax = plt.subplots(figsize=(8.6, 5.0 if COMPACT else 10), dpi=150)
ax.axvline(0, color=INK2, lw=1, zorder=1)
ax.axvline(comb, color=INK2, lw=1, ls=(0, (4, 3)), zorder=1)
ax.text(comb, top + 0.8, f" 40 regions combined\n (by ZCTA count) {comb:+.2f}",
        fontsize=8, color=INK2, va="bottom")
if COMPACT:   # the middle regions as one row: the span of their estimates
    m_clear, m_pos = int((mid.lo > 0).sum()), int((mid.r_walk > 0).sum())
    ax.plot([mid.r_walk.min(), mid.r_walk.max()], [GAP_Y, GAP_Y], color=BLUE, lw=7, alpha=0.25,
            solid_capstyle="round", zorder=2)
for _, row in S.iterrows():
    i = row.y
    is_nyc = row.CELL == NYC
    clear = row.lo > 0
    col = ORANGE if is_nyc else (BLUE if clear else GRAY)
    ax.plot([row.lo, row.hi], [i, i], color=col, lw=2, solid_capstyle="round", zorder=2)
    ax.scatter([row.r_walk], [i], s=36, color=col, edgecolor="white", linewidth=1, zorder=3)
ticks, labels = list(S.y), [label(c, n) for c, n in zip(S.CELL, S.n)]
if COMPACT:
    ticks.append(GAP_Y)
    labels.append(f"{len(mid)} more regions, all positive"
                  + (", all clear of zero" if m_clear == len(mid) else f", {m_clear} clear of zero"))
ax.set_yticks(ticks)
ax.set_yticklabels(labels, fontsize=8, color=INK)
for t, txt in zip(ax.get_yticklabels(), labels):
    if txt.startswith(NAMES[NYC]):
        t.set_fontweight("bold")
    elif txt.endswith("clear of zero") and "more regions" in txt:
        t.set_color(INK2); t.set_fontstyle("italic")
ax.set_ylim(-0.8, top + (1.6 if COMPACT else 0.8))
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
shown = (f"The 5 strongest and 5 weakest of the 40 large regions, plus New York; the shaded row spans the other {len(mid)}.\n"
         if COMPACT else "")
fig.text(0.02, 0.952 if not COMPACT else 0.915,
         f"{shown}Each row is a 1x1 degree region with 100+ ZCTAs, named for the main place in it (ZCTA count in brackets).\n"
         f"Blue: interval clear of zero ({n_clear} of 40). Gray: interval crosses zero. Orange: New York City & Long Island.",
         fontsize=8, color=INK2, va="top")
fig.text(0.01, 0.005, "Intervals: 2,000 resamples of ZCTAs within each region. Sources: EPA Smart "
         "Location Database v3, ACS 2020-2024 B08301.", fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.03, 1, 0.83) if COMPACT else (0, 0.015, 1, 0.925))
fig.savefig(out)
print(f"wrote {out}: {len(B)} regions, {n_pos} positive, {n_clear} clear of zero, combined {comb:+.3f}")
