"""Pure steps n -> n' = n*P' between consecutive h-records: list the elements of E(n') (HCN d | n', P' | d,
d/P' not HCN) as level differences from n, with A_S and F counts. Data: night4/data/lev<N>.npy, h<N>.npy.
usage: python -I e_elements.py N lo_digits
"""
import sys, math
import numpy as np
from collections import defaultdict
N, LO = int(sys.argv[1]), float(sys.argv[2])
lev = np.load(f'../night4/data/lev{N}.npy').astype(np.int32)
h = np.load(f'../night4/data/h{N}.npy')
npr = int(lev[:, 0].max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]: s[q*q::q] = False
pr = np.nonzero(s)[0][:npr]
cl = np.concatenate([[0.0], np.cumsum(np.log10(pr))])
dg = cl[lev].sum(axis=1)
hcn = set(map(lambda r: r.tobytes(), lev))
by1 = defaultdict(list)
for i, r1 in enumerate(lev[:, 0]): by1[int(r1)].append(i)
rec = np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]
e1 = np.zeros(lev.shape[1], np.int32); e1[0] = 1
nE = 0; steps = 0
for a, b in zip(rec[:-1], rec[1:]):
    if dg[a] < LO or not np.array_equal(lev[b], lev[a] + e1): continue
    steps += 1
    c = lev[a]; r = int(c[0])
    L2 = [i for i in by1[r+1] if (lev[i, 1:] <= c[1:]).all()]
    E = [i for i in L2 if (lev[i] - e1).tobytes() not in hcn]
    L1 = [i for i in by1[r] if (lev[i, 1:] <= c[1:]).all()]
    F = [i for i in L1 if (lev[i] + e1).tobytes() not in hcn]
    if not E: continue
    nE += len(E)
    ks = lambda v: ' '.join(f'{k+1}:{int(x):+d}' for k, x in enumerate(v) if x)
    print(f'{dg[a]:9.1f} r={r} |L|={len(L1)}->{len(L2)} |E|={len(E)} |F|={len(F)}  c(n)[2..6]={list(c[1:6])}')
    for i in E: print(f'     E: idx {i-a:+6d} (rel. to n)  d/P\' levels - c(n): {ks(lev[i]-e1-c)}')
    for i in F: print(f'     F: idx {i-a:+6d}  g levels - c(n): {ks(lev[i]-c)}')
print(f'pure steps {steps}, E elements {nE}')
