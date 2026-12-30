"""The "swap P' for 2s" pairing. An E element d has d/P' = n with some drops; write t for how many 2s it
drops (t >= 0) and O for the other drops. Partner: the same drops O, but with s extra 2s (2-exponent v + s)
and no P'. Rule A: s = t (needs t >= 1). Rule B: greedy, any s >= 1, first unused. A partner counts if it is HCN
and in A_S for the best admissible S. Run on all HCN pairs n, n*P' in a digit range.
usage: python -I shift2.py N lo hi
"""
import sys, math, itertools
import numpy as np
from collections import defaultdict, Counter
N, LO, HI = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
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
nE = okA = okB = 0; stepsE = stepsA = stepsB = 0; why = Counter()
for a in np.nonzero((dg >= LO) & (dg <= HI))[0]:
    if (lev[a] + e1).tobytes() not in idx: continue
    c = lev[a]; r = int(c[0]); v = int((c >= 1).sum())          # exponent of 2 = number of nonzero levels
    E = [lev[i] for i in by1[r+1] if (lev[i, 1:] <= c[1:]).all() and (lev[i] - e1).tobytes() not in idx]
    if not E: continue
    A = {}
    for i in by1[r]:
        d = lev[i, 1:] - c[1:]
        if (d <= 1).all() and (d == 1).any(): A[lev[i].tobytes()] = tuple(int(k) + 2 for k in np.nonzero(d == 1)[0])
    T = Counter(A.values()); levels = sorted({k for t in T for k in t if len(t) <= 3}); best = (0, ())
    for m in (1, 2, 3):
        for S in itertools.combinations(levels, m):
            if sum(lp[c[k-1]] for k in S) >= lp[r-1]: continue
            best = max(best, (sum(n for t, n in T.items() if set(t) <= set(S)), S))
    S = set(best[1])
    inS = lambda key: key in A and set(A[key]) <= S
    usedB = set(); allA = allB = True
    for d in E:
        nE += 1
        g = d - e1; w = int((g >= 1).sum()); t = v - w           # 2-exponent of d/P' is w
        def partner(sx):
            x = g.copy(); x[w:v + sx] = np.maximum(x[w:v + sx], 1)  # set levels w+1..v+s to 1 (2 only)
            return x.tobytes()
        if t >= 1 and inS(partner(t)): okA += 1
        else: allA = False; why['t=0' if t == 0 else ('not HCN' if partner(t) not in idx else 'not in A_S')] += 1
        got = False
        for sx in range(1, 6):
            p = partner(sx)
            if inS(p) and p not in usedB: usedB.add(p); okB += 1; got = True; break
        allB &= got
    stepsE += 1; stepsA += allA; stepsB += allB
print(f'E elements {nE}: rule s=t pairs {okA}, greedy rule pairs {okB}; steps with E: {stepsE}, fully paired: s=t {stepsA}, greedy {stepsB}')
print('rule s=t failures:', dict(why))
