# Independent Python run of the proposal's falsification test, to check 02_falsification_test.R.
# Run walk_notr.py first, then from the capstone folder:
#   python scripts/checks/ftest.py chart_code pipeline/output/stage5_final.rds data/acs2024_b08301_zcta.csv walk_notr_py.csv
# Writes regions_py.csv and walkshare_zcta_py.csv (the ZCTA table, same columns as 02's output/walkshare_zcta.csv).
import sys
sys.path.insert(0, sys.argv[1])
from read_rds import read_rds
import numpy as np, pandas as pd
from scipy.stats import rankdata
f = read_rds(sys.argv[2])
s = f[(f.HAS_OUTCOME==True)&f.LPA.notna()&f.NATWALKIND.notna()&(f.NATWALKIND_COV>=0.5)].copy()
s["CELL"] = np.floor(s.LAT).astype(int).astype(str)+" "+np.floor(s.LON).astype(int).astype(str)
a = pd.read_csv(sys.argv[3], dtype={"ZCTA":str})
a["DENOM"] = a.B08301_001E - a.B08301_021E
a["WS"] = np.where(a.DENOM>0, a.B08301_019E/a.DENOM, np.nan)
a["CV"] = np.where(a.B08301_019E>0, (a.B08301_019M/1.645)/a.B08301_019E, np.nan)
w = pd.read_csv(sys.argv[4], dtype={"ZCTA":str})
d = s.merge(w, on="ZCTA").merge(a[["ZCTA","DENOM","WS","CV"]], on="ZCTA")
u = d[d.WS.notna()].copy()
print("usable:", len(u))
# Same columns as 02's output/walkshare_zcta.csv, so shifted_grid.py and new_york_ceiling.py can run without R.
u[["ZCTA","CELL","LAT","LON","WALK_NOTR","NATWALKIND","D1B","LPA","WS","DENOM","CV"]].to_csv("walkshare_zcta_py.csv", index=False)
from scipy.stats import spearmanr
print("national Spearman WALK_NOTR vs WS: %+.3f | NATWALKIND vs WS: %+.3f" % (spearmanr(u.WALK_NOTR,u.WS).correlation, spearmanr(u.NATWALKIND,u.WS).correlation))
def wcorr(x,y,wt):
    rx, ry = rankdata(x), rankdata(y)
    mx, my = np.average(rx,weights=wt), np.average(ry,weights=wt)
    return np.sum(wt*(rx-mx)*(ry-my))/np.sqrt(np.sum(wt*(rx-mx)**2)*np.sum(wt*(ry-my)**2))
def regions(x, minn):
    nc = x.CELL.value_counts(); k = x[x.CELL.isin(nc[nc>=minn].index)]
    rows=[]
    for c,z in k.groupby("CELL"):
        rows.append(dict(CELL=c, n=len(z), commuters=z.DENOM.sum(),
            r_ws=spearmanr(z.WALK_NOTR,z.WS).correlation,
            r_ws_w=wcorr(z.WALK_NOTR.values,z.WS.values,z.DENOM.values.astype(float)),
            r_lpa=spearmanr(z.WALK_NOTR,z.LPA).correlation))
    return pd.DataFrame(rows)
def report(R, label, B=2000, seed=1):
    R = R.dropna(subset=["r_ws","r_ws_w"])
    rng = np.random.default_rng(seed)
    comb = lambda r,wt: np.sum(r*wt)/np.sum(wt)
    est_u, est_w, est_l = comb(R.r_ws,R.n), comb(R.r_ws_w,R.commuters), comb(R.r_lpa,R.n)
    bu, bw = [], []
    for _ in range(B):
        i = rng.integers(0,len(R),len(R)); z = R.iloc[i]
        bu.append(comb(z.r_ws,z.n)); bw.append(comb(z.r_ws_w,z.commuters))
    big = R[R.n>=100]
    print(f"\n[{label}] regions: {len(R)}, ZCTAs: {int(R.n.sum())}")
    print(f"  combined within-region r, walk share, by ZCTA count: {est_u:+.3f}  95% {np.quantile(bu,.025):+.3f} to {np.quantile(bu,.975):+.3f}")
    print(f"  combined, commuter-weighted:                       {est_w:+.3f}  95% {np.quantile(bw,.025):+.3f} to {np.quantile(bw,.975):+.3f}")
    print(f"  combined within-region r, inactivity (same ZCTAs): {est_l:+.3f}")
    print(f"  regions with 100+ ZCTAs: {len(big)} | positive (unweighted): {(big.r_ws>0).sum()} | positive (weighted): {(big.r_ws_w>0).sum()}")
    return R
R = report(regions(u,20), "all usable ZCTAs, regions >= 20")
R.to_csv("regions_py.csv", index=False)
rel = u[u.CV<=0.30]
nc = rel.CELL.value_counts()
print("\nregions keeping 20+ reliable ZCTAs:", int((nc>=20).sum()), "of", u.CELL.value_counts().ge(20).sum())
if (nc>=20).sum() >= 3: report(regions(rel,20), "reliable ZCTAs only (CV<=0.30), regions >= 20")
