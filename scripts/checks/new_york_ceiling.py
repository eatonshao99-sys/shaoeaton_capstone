# new_york_ceiling.py -- Python reference for part 3 of scripts/05_new_york.R (7 Dec 2026).
#
# Tests the check-in's reading of the New York cell: that the walkability index "runs out of
# range" there (45% of its ZCTAs sit within 1 point of the national 95th percentile), so it
# cannot tell walkable places apart. If that were the cause:
#   (a) inside the New York cell, the link should recover among ZCTAs BELOW the top band;
#   (b) in other large regions, the link should fade among ZCTAs IN the top band.
# Top band = WALK_NOTR at or above (national 95th percentile - 1), as in density_nyc.py.
#
# Run after 02_falsification_test.R, from the capstone folder:
#   python scripts/checks/new_york_ceiling.py output/walkshare_zcta.csv
import sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr

u = pd.read_csv(sys.argv[1], dtype={"ZCTA": str})
u = u[u.WALK_NOTR.notna() & u.WS.notna()]
top = np.quantile(u.WALK_NOTR, .95) - 1
sp = lambda d: spearmanr(d.WALK_NOTR, d.WS).correlation if len(d) >= 20 else np.nan
print(f"top band: WALK_NOTR >= {top:.2f}")

ny = u[u.CELL == "40 -74"]
b, t = ny[ny.WALK_NOTR < top], ny[ny.WALK_NOTR >= top]
print(f"\n(a) New York cell: all {len(ny)} ZCTAs {sp(ny):+.3f} | below top band {len(b)} {sp(b):+.3f} "
      f"| in top band {len(t)} {sp(t):+.3f}")

nc = u.CELL.value_counts()
rows = []
for c, z in u[u.CELL.isin(nc[nc >= 100].index) & (u.CELL != "40 -74")].groupby("CELL"):
    t = z[z.WALK_NOTR >= top]
    if len(t) >= 20:
        rows.append(dict(CELL=c, n_top=len(t), r_top=sp(t), r_below=sp(z[z.WALK_NOTR < top])))
R = pd.DataFrame(rows)
print(f"\n(b) other large regions with 20+ top-band ZCTAs: {len(R)} | link in the top band positive in "
      f"{int((R.r_top > 0).sum())} | median top-band link {R.r_top.median():+.3f} "
      f"(below the band {R.r_below.median():+.3f})")
print(R.sort_values("r_top").to_string(index=False, float_format=lambda v: f"{v:+.3f}"))
