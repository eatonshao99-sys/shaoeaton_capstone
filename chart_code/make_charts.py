import sys; sys.path.insert(0, sys.argv[1])
from read_rds import read_rds
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from scipy.stats import spearmanr
OUT = sys.argv[3]; d = read_rds(sys.argv[2])
BLUE, ORANGE, GREY, TXT, TXT2, GRID = '#257de0', '#f47230', '#b8b8b8', '#191919', '#666666', '#e6e6e6'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.edgecolor':GRID,'axes.labelcolor':TXT2,
  'xtick.color':TXT2,'ytick.color':TXT2,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150})
def titles(fig, t, s):
    fig.text(0.06, 0.965, t, fontsize=15, fontweight='bold', color=TXT, va='top')
    fig.text(0.06, 0.905, s, fontsize=10.5, color=TXT2, va='top')
def source(fig, s): fig.text(0.06, 0.02, s, fontsize=8.5, color=TXT2)
d['CELL']=np.floor(d.LAT).astype(int).astype(str)+' '+np.floor(d.LON).astype(int).astype(str)
nc=d.CELL.value_counts(); k=d[d.CELL.isin(nc[nc>=20].index)].copy()

# ---- Chart 1 (re-render with more bottom room)
q = pd.qcut(d.NATWALKIND, 4, labels=False); med = d.groupby(q).LPA.median()
fig, ax = plt.subplots(figsize=(9, 6.0)); fig.subplots_adjust(left=0.08, right=0.95, top=0.76, bottom=0.18)
d['WB'] = d.NATWALKIND.round().clip(2, 19); g = d.groupby('WB').LPA
m, lo, hi = g.median(), g.quantile(.25), g.quantile(.75)
ax.fill_between(m.index, lo, hi, color=BLUE, alpha=0.12, lw=0)
ax.plot(m.index, m, color=BLUE, lw=2.2, marker='o', ms=6, mec='white', mew=1.5)
ax.set_xlim(1.5, 19.5); ax.set_ylim(10, 40); ax.grid(axis='y', color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.set_xticks([2,5,10,15,19]); ax.set_xticklabels(['2\nleast walkable','5','10','15','19\nmost walkable'])
ax.set_ylabel('% of adults with no leisure-time activity')
ax.annotate('Middle half of ZIP codes\nat each walkability level', xy=(4, hi[4]), xytext=(5.3, 37.5), fontsize=9.5, color=TXT2, arrowprops=dict(arrowstyle='-', color=TXT2, lw=0.8))
ax.annotate('Median ZIP code', xy=(16, m[16]), xytext=(15.2, 13.0), fontsize=9.5, color=TXT, arrowprops=dict(arrowstyle='-', color=TXT2, lw=0.8))
titles(fig, 'Nationally, more walkable ZIP codes report less inactivity',
       f'Least walkable quarter of ZIP codes: {med[0]:.1f}% inactive. Most walkable quarter: {med[3]:.1f}%.\nThis is the pattern a grant narrative would cite. But about half the strength of this link\ntravels with population density, not walkability (see the next section).')
source(fig, 'Walkability: EPA National Walkability Index (1–20), Smart Location Database v3. Inactivity: CDC PLACES 2025, model-based estimates.\n28,001 ZIP code areas (ZCTAs). Shaded band: 25th–75th percentile.')
fig.savefig(f'{OUT}/1_national_pattern.png'); plt.close(fig)

# ---- Chart 3: every region's slope
rows=[]
for c,z in k.groupby('CELL'):
    w=z.NATWALKIND.values; y=z.LPA.values
    rows.append((c,len(z),((w-w.mean())*(y-y.mean())).sum()/((w-w.mean())**2).sum()))
cs=pd.DataFrame(rows,columns=['c','n','b']); big=cs.n>=100
nat = -0.478; lim = 2.5; clipped=(cs.b.abs()>lim).sum()
rng=np.random.default_rng(3)
fig, ax = plt.subplots(figsize=(9, 5.4)); fig.subplots_adjust(left=0.06, right=0.95, top=0.78, bottom=0.2)
for sel, col, z in [(~big, GREY, 2), (big, BLUE, 3)]:
    x=cs.b[sel].clip(-lim,lim); y=rng.uniform(-1,1,sel.sum())
    ax.scatter(x, y, s=8+cs.n[sel]*0.35, color=col, alpha=0.75 if col==BLUE else 0.55, edgecolor='white', lw=0.6, zorder=z)
ax.axvline(0, color=TXT2, lw=1); ax.axvline(nat, color=ORANGE, lw=2)
ax.text(nat-0.06, 1.42, 'National trend\n−0.48', color=ORANGE, fontsize=10, fontweight='bold', ha='right', va='top')
ax.text(0.06, 1.42, 'No link', color=TXT2, fontsize=10, ha='left', va='top')
ax.text(-2.45, -1.32, '◀ more walkable ZIP codes are less inactive', fontsize=9.5, color=TXT2, va='top')
ax.text(2.45, -1.32, 'more walkable ZIP codes are more inactive ▶', fontsize=9.5, color=TXT2, va='top', ha='right')
ax.set_ylim(-1.6, 1.5); ax.set_xlim(-lim-0.05, lim+0.05); ax.set_yticks([]); ax.spines['left'].set_visible(False)
ax.set_xlabel('Change in % inactive for each walkability point, within the region')
nb=big.sum(); pos=(cs.b[big]>0).sum()
ax.scatter([], [], s=60, color=BLUE, label=f'Large region (100+ ZIP codes, {nb} regions)'); ax.scatter([], [], s=20, color=GREY, label='Smaller region (20–99 ZIP codes)')
ax.legend(loc='upper left', bbox_to_anchor=(0.0, -0.13), ncol=2, frameon=False, fontsize=9.5, labelcolor=TXT2)
titles(fig, 'Inside a region, the national trend falls apart',
       f'Each dot is one region (a 1°×1° map cell, about 70 × 50 miles). Only {(cs.b<=nat).mean():.0%} of regions are as steep as the\nnational trend, and in {pos} of the {nb} large regions the trend runs the other way.')
source(fig, f'441 cells with 20+ ZIP codes (24,205 of 28,001 ZCTAs). Least-squares slope of inactivity on walkability within each cell; dot size = ZIP codes.\nSmall cells give noisy slopes, so read the blue dots most. All regions combined: −0.008 (95% interval −0.085 to +0.071).')
fig.savefig(f'{OUT}/3_inside_regions.png'); plt.close(fig)

# ---- Chart 4: every measure
lab={'BPHIGH':'High blood pressure','OBESITY':'Obesity','DIABETES':'Diabetes','LPA':'Physical inactivity','CASTHMA':'Asthma','MHLTH':'Frequent mental distress'}
r={m: spearmanr(d.NATWALKIND, d[m], nan_policy='omit').correlation for m in lab}
order=sorted(r, key=lambda m: r[m])
fig, ax = plt.subplots(figsize=(9, 4.8)); fig.subplots_adjust(left=0.27, right=0.93, top=0.74, bottom=0.17)
ys=np.arange(len(order))[::-1]
cols=[BLUE if m=='LPA' else (ORANGE if m=='BPHIGH' else GREY) for m in order]
ax.barh(ys, [-r[m] for m in order], color=cols, height=0.62)
for y,m in zip(ys,order):
    ax.text(-r[m]+0.008, y, f'{-r[m]:.2f}', va='center', fontsize=10, color=TXT, fontweight='bold' if m in ('LPA','BPHIGH') else 'normal')
ax.set_yticks(ys); ax.set_yticklabels([lab[m] for m in order], fontsize=10.5, color=TXT)
ax.set_xlim(0, 0.55); ax.set_xticks([0, .1, .2, .3, .4, .5]); ax.grid(axis='x', color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.spines['left'].set_visible(False); ax.tick_params(axis='y', length=0)
ax.set_xlabel('Strength of the link with walkability (0 = no link)')
titles(fig, 'Walkability tracks blood pressure more closely than inactivity',
       'Every measure improves in more walkable ZIP codes, and inactivity is not the strongest association.\nThat pattern is consistent with differences in who lives where and does not by itself identify the mechanism.')
source(fig, 'Spearman rank correlation (sign flipped) of the National Walkability Index with each CDC PLACES 2025 estimate, 28,001 ZCTAs.\nThe PLACES inactivity measure captures leisure-time activity and cannot rule out effects of transportation or other non-leisure walking.')
fig.savefig(f'{OUT}/4_every_measure.png'); plt.close(fig)
print({lab[m]: round(r[m],3) for m in order})
