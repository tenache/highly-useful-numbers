"""Record-curve view. For every HCN w: C = log w, V = log tau(w) (levels: C = sum_k Theta(c_k),
V = sum_k c_k log(1+1/k)). M(x-) = V of the last HCN with C < x. For an E element d = g*P' (g = (r, u) not HCN):
x = C(g), s(g) = V(g) - M(x-) <= 0, and the window growth G(x) = M((x+L)-) - M(x-) - log 2 with L = log P'.
E needs G(x) < s(g) <= 0. Prints distributions per pair n, n*P' (all HCN pairs in a digit range).
usage: python -I curve.py N lo hi
"""
import sys, math, itertools
import numpy as np
from collections import defaultdict, Counter
N, LO, HI = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
lev = np.load(f'../night4/data/lev{N}.npy').astype(np.int64)
npr = int(lev[:, 0].max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
sv = np.ones(lim, bool); sv[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if sv[q]: sv[q*q::q] = False
pr = np.nonzero(sv)[0][:npr]; lp = np.log(pr.astype(float))
Th = np.concatenate([[0.0], np.cumsum(lp)])
K = lev.shape[1]; ell = np.log1p(1.0 / np.arange(1, K + 1))
Cw = Th[lev].sum(axis=1); Vw = (lev * ell).sum(axis=1)
dg = Cw / math.log(10)
assert (np.diff(Cw) > 0).all() and (np.diff(Vw) > 0).all()
idx = {r.tobytes(): i for i, r in enumerate(lev)}
by1 = defaultdict(list)
for i, r1 in enumerate(lev[:, 0]): by1[int(r1)].append(i)
e1 = np.zeros(K, np.int64); e1[0] = 1
Mm = lambda x: Vw[np.searchsorted(Cw, x, 'left') - 1]       # M(x-)
out = []
for a in np.nonzero((dg >= LO) & (dg <= HI))[0]:
    if (lev[a] + e1).tobytes() not in idx: continue
    c = lev[a]; r = int(c[0]); L = lp[r]
    for i in by1[r+1]:
        if not (lev[i, 1:] <= c[1:]).all(): continue
        g = lev[i] - e1
        if g.tobytes() in idx: continue
        x = Th[g].sum(); Vg = (g * ell).sum()
        s = Vg - Mm(x); G = Mm(x + L) - Mm(x) - math.log(2)
        nwin = np.searchsorted(Cw, x + L, 'left') - np.searchsorted(Cw, x, 'left')
        jP = np.searchsorted(Cw, x, 'left') - 1                  # H-(g)
        out.append((dg[a], (x - Cw[a]) / L, s, G, nwin, int(lev[jP, 0]) - r))
o = np.array(out)
print(f'E elements {len(o)}')
print('x - log n, in units of log P\': quantiles', np.round(np.quantile(o[:, 1], [0, .1, .5, .9, 1]), 3))
print('s(g) quantiles', np.round(np.quantile(o[:, 2], [0, .1, .5, .9, 1]), 4))
print('G(x) quantiles', np.round(np.quantile(o[:, 3], [0, .1, .5, .9, 1]), 4), ' G < s always:', bool((o[:, 3] < o[:, 2]).all()))
print('HCN in the window [x, x+L): quantiles', np.quantile(o[:, 4], [0, .1, .5, .9, 1]))
print('c_1(H-(g)) - r (Lemma T says >= 1):', Counter(o[:, 5].astype(int)).most_common(6))
