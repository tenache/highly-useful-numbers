"""Show one pure step in detail: E, F and A_S (best admissible S) as level differences from n, with positions.
usage: python -I show_step.py N digits_of_n (any HCN n with n*P' HCN; the nearest such n is taken)
"""
import sys, math, itertools
import numpy as np
from collections import defaultdict, Counter
N, X = int(sys.argv[1]), float(sys.argv[2])
lev = np.load(f'../night4/data/lev{N}.npy').astype(np.int32)
npr = int(lev[:, 0].max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]: s[q*q::q] = False
pr = np.nonzero(s)[0][:npr]; lp = np.log(pr.astype(float))
cl = np.concatenate([[0.0], np.cumsum(np.log10(pr))])
dg = cl[lev].sum(axis=1)
idx = {r.tobytes(): i for i, r in enumerate(lev)}
by1 = defaultdict(list)
for i, r1 in enumerate(lev[:, 0]): by1[int(r1)].append(i)
K = lev.shape[1]; e1 = np.zeros(K, np.int32); e1[0] = 1
a = int(np.argmin(np.abs(dg - X)))
while (lev[a] + e1).tobytes() not in idx: a += 1
b = idx[(lev[a] + e1).tobytes()]
c = lev[a]; r = int(c[0])
fmt = lambda v: ' '.join(f'{k+1}:{int(x):+d}' for k, x in enumerate(v) if x) or '0'
print(f'n at {dg[a]:.2f} digits (HCN #{a}), n\' = n*{pr[r]} is HCN #{b}; c(n) = {list(c[:12])}...')
print('next prime in line at levels 2..8:', [int(pr[c[k]]) for k in range(1, 8)], ' P =', pr[r-1])
L2 = [i for i in by1[r+1] if (lev[i, 1:] <= c[1:]).all()]
L1 = [i for i in by1[r] if (lev[i, 1:] <= c[1:]).all()]
E = [i for i in L2 if (lev[i] - e1).tobytes() not in idx]
F = [i for i in L1 if (lev[i] + e1).tobytes() not in idx]
A = []
for i in by1[r]:
    d = lev[i, 1:] - c[1:]
    if (d <= 1).all() and (d == 1).any(): A.append((i, tuple(int(k) + 2 for k in np.nonzero(d == 1)[0])))
T = Counter(t for _, t in A); levels = sorted({k for t in T for k in t if len(t) <= 3}); best = (0, ())
for m in (1, 2, 3):
    for S in itertools.combinations(levels, m):
        if sum(lp[c[k-1]] for k in S) >= lp[r-1]: continue
        v = sum(n for t, n in T.items() if set(t) <= set(S)); best = max(best, (v, S))
print(f'|Loss(n)| {len(L1)}, |Loss(n\')| {len(L2)}, |E| {len(E)}, |F| {len(F)}, best S {best[1]} with |A_S| {best[0]}')
for i in E: print(f'  E  #{i-a:+5d}  d/P\' - c(n): {fmt(lev[i] - e1 - c)}')
for i in F: print(f'  F  #{i-a:+5d}  g - c(n): {fmt(lev[i] - c)}')
for i, t in A:
    if set(t) <= set(best[1]): print(f'  A  #{i-a:+5d}  a - c(n): {fmt(lev[i] - c)}')
