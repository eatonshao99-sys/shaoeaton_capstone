# Run from the capstone folder:
#   python scripts/checks/verify_acs.py chart_code pipeline/output/stage5_final.rds data/acs2024_b08301_zcta.csv
# Written 1 Dec 2026 to check the copied data against slope_check_output.txt and the proposal.
import sys
sys.path.insert(0, sys.argv[1])
from read_rds import read_rds
import numpy as np, pandas as pd
from scipy.stats import spearmanr
f = read_rds(sys.argv[2])
s = f[(f.HAS_OUTCOME == True) & f.LPA.notna() & f.NATWALKIND.notna() & (f.NATWALKIND_COV >= 0.5)].copy()
a = pd.read_csv(sys.argv[3], dtype={"ZCTA": str})
print("ACS rows:", len(a))
st = a.ZCTA.str[:3].astype(int)
print("ACS excl. PR (006-009):", int((~st.between(6, 9)).sum()))
a["DENOM"] = a.B08301_001E - a.B08301_021E
a["WALK_SHARE"] = np.where(a.DENOM > 0, a.B08301_019E / a.DENOM, np.nan)
a["WALK_CV"] = np.where(a.B08301_019E > 0, (a.B08301_019M / 1.645) / a.B08301_019E, np.nan)
a["WFH"] = np.where(a.B08301_001E > 0, a.B08301_021E / a.B08301_001E, np.nan)
m = s.merge(a, on="ZCTA", how="left", indicator=True)
print("analysis ZCTAs:", len(s), "| matched:", int((m._merge == "both").sum()))
u = m[m.WALK_SHARE.notna()]
print("usable walk share:", len(u))
print("Spearman NATWALKIND vs walk share: %+.3f" % spearmanr(u.NATWALKIND, u.WALK_SHARE).correlation)
print("median walk share: %.2f%%" % (100 * u.WALK_SHARE.median()))
print("zero walkers (usable):", int((u.B08301_019E == 0).sum()), "| (matched):", int((m[m._merge=='both'].B08301_019E == 0).sum()))
print("CV <= 0.30:", int((u.WALK_CV <= 0.30).sum()))
print("median WFH: %.2f%%" % (100 * m.WFH.median()))
