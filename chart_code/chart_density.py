"""Density chart: how much of each link survives when the other variable is held constant.

Two dumbbells. Top: walkability ~ walk share, raw and with density held constant. Bottom:
density ~ walk share, raw and with walkability held constant. Combined within-region links
(437 regions, weighted by ZCTA count) with 95% intervals from resampling regions.
Reads output/density_check.csv from 03_robustness.R.

From the capstone folder:
    python chart_code/chart_density.py output/density_check.csv charts/chart_density.png
"""
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

src, out = sys.argv[1], sys.argv[2]
D = pd.read_csv(src).set_index("measure")
rows = [
    ("Walkability", "walkability ~ walk share", "walkability ~ walk share, density held constant",
     "density held constant"),
    ("Density", "density ~ walk share", "density ~ walk share, walkability held constant",
     "walkability held constant"),
]
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, LIGHT = "#257de0", "#9ec5f0"
BAR = 0.10

fig, ax = plt.subplots(figsize=(8, 4.2), dpi=150)
ax.axvline(0, color=INK2, lw=1, zorder=1)
ax.axvline(BAR, color=INK2, lw=1, ls=(0, (4, 3)), zorder=1)
ax.text(BAR, 1.72, " +0.10: the bar\n set at the check-in", fontsize=8, color=INK2, va="bottom")
for y, (name, raw, held, held_txt) in zip([1, 0], rows):
    r0, r1 = D.loc[raw], D.loc[held]
    ax.plot([r1.r, r0.r], [y, y], color=GRID, lw=6, solid_capstyle="round", zorder=2)
    for r, col in ((r0, LIGHT), (r1, BLUE)):
        ax.plot([r.lo, r.hi], [y, y], color=col, lw=2, zorder=3)
        ax.scatter([r.r], [y], s=90, color=col, edgecolor="white", linewidth=1.2, zorder=4)
    ax.annotate(f"on its own {r0.r:+.2f}", (r0.r, y), xytext=(0, 11), textcoords="offset points",
                ha="center", fontsize=8.5, color=INK2)
    ax.annotate(f"{held_txt} {r1.r:+.2f}", (r1.r, y), xytext=(0, -17), textcoords="offset points",
                ha="center", fontsize=8.5, color=INK)
    kept = r1.r / r0.r
    ax.text(0.36, y, f"keeps {kept:.0%}", fontsize=9, color=INK, va="center")
ax.set_yticks([1, 0])
ax.set_yticklabels(["Walkability vs\nwalk share", "Density vs\nwalk share"], fontsize=9.5, color=INK)
ax.set_ylim(-0.6, 1.95)
ax.set_xlim(-0.02, 0.42)
ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(axis="x", colors=INK2, labelsize=9)
ax.tick_params(axis="y", length=0)
ax.set_xlabel("Combined within-region link (Spearman r, 95% interval)", fontsize=9.5, color=INK)
ax.set_title("Holding density constant halves the walkability link, but does not erase it",
             loc="left", fontsize=12, color=INK, pad=22)
ax.text(0, 1.03, "437 regions, 23,912 ZCTAs. Light dot: the link on its own. Dark dot: with the "
        "other variable held constant.", transform=ax.transAxes, fontsize=8, color=INK2)
fig.text(0.01, 0.01, "Held constant = rank partial correlation within each region. Intervals: 2,000 "
         "resamples of whole regions. Density = EPA SLD D1B.", fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(out)
print(f"wrote {out}: walkability {D.loc[rows[0][1]].r:+.3f} -> {D.loc[rows[0][2]].r:+.3f}, "
      f"density {D.loc[rows[1][1]].r:+.3f} -> {D.loc[rows[1][2]].r:+.3f}")
