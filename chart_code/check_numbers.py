import sys; sys.path.insert(0, sys.argv[1])
from read_rds import read_rds
import numpy as np, pandas as pd
from scipy.stats import spearmanr
d = read_rds(sys.argv[2])
sp = lambda a,b: spearmanr(a,b,nan_policy='omit').correlation
print('n', len(d), 'overall', round(sp(d.NATWALKIND,d.LPA),3))
for m in ['LPA','OBESITY','DIABETES','BPHIGH','MHLTH','CASTHMA']:
    x=d[d[m].notna()]; print(m, round(sp(x.NATWALKIND,x[m]),3))
d['CELL']=np.floor(d.LAT).astype(int).astype(str)+' '+np.floor(d.LON).astype(int).astype(str)
nc=d.CELL.value_counts(); k=d[d.CELL.isin(nc[nc>=20].index)].copy()
rc=k.groupby('CELL').apply(lambda z: sp(z.NATWALKIND,z.LPA)); n=k.groupby('CELL').size()
print('cells', len(rc), 'zctas', len(k), 'within-cell r', round((rc*n).sum()/n.sum(),3))
def slope(x, g=None):
    y=x.LPA.values.astype(float); w=x.NATWALKIND.values.astype(float)
    if g is None: y=y-y.mean(); w=w-w.mean()
    else: y=y-x.groupby(g).LPA.transform('mean').values; w=w-x.groupby(g).NATWALKIND.transform('mean').values
    return (w*y).sum()/(w*w).sum()
print('slope national', round(slope(d),3), 'subset', round(slope(k),3), 'within cell', round(slope(k,'CELL'),3))
