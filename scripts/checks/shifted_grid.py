# shifted_grid.py -- Python reference for scripts/04_shifted_grid.R.
#
# Moves every region boundary half a degree (north and east), so a city split by a 1 x 1 degree
# line in the main test sits inside one region here, and reruns the falsification test and the
# density check on the new regions. Same rules as 02 and 03: regions keep 20+ usable ZCTAs,
# regions combined with ZCTA counts as weights, 2,000 resamples of whole regions (seed 1).
#
# Run after 02_falsification_test.R, from the capstone folder:
#   python scripts/checks/shifted_grid.py output/walkshare_zcta.csv
# Needs pandas, numpy, scipy.
import sys
import numpy as np, pandas as pd
from scipy.stats import rankdata, spearmanr

u = pd.read_csv(sys.argv[1], dtype={"ZCTA": str})
u = u[u.WALK_NOTR.notna() & u.WS.notna()].copy()


def wsp(x, y, w):
    rx, ry = rankdata(x), rankdata(y)
    mx, my = (w * rx).sum() / w.sum(), (w * ry).sum() / w.sum()
    return (w * (rx - mx) * (ry - my)).sum() / np.sqrt((w * (rx - mx) ** 2).sum() * (w * (ry - my) ** 2).sum())


def partial(x, y, z):
    rx, ry, rz = rankdata(x), rankdata(y), rankdata(z)
    res = lambda v: v - np.polyval(np.polyfit(rz, v, 1), rz)
    return np.corrcoef(res(rx), res(ry))[0, 1]


def run(cells, label):
    u["G"] = cells
    nc = u.G.value_counts()
    k = u[u.G.isin(nc[nc >= 20].index)]
    rows = []
    for c, z in k.groupby("G"):
        zd = z[z.D1B.notna()]
        rows.append(dict(CELL=c, n=len(z), commuters=z.DENOM.sum(),
                         r_ws=spearmanr(z.WALK_NOTR, z.WS).correlation,
                         r_ws_w=wsp(z.WALK_NOTR.values, z.WS.values, z.DENOM.values),
                         r_lpa=spearmanr(z.WALK_NOTR, z.LPA).correlation,
                         r_walk_dens=partial(zd.WALK_NOTR.values, zd.WS.values, zd.D1B.values)))
    R = pd.DataFrame(rows).dropna(subset=["r_ws", "r_ws_w"])
    comb = lambda d, col, w="n": (d[col] * d[w]).sum() / d[w].sum()
    rng = np.random.default_rng(1)
    bt = np.array([[comb(z, "r_ws"), comb(z, "r_ws_w", "commuters"), comb(z.dropna(subset=["r_walk_dens"]), "r_walk_dens")]
                   for z in (R.iloc[rng.integers(0, len(R), len(R))] for _ in range(2000))])
    lo, hi = np.quantile(bt, .025, axis=0), np.quantile(bt, .975, axis=0)
    big = R[R.n >= 100]
    Rd = R.dropna(subset=["r_walk_dens"])
    print(f"\n[{label}] regions: {len(R)}, ZCTAs: {int(R.n.sum())}")
    print(f"  combined r, walk share:            {comb(R, 'r_ws'):+.3f}  95% {lo[0]:+.3f} to {hi[0]:+.3f}")
    print(f"  commuter-weighted:                 {comb(R, 'r_ws_w', 'commuters'):+.3f}  95% {lo[1]:+.3f} to {hi[1]:+.3f}")
    print(f"  inactivity, same ZCTAs:            {comb(R.dropna(subset=['r_lpa']), 'r_lpa'):+.3f}")
    print(f"  density held constant:             {comb(Rd, 'r_walk_dens'):+.3f}  95% {lo[2]:+.3f} to {hi[2]:+.3f}")
    print(f"  regions with 100+ ZCTAs: {len(big)} | positive {int((big.r_ws > 0).sum())} "
          f"(weighted {int((big.r_ws_w > 0).sum())}) | positive with density held {int((big.r_walk_dens > 0).sum())}")
    return R


run(np.floor(u.LAT).astype(int).astype(str) + " " + np.floor(u.LON).astype(int).astype(str), "original grid")
R = run(np.floor(u.LAT + 0.5).astype(int).astype(str) + " " + np.floor(u.LON + 0.5).astype(int).astype(str),
        "grid shifted half a degree")
ny = R[R.CELL.isin(["40 -74", "41 -74"])]
print("\nShifted regions holding New York City (cells 40 -74 / 41 -74):")
print(ny[["CELL", "n", "r_ws"]].to_string(index=False))
