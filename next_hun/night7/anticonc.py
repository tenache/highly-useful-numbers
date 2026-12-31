"""Anti-concentration test for step (B). n's cells: level-3 class of n with level 2 <= v_2, and the class below
with level 2 in {v_2 - 1, v_2} (the pinning in section 4 of LEMMA_B.md: under small prime gaps only these can divide n).
For every 5th h-record past 5,200 digits and the 20 tightest, over the 10 window lengths before the window:
the share of HCN outside n's cells, the share of misses, and the share of misses that lie outside the cells.
usage: python -I anticonc.py"""
import math
import numpy as np
lev = np.load('../night4/data/lev96000.npy', mmap_mode='r'); hm = np.load('../night4/data/h96000.npy')
dg = np.load('dig96000.npy'); L = np.asarray(lev).astype(np.int64); lnn = dg * math.log(10)
R = np.load('bexact.npy'); d, G, X, K, M, Dw, Me = R.T
rec = np.nonzero(hm > np.concatenate([[-1], np.maximum.accumulate(hm)[:-1]]))[0]; rec = rec[dg[rec] > 961]
sel = np.nonzero(d > 5200)[0]; ratio = Me[sel] / Dw[sel]
pick = np.union1d(sel[::5], sel[np.argsort(ratio)[:20]])
out = []
for t in pick:
    i = rec[t]; v = L[i]
    a = int(np.searchsorted(lnn, lnn[i] - X[t], 'left')); b = int(np.searchsorted(lnn, lnn[i] - 11 * X[t], 'left'))
    E = L[b:a]; c3 = E[:, 2] - v[2]
    cell = ((c3 == 0) & (E[:, 1] <= v[1])) | ((c3 == -1) & (E[:, 1] >= v[1] - 1) & (E[:, 1] <= v[1]))
    miss = ~(E <= v).all(axis=1)
    out.append((d[t], 1 - cell.mean(), miss.mean(), (miss & ~cell).sum() / max(miss.sum(), 1), Me[t] / Dw[t]))
O = np.array(out)
for lo, hi in [(5200, 22000), (22000, 50000), (50000, 96001)]:
    m = (O[:, 0] > lo) & (O[:, 0] <= hi)
    q = lambda c: ' / '.join(f'{v:.2f}' for v in (O[m, c].min(), np.quantile(O[m, c], .01), np.median(O[m, c])))
    print(f"{lo}-{hi} ({m.sum()} records): outside n's cells {q(1)} | misses {q(2)} | "
          f"share of misses outside the cells {q(3)}   (min / 1% / median)")
w = O[np.argsort(O[:, 4])[:6]]
print('tightest:', '; '.join(f'{r[0]:.0f}: outside {r[1]:.2f}, misses {r[2]:.2f}, ratio {r[4]:.2f}' for r in w))
