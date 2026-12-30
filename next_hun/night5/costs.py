"""Move costs at a pair n, n*P', with eps = log 2 / log P' (so adding P' costs 0).
A move at level k: lead (+1, prime q = p_{c_k+1}) costs eps*log q - log(1+1/k); drop (-1, prime p_{c_k}) costs
log(1+1/k) - eps*log p. Every vector w near n has cost(w) = sum of its moves = (eps log w - log tau(w))
- (eps log n - log tau(n)). Prints the costs of Loss(n'), E, F and A_S elements, in units of log 2.
usage: python -I costs.py N digits
"""
import sys, math, itertools
import numpy as np
from collections import defaultdict, Counter
N, X = int(sys.argv[1]), float(sys.argv[2])
lev = np.load(f'../night4/data/lev{N}.npy').astype(np.int64)
npr = int(lev[:, 0].max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
sv = np.ones(lim, bool); sv[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if sv[q]: sv[q*q::q] = False
pr = np.nonzero(sv)[0][:npr]; lp = np.log(pr.astype(float))
Th = np.concatenate([[0.0], np.cumsum(lp)])
K = lev.shape[1]; ell = np.log1p(1.0 / np.arange(1, K + 1))
dg = Th[lev].sum(axis=1) / math.log(10)
idx = {r.tobytes(): i for i, r in enumerate(lev)}
by1 = defaultdict(list)
for i, r1 in enumerate(lev[:, 0]): by1[int(r1)].append(i)
e1 = np.zeros(K, np.int64); e1[0] = 1
a = int(np.argmin(np.abs(dg - X)))
while (lev[a] + e1).tobytes() not in idx: a += 1
c = lev[a]; r = int(c[0]); eps = math.log(2) / lp[r]
cost = lambda w: (eps * (Th[w].sum() - Th[c].sum()) - ((w - c) * ell).sum()) / math.log(2)
L2 = [lev[i] for i in by1[r+1] if (lev[i, 1:] <= c[1:]).all()]
E = [w for w in L2 if (w - e1).tobytes() not in idx]
A = []
for i in by1[r]:
    d = lev[i, 1:] - c[1:]
    if (d <= 1).all() and (d == 1).any(): A.append((lev[i], tuple(int(k) + 2 for k in np.nonzero(d == 1)[0])))
T = Counter(t for _, t in A); levels = sorted({k for t in T for k in t if len(t) <= 3}); best = (0, ())
for m in (1, 2, 3):
    for S in itertools.combinations(levels, m):
        if sum(lp[c[k-1]] for k in S) >= lp[r-1]: continue
        best = max(best, (sum(n for t, n in T.items() if set(t) <= set(S)), S))
AS = [w for w, t in A if set(t) <= set(best[1])]
q = lambda v: np.round(np.quantile(v, [0, .5, 1]), 4) if len(v) else None
print(f'n at {dg[a]:.1f} digits; |Loss(n\')| {len(L2)}, |E| {len(E)}, |A_S| {len(AS)} (S = {best[1]})')
print('cost of n\' itself:', round(cost(c + e1), 6))
print('Loss(n\') minus E, costs min/median/max:', q([cost(w) for w in L2 if (w - e1).tobytes() in idx]))
print('E costs:', q([cost(w) for w in E]))
print('A_S costs:', q([cost(w) for w in AS]))
print('one-move costs at levels 2..8 (lead / drop):', [(k, round((eps*lp[c[k-1]] - ell[k-1])/math.log(2), 4), round((ell[k-1] - eps*lp[c[k-1]-1])/math.log(2), 4)) for k in range(2, 9)])
