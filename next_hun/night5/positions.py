"""Where do E, F and A_all elements sit, relative to n and n' (HCN index)? Pure steps with dL > 0.
usage: python -I positions.py N lo_digits
"""
import sys, math
import numpy as np
from collections import defaultdict, Counter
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
hcn = set(r.tobytes() for r in lev)
by1 = defaultdict(list)
for i, r1 in enumerate(lev[:, 0]): by1[int(r1)].append(i)
rec = np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]
e1 = np.zeros(lev.shape[1], np.int32); e1[0] = 1
pos = lambda i, a, b: 'before n' if i < a else ('n' if i == a else ('between' if i < b else ('n\'' if i == b else 'after n\'')))
cE, cF, cA = Counter(), Counter(), Counter(); lead = Counter(); tot = 0
for a, b in zip(rec[:-1], rec[1:]):
    if dg[a] < LO or not np.array_equal(lev[b], lev[a] + e1): continue
    c = lev[a]; r = int(c[0])
    L2 = [i for i in by1[r+1] if (lev[i, 1:] <= c[1:]).all()]
    L1 = [i for i in by1[r] if (lev[i, 1:] <= c[1:]).all()]
    if len(L2) <= len(L1): continue
    tot += 1
    for i in L2:
        if (lev[i] - e1).tobytes() not in hcn: cE[pos(i, a, b)] += 1
    for i in L1:
        if (lev[i] + e1).tobytes() not in hcn: cF[pos(i, a, b)] += 1
    for i in by1[r]:
        d = lev[i, 1:] - c[1:]
        if (d <= 1).all() and (d == 1).any():
            cA[pos(i, a, b)] += 1
            lead[tuple(k + 2 for k in np.nonzero(d == 1)[0])[:3]] += 1
print('steps with dL > 0:', tot)
print('E:', dict(cE)); print('F:', dict(cF)); print('A_all:', dict(cA))
print('A_all lead levels (most common):', lead.most_common(12))
