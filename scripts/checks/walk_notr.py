# Rebuilds the transit-free index (WALK_NOTR) by ZCTA, independently of R. Run from the capstone folder:
#   python scripts/checks/walk_notr.py chart_code pipeline/output/stage2_sld_clean.rds data/zcta_blkgrp_pieces.txt pipeline/output/stage5_final.rds
# Writes walk_notr_py.csv to the folder this is run from (edit the last line to move it).
import sys, time
sys.path.insert(0, sys.argv[1])
from read_rds import read_rds
import numpy as np, pandas as pd
t=time.time()
sld = read_rds(sys.argv[2]); print("stage2:", sld.shape, round(time.time()-t,1),"s")
keep = ["GEOID_BG","TOTPOP","NATWALKIND","D2A_RANKED","D2B_RANKED","D3B_RANKED"]
b = sld[keep].copy()
for v in keep[1:]: b[v] = pd.to_numeric(b[v], errors="coerce")
x = pd.read_csv(sys.argv[3], sep="|", dtype=str, keep_default_na=False)
area = pd.to_numeric(x.AREALAND_PART, errors="coerce").fillna(0)
bg = x.GEOID_BLKGRP_20.str.strip().str.zfill(12).str[:12]
zc = x.GEOID_ZCTA5_20.str.strip()
zc = zc.where(zc != "", None).str.zfill(5)
g = pd.DataFrame({"BG":bg,"ZCTA":zc.fillna(""),"A":area}).groupby(["BG","ZCTA"],as_index=False).A.sum()
g["tot"] = g.groupby("BG").A.transform("sum")
g["SHARE"] = np.where(g.tot>0, g.A/g.tot, np.nan)
g = g[(g.ZCTA!="") & g.SHARE.notna()]
pc = b.merge(g[["BG","ZCTA","SHARE"]], left_on="GEOID_BG", right_on="BG")
pc["WALK_NOTR"] = (pc.D3B_RANKED/3 + pc.D2B_RANKED/6 + pc.D2A_RANKED/6)*1.5
def agg(w, v):
    w = pd.Series(w, index=pc.index).fillna(0)
    zs = w.groupby(pc.ZCTA).transform("sum")
    w = w.where(zs != 0, pc.SHARE)
    ok = pc[v].notna()
    num = (w[ok]*pc[v][ok]).groupby(pc.ZCTA[ok]).sum(); den = w[ok].groupby(pc.ZCTA[ok]).sum()
    return num/den
f = read_rds(sys.argv[4])
s = f[(f.HAS_OUTCOME==True)&f.LPA.notna()&f.NATWALKIND.notna()&(f.NATWALKIND_COV>=0.5)].set_index("ZCTA")
nw = agg(pc.TOTPOP*pc.SHARE, "NATWALKIND").reindex(s.index)
print("replication max |diff| NATWALKIND:", float(np.nanmax(np.abs(nw - s.NATWALKIND))))
wn = agg(pc.TOTPOP*pc.SHARE, "WALK_NOTR").reindex(s.index)
print("WALK_NOTR: n", int(wn.notna().sum()), "range", round(wn.min(),2), round(wn.max(),2))
out = pd.DataFrame({"ZCTA": s.index, "WALK_NOTR": wn.values})
out.to_csv("walk_notr_py.csv", index=False)
