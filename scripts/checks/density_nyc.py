# density_nyc.py -- two robustness checks on the falsification test (Python reference, 5 Dec 2026).
#   1. Density: the within-region link between walkability (no transit) and walk share, with
#      residential density (D1B) held constant inside each region (rank-based partial correlation).
#      The check-in's line: the claim fails if this falls below +0.10.
#   2. New York: inside cell "40 -74" (New York City & Long Island; 19 of its 309 ZCTAs are in NJ), walkability against walk,
#      transit and walk-plus-transit shares, and how bunched the index is there.
# Run walk_notr.py first (it writes walk_notr_py.csv), then from the capstone folder:
#   python scripts/checks/density_nyc.py chart_code pipeline/output/stage5_final.rds data/acs2024_b08301_zcta.csv walk_notr_py.csv
# Needs pandas, numpy, scipy. Intervals use 2,000 resamples of whole regions (seed 1).
import sys
sys.path.insert(0, sys.argv[1])
from read_rds import read_rds
import numpy as np, pandas as pd
from scipy.stats import rankdata, spearmanr
f = read_rds(sys.argv[2])
s = f[(f.HAS_OUTCOME==True)&f.LPA.notna()&f.NATWALKIND.notna()&(f.NATWALKIND_COV>=0.5)].copy()
s["CELL"] = np.floor(s.LAT).astype(int).astype(str)+" "+np.floor(s.LON).astype(int).astype(str)
a = pd.read_csv(sys.argv[3], dtype={"ZCTA":str})
a["DENOM"] = a.B08301_001E - a.B08301_021E
a["WS"] = np.where(a.DENOM>0, a.B08301_019E/a.DENOM, np.nan)
a["TS"] = np.where(a.DENOM>0, a.B08301_010E/a.DENOM, np.nan)
a["WTS"] = np.where(a.DENOM>0, (a.B08301_019E+a.B08301_010E)/a.DENOM, np.nan)
w = pd.read_csv(sys.argv[4], dtype={"ZCTA":str})
u = s.merge(w,on="ZCTA").merge(a[["ZCTA","DENOM","WS","TS","WTS"]],on="ZCTA")
u = u[u.WS.notna()].copy()
u["D1B"] = pd.to_numeric(u.D1B, errors="coerce")
print("usable:", len(u), "| D1B missing:", int(u.D1B.isna().sum()))
print("national Spearman: WALK_NOTR~D1B %+.3f | WS~D1B %+.3f" % (spearmanr(u.WALK_NOTR,u.D1B,nan_policy='omit').correlation, spearmanr(u.WS,u.D1B,nan_policy='omit').correlation))
def partial(x,y,z):
    rx,ry,rz = rankdata(x),rankdata(y),rankdata(z)
    res = lambda v: v - np.polyval(np.polyfit(rz,v,1),rz)
    ex,ey = res(rx),res(ry)
    return np.corrcoef(ex,ey)[0,1]
nc = u.CELL.value_counts(); k = u[u.CELL.isin(nc[nc>=20].index)].dropna(subset=["D1B"])
rows=[]
for c,z in k.groupby("CELL"):
    if len(z)<20 or z.WS.nunique()<2: continue
    rows.append(dict(CELL=c,n=len(z),r=spearmanr(z.WALK_NOTR,z.WS).correlation,
        rp=partial(z.WALK_NOTR.values,z.WS.values,z.D1B.values),
        r_dens=spearmanr(z.D1B,z.WS).correlation,
        rp_dens=partial(z.D1B.values,z.WS.values,z.WALK_NOTR.values),
        r_wts=spearmanr(z.WALK_NOTR,z.WTS).correlation))
R = pd.DataFrame(rows).dropna()
comb = lambda col, d=R: (d[col]*d.n).sum()/d.n.sum()
rng = np.random.default_rng(1)
def ci(col):
    b=[comb(col,R.iloc[rng.integers(0,len(R),len(R))]) for _ in range(2000)]
    return np.quantile(b,[.025,.975])
big = R[R.n>=100]
print(f"\nregions {len(R)}, ZCTAs {int(R.n.sum())}")
for col,lab in [("r","walkability ~ walk share (as before)"),("rp","walkability ~ walk share, density held constant"),
                ("r_dens","density ~ walk share"),("rp_dens","density ~ walk share, walkability held constant"),
                ("r_wts","walkability ~ walk+transit share")]:
    lo,hi = ci(col); print(f"  {lab:50s} {comb(col):+.3f}  95% {lo:+.3f} to {hi:+.3f}  | positive in {(big[col]>0).sum()}/{len(big)} large")
ny = u[u.CELL=="40 -74"]
print(f"\nNYC cell 40 -74: {len(ny)} ZCTAs")
for col,lab in [("WS","walk share"),("TS","transit share"),("WTS","walk+transit share"),("D1B","density")]:
    print(f"  walkability ~ {lab:20s} {spearmanr(ny.WALK_NOTR,ny[col],nan_policy='omit').correlation:+.3f}")
print("  median transit share NYC %.1f%% vs all usable %.1f%%" % (100*ny.TS.median(), 100*u.TS.median()))
print("  NYC partial (density held):", round(partial(ny.dropna(subset=['D1B']).WALK_NOTR.values, ny.dropna(subset=['D1B']).WS.values, ny.dropna(subset=['D1B']).D1B.values),3))
print("\nregions with negative walk-share link:", int((R.r<0).sum()), "of", len(R))
print(R.sort_values("r").head(5)[["CELL","n","r","r_wts"]].to_string(index=False))

# How bunched is the index in the New York cell?
allw = u.WALK_NOTR
q = lambda x: np.round(np.quantile(x, [.1, .25, .5, .75, .9]), 1)
iqr = lambda x: np.quantile(x, .75) - np.quantile(x, .25)
print("\nWALK_NOTR quantiles (10/25/50/75/90)  all usable:", q(allw), " NYC:", q(ny.WALK_NOTR))
print("NYC spread (IQR) as a share of the national spread: %.2f" % (iqr(ny.WALK_NOTR) / iqr(allw)))
print("NYC share within 1 point of the national 95th percentile: %.2f" %
      (ny.WALK_NOTR >= np.quantile(allw, .95) - 1).mean())
