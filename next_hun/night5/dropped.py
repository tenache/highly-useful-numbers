"""Lemma T says: if d is in E(n'), some HCN below d/P' < n already contains P'. So E needs P' to have been
used earlier and then dropped. Check that, and count the HCN since P' was last used (with largest prime P and a
lead over n at one level, the A_all kind) against |E| - |F|.
usage: python -I dropped.py N lo_digits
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
hcn = set(r.tobytes() for r in lev)
by1 = defaultdict(list)
for i, r1 in enumerate(lev[:, 0]): by1[int(r1)].append(i)
rec = np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]
e1 = np.zeros(lev.shape[1], np.int32); e1[0] = 1
cm = np.maximum.accumulate(lev[:, 0])
viol = 0; nE = 0; withdrop = 0; ok = 0; grow = 0; worst = 10**9
for a, b in zip(rec[:-1], rec[1:]):
    if dg[a] < LO or not np.array_equal(lev[b], lev[a] + e1): continue
    c = lev[a]; r = int(c[0])
    L2 = [i for i in by1[r+1] if (lev[i, 1:] <= c[1:]).all()]
    L1 = [i for i in by1[r] if (lev[i, 1:] <= c[1:]).all()]
    E = [i for i in L2 if (lev[i] - e1).tobytes() not in hcn]
    dropped = a > 0 and cm[a-1] >= r + 1
    withdrop += dropped
    if E:
        nE += 1
        if not dropped: viol += 1
    dL = len(L2) - len(L1)
    if dL > 0:
        grow += 1
        y = max(i for i in range(a) if lev[i, 0] >= r + 1)        # last HCN before n that used P'
        pay = 0
        for i in range(y + 1, a):
            d = lev[i, 1:] - c[1:]
            if lev[i, 0] == r and (d <= 1).all() and (d == 1).any(): pay += 1
        ok += pay >= dL; worst = min(worst, pay - dL)
print(f'pure steps with E nonempty: {nE}; of those without an earlier HCN using P\': {viol}')
print(f'pure steps where P\' had been used and dropped before n: {withdrop}')
print(f'steps with dL > 0: {grow}; paid by A-type HCN since P\' was last used: {ok}; min (pay - dL): {worst}')
