# Run from the capstone folder:
#   python scripts/checks/verify_stage5.py chart_code pipeline/output/stage5_final.rds
# Written 1 Dec 2026 to check the copied data against slope_check_output.txt and the proposal.
import sys
sys.path.insert(0, sys.argv[1])
from read_rds import read_rds
import numpy as np
f = read_rds(sys.argv[2])
print("stage5 rows:", len(f), "cols:", len(f.columns))
s = f[(f.HAS_OUTCOME == True) & f.LPA.notna() & f.NATWALKIND.notna() & (f.NATWALKIND_COV >= 0.5)].copy()
print("analysis set:", len(s))
s["CELL"] = np.floor(s.LAT).astype(int).astype(str) + " " + np.floor(s.LON).astype(int).astype(str)
nc = s.CELL.value_counts(); k = s[s.CELL.isin(nc[nc >= 20].index)]
print("cells >=20:", k.CELL.nunique(), "zctas:", len(k))
def slope(x, g=None):
    y = x.LPA.values.astype(float); w = x.NATWALKIND.values.astype(float)
    if g is None: y = y - y.mean(); w = w - w.mean()
    else:
        y = y - x.groupby(g).LPA.transform("mean").values
        w = w - x.groupby(g).NATWALKIND.transform("mean").values
    return (w * y).sum() / (w * w).sum()
print("slope national %+.3f | within cells %+.3f" % (slope(s), slope(k, "CELL")))
