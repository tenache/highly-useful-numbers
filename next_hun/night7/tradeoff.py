"""Where the two sides of step (B) come from, at h-records past 5,200 digits.
Window = HCN in [n e^-X, n] (bexact.py). A window HCN with level 1 above n's cannot divide n.
Early misses (before the window) are split by the first level where they exceed n (1, 2, 3, 4-9, 10+).
usage: python -I tradeoff.py [NWORST]"""
import math, sys
import numpy as np
lev = np.load('../night4/data/lev96000.npy', mmap_mode='r'); hm = np.load('../night4/data/h96000.npy')
dg = np.load('dig96000.npy'); L = np.asarray(lev).astype(np.int64)
lnn = dg * math.log(10); R = np.load('bexact.npy')
rec = np.nonzero(hm > np.concatenate([[-1], np.maximum.accumulate(hm)[:-1]]))[0]; rec = rec[dg[rec] > 961]
d, G, X, K, M, Dw, Me = R.T
sel = np.nonzero(d > 5200)[0]
up1 = []; 
for t in sel:
    i = rec[t]; a = int(np.searchsorted(lnn, lnn[i] - X[t], 'left'))
    up1.append((L[a:i + 1, 0] > L[i, 0]).mean())
up1 = np.array(up1); dwk = Dw[sel] / K[sel]
print(f'records past 5,200 digits: {len(sel)}')
print(f'share of window HCN above n at level 1: median {np.median(up1):.2f}, 10% {np.quantile(up1,.1):.2f}, 90% {np.quantile(up1,.9):.2f}')
print(f'share of window HCN dividing n:         median {np.median(dwk):.2f}; correlation with the level-1 share {np.corrcoef(up1, dwk)[0,1]:.2f}')
nw = int(sys.argv[1]) if len(sys.argv) > 1 else 8
ratio = Me[sel] / Dw[sel]; worst = sel[np.argsort(ratio)[:nw]]
print('worst records: digits, early misses / window divisors, early misses by first exceeding level [1, 2, 3, 4-9, 10+], median lookback (log units) per class')
for t in worst:
    i = rec[t]; a = int(np.searchsorted(lnn, lnn[i] - X[t], 'left'))
    E = L[:a]; ex = E > L[i]; miss = ex.any(axis=1)
    first = np.argmax(ex[miss], axis=1) + 1
    cls = np.select([first == 1, first == 2, first == 3, first <= 9], [0, 1, 2, 3], 4)
    back = (lnn[i] - lnn[:a][miss])
    cnt = np.bincount(cls, minlength=5)
    med = [np.median(back[cls == c]) if cnt[c] else float('nan') for c in range(5)]
    print(f'  {d[t]:8.0f}  {ratio[t - sel[0]] if False else Me[t]/Dw[t]:5.2f}  {cnt.tolist()}  ' + ' '.join(f'{v:7.0f}' for v in med))
