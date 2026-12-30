"""Price model of the HCN near n.

Fix eps = log 2 / log P' (P' = the next prime after n's largest, so adding P' is free). Every number of
Ramanujan shape near n is c(n) + delta (a change delta_k in each level). Its price is
    beta(w) = eps*(log w - log n) - (log tau(w) - log tau(n)) = sum_k beta_k(delta_k),
    beta_k(d) = eps*(Theta(c_k + d) - Theta(c_k)) - d*log(1 + 1/k)      (convex in d).
A number w' beats w (smaller, at least as many divisors) only if beta(w') < beta(w). So the HCN with price
<= B are exactly the records (by size) among ALL shapes with price <= B: a finite list, found by a depth-first
search over the per-level price tables. Nothing else about primes enters.

This script builds the model at a pair n, n*P', checks it against the exact HCN list, and recomputes Loss, E, F
and A_S from the model alone.
usage: python -I price_model.py N digits [B_in_units_of_log2]
"""
import sys, math, itertools, time
import numpy as np
from collections import defaultdict, Counter
N, X = int(sys.argv[1]), float(sys.argv[2]); B2 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.03
lev = np.load(f'../night4/data/lev{N}.npy').astype(np.int64)
lev = np.pad(lev, ((0, 0), (0, 4)))                            # room for new top levels
npr = int(lev[:, 0].max()) + 64
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
sv = np.ones(lim, bool); sv[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if sv[q]: sv[q*q::q] = False
pr = np.nonzero(sv)[0][:npr]; lp = np.log(pr.astype(float))
Th = np.concatenate([[0.0], np.cumsum(lp)])
K = lev.shape[1]; ell = np.log1p(1.0 / np.arange(1, K + 1))
Cw = Th[lev].sum(axis=1); dg = Cw / math.log(10)
idx = {r.tobytes(): i for i, r in enumerate(lev)}
e1 = np.zeros(K, np.int64); e1[0] = 1
a = int(np.argmin(np.abs(dg - X)))
while (lev[a] + e1).tobytes() not in idx: a += 1
c = lev[a].copy(); r = int(c[0]); eps = math.log(2) / lp[r]; B = B2 * math.log(2)
top = int((c > 0).sum()) + 3                                   # levels that may move (a few new top levels)
D = 12
tab = []                                                       # per level: list of (beta, d, dC, dV) sorted by beta
for k in range(top):
    opts = []
    DD = 400 if k == 0 else D                                    # level 1 moves are cheap near P'
    for d in range(-DD, DD + 1):
        v = c[k] + d
        if v < 0: continue
        dC = Th[v] - Th[c[k]]; dV = d * ell[k]
        opts.append((eps * dC - dV, d, dC, dV))
    opts.sort(); tab.append(opts)
mins = [o[0][0] for o in tab]
rest = np.concatenate([np.cumsum(mins[::-1])[::-1], [0.0]])    # min price of levels k.. top-1
t0 = time.time()
found = []
cur = [0] * top
def dfs(k, beta, dC, dV):
    if k == top:
        found.append((dC, dV, beta, tuple(cur))); return
    for b, d, c_, v_ in tab[k]:
        if beta + b + rest[k + 1] > B: break
        lvl = c[k] + d
        if k > 0 and lvl > c[k - 1] + cur[k - 1]: continue    # Ramanujan shape: levels non-increasing
        if k == 0 and lvl < 1: continue
        cur[k] = d
        dfs(k + 1, beta + b, dC + c_, dV + v_)
    cur[k] = 0
dfs(0, 0.0, 0.0, 0.0)
found.sort()
best = -1e300; model = []
for dC, dV, beta, dl in found:
    if dV > best + 1e-12: model.append((dC, dV, beta, dl))
    best = max(best, dV)
print(f'n at {dg[a]:.1f} digits, P\' = {pr[r]}, eps = {eps:.5f}; price limit {B2} log 2; levels moving: {top}')
print(f'shapes with price <= limit: {len(found)} ({time.time()-t0:.1f}s); model HCN among them: {len(model)}')
# check against the exact list
def absv(dl):
    v = c.copy(); v[:top] += np.array(dl); return v
mset = set(absv(dl).tobytes() for _, _, _, dl in model)
fset = set(absv(dl).tobytes() for _, _, _, dl in found)
lo, hi = min(x[0] for x in model), max(x[0] for x in model)
win = [i for i in range(len(lev)) if Cw[a] + lo <= Cw[i] <= Cw[a] + hi]
true_in = [i for i in win if lev[i].tobytes() in fset]
miss = [i for i in true_in if lev[i].tobytes() not in mset]
extra = [v for v in mset if v not in idx]
print(f'true HCN in the model\'s size range: {len(win)}, of them priced <= limit: {len(true_in)}; '
      f'true HCN the model misses: {len(miss)}; model HCN that are not true HCN: {len(extra)}')
# Loss, E, F, A_S from the model alone
H = set(v for v in mset)
H1 = [np.frombuffer(v, np.int64) for v in H]
L1 = [w for w in H1 if w[0] == r and (w[1:] <= c[1:]).all()]
L2 = [w for w in H1 if w[0] == r + 1 and (w[1:] <= c[1:]).all()]
E = [w for w in L2 if (w - e1).tobytes() not in H]
F = [w for w in L1 if (w + e1).tobytes() not in H]
A = Counter()
for w in H1:
    d = w[1:] - c[1:]
    if w[0] == r and (d <= 1).all() and (d == 1).any(): A[tuple(int(k) + 2 for k in np.nonzero(d == 1)[0])] += 1
levels = sorted({k for t in A for k in t if len(t) <= 3}); bestS = (0, ())
for m in (1, 2, 3):
    for S in itertools.combinations(levels, m):
        if sum(lp[c[k-1]] for k in S) >= lp[r-1]: continue
        bestS = max(bestS, (sum(n for t, n in A.items() if set(t) <= set(S)), S))
mx = lambda ws: max(((w - c)[:top] @ 0 + 0) for w in ws) if ws else None
print(f'from the model: |Loss(n)| {len(L1)}, |Loss(n\')| {len(L2)}, |E| {len(E)}, |F| {len(F)}, best S {bestS[1]}, |A_S| {bestS[0]}')
pmax = max(b for _, _, b, dl in model if absv(dl)[0] in (r, r + 1))
print(f'highest price among model HCN with c_1 = r or r+1: {pmax/math.log(2):.4f} log 2 (limit {B2})')
if extra and '--why' in sys.argv:
    ex = sorted(((Th[np.frombuffer(v, np.int64)].sum() - Cw[a]), v) for v in extra)
    print('extras: size relative to n (log units), price/log2:')
    for dC, v in ex[:6]:
        w = np.frombuffer(v, np.int64); j = np.searchsorted(Cw, Cw[a] + dC) - 1
        beat = lev[j]; bp = (eps * (Th[beat].sum() - Cw[a]) - ((beat - c) * ell).sum())
        print(f'  {dC:+.4f}  price {(eps*dC - ((w-c)*ell).sum())/math.log(2):.4f}; true HCN just below has price {bp/math.log(2):.4f}, '
              f'level changes {dict((k+1, int(x)) for k, x in enumerate(beat - c) if x)}')
