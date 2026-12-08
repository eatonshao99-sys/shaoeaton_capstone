"""Limits chart: the headline link under every check the claim has been put through.

One row per check, dot = combined within-region link, line = 95% interval. Blue rows are the
whole-country checks; the orange row is the New York cell on its own (same orange as chart 3).
Dashed line at +0.10, the bar set at the check-in for the density-held link.

Reads output/shifted_grid.csv (04_shifted_grid.R), output/density_check.csv (03_robustness.R)
and output/large_regions_ci.csv (03, for the New York row).

From the capstone folder:
    python chart_code/chart_limits.py output charts/chart_limits.png
"""
import os
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out_dir, out = sys.argv[1], sys.argv[2]
S = pd.read_csv(os.path.join(out_dir, "shifted_grid.csv"))
L = pd.read_csv(os.path.join(out_dir, "large_regions_ci.csv"))
D = pd.read_csv(os.path.join(out_dir, "density_check.csv")).set_index("measure")


def row(grid, measure):
    r = S[(S.grid == grid) & (S.measure == measure)].iloc[0]
    return r.r, r.lo, r.hi


ny = L[L.CELL == "40 -74"].iloc[0]
o, s = S[S.grid == "original"].iloc[0], S[S.grid != "original"].iloc[0]
rows = [  # label, (r, lo, hi), note, colour
    ("The test as run", row("original", "walkability ~ walk share"),
     f"{int(o.regions)} regions, {int(o.positive_large)} of {int(o.large)} large positive", "main"),
    ("Commuters weighted", row("original", "walkability ~ walk share, commuter-weighted"),
     "big-city ZCTAs count for more", "main"),
    ("Grid shifted half a degree", row("shifted half a degree", "walkability ~ walk share"),
     f"{int(s.regions)} regions, {int(s.positive_large)} of {int(s.large)} large positive", "main"),
    ("Density held constant", tuple(D.loc["walkability ~ walk share, density held constant", ["r", "lo", "hi"]]),
     "about half the link is shared with density", "main"),
    ("Density held, shifted grid", row("shifted half a degree", "walkability ~ walk share, density held constant"),
     "", "main"),
    ("New York cell alone", (ny.r_walk, ny.lo, ny.hi),
     f"{int(ny.n)} ZCTAs; the one large region that goes the other way", "ny"),
]

INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
COL = {"main": "#257de0", "ny": "#d9762b"}
BAR = 0.10

fig, ax = plt.subplots(figsize=(8.8, 4.6), dpi=150)
ax.axvline(0, color=INK2, lw=1, zorder=1)
ax.axvline(BAR, color=INK2, lw=1, ls=(0, (4, 3)), zorder=1)
n = len(rows)
ax.text(BAR, -0.5, " +0.10: the bar set at the check-in", fontsize=8, color=INK2, va="center")
for i, (label, (r, lo, hi), note, c) in enumerate(rows):
    y = n - 1 - i
    ax.plot([lo, hi], [y, y], color=COL[c], lw=2, solid_capstyle="round", zorder=3)
    ax.scatter([r], [y], s=70, color=COL[c], edgecolor="white", linewidth=1.5, zorder=4)
    ax.annotate(f"{r:+.2f}", (hi, y), xytext=(6, 0), textcoords="offset points",
                va="center", fontsize=8.5, color=INK)
    if note:
        ax.annotate(note, (hi, y), xytext=(36, 0), textcoords="offset points",
                    va="center", fontsize=8, color=INK2)
ax.axhline(0.5, color=GRID, lw=1, zorder=0)
ax.set_yticks(range(n))
ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=9.5, color=INK)
ax.set_ylim(-0.75, n - 0.4)
ax.set_xlim(-0.5, 0.9)
ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
for sp in ax.spines.values():
    sp.set_visible(False)
ax.tick_params(axis="x", colors=INK2, labelsize=9)
ax.tick_params(axis="y", length=0)
ax.set_xlabel("Within-region link, walkability vs share who walk to work (Spearman r, 95% interval)",
              fontsize=9, color=INK)
ax.set_title("The link holds under every whole-country check, and fails in New York", loc="left",
             fontsize=12, color=INK, pad=22)
ax.text(0, 1.03, "Blue: all regions combined, weighted by ZCTA count unless noted. Orange: one region.",
        transform=ax.transAxes, fontsize=8, color=INK2)
fig.text(0.01, 0.01, "Intervals: 2,000 resamples of whole regions (New York: of its ZCTAs). Not shown: 2019 "
         "index against 2020-2024 commuting; walkers to transit counted as transit.",
         fontsize=7, color=INK2)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(out)
print(f"wrote {out}: " + ", ".join(f"{r[0]} {r[1][0]:+.3f}" for r in rows))
