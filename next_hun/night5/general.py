"""Does the counting step need the record property? For every pair of HCN n, n' = n*P' (c(n') = c(n) + e_1),
records or not, compute dL = |Loss(n')| - |Loss(n)| and the best admissible A_S: S = at most 3 levels >= 2,
product of the next-in-line primes p_{c_k+1} (k in S) below P = p_r; A_S = HCN with c_1 = r whose levels are
<= c(n) except exactly +1 on a nonempty T subset of S.
usage: python -I general.py N lo_digits hi_digits
"""
import sys, math, itertools
import numpy as np
from collections import defaultdict, Counter
N, LO, HI = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
lev = np.load(f'../night4/data/lev{N}.npy').astype(np.int32)
h = np.load(f'../night4/data/h{N}.npy')
npr = int(lev[:, 0].max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]: s[q*q::q] = False
pr = np.nonzero(s)[0][:npr]
lp = np.log(pr.astype(float))
cl = np.concatenate([[0.0], np.cumsum(np.log10(pr))])
dg = cl[lev].sum(axis=1)
idx = {r.tobytes(): i for i, r in enumerate(lev)}
by1 = defaultdict(list)
for i, r1 in enumerate(lev[:, 0]): by1[int(r1)].append(i)
isrec = np.zeros(len(lev), bool)
isrec[np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]] = True
K = lev.shape[1]; e1 = np.zeros(K, np.int32); e1[0] = 1
res = {True: [], False: []}
sel = np.nonzero((dg >= LO) & (dg <= HI))[0]
for a in sel:
    j = idx.get((lev[a] + e1).tobytes())
    if j is None: continue
    c = lev[a]; r = int(c[0])
    L2 = sum(1 for i in by1[r+1] if (lev[i, 1:] <= c[1:]).all())
    L1 = sum(1 for i in by1[r] if (lev[i, 1:] <= c[1:]).all())
    dL = L2 - L1
    Ecount = sum(1 for i in by1[r+1] if (lev[i, 1:] <= c[1:]).all() and (lev[i] - e1).tobytes() not in idx)
    T = Counter()
    for i in by1[r]:
        d = lev[i, 1:] - c[1:]
        if (d <= 1).all() and (d == 1).any(): T[tuple(int(k) + 2 for k in np.nonzero(d == 1)[0])] += 1
    levels = sorted({k for t in T for k in t if len(t) <= 3})
    best = 0
    for m in (1, 2, 3):
        for S in itertools.combinations(levels, m):
            if sum(lp[c[k-1]] for k in S) >= lp[r-1]: continue      # p_{c_k+1} is pr[c_k] (0-based)
            Ss = set(S); v = sum(n for t, n in T.items() if set(t) <= Ss)
            best = max(best, v)
    res[bool(isrec[a] and isrec[j])].append((dg[a], dL, best, Ecount))
for k, v in res.items():
    v = np.array(v)
    if not len(v): continue
    g = v[v[:, 1] > 0]
    print(f'{"records" if k else "other HCN pairs"}: pairs {len(v)}, dL > 0 on {len(g)}, '
          f'dL > best A_S on {int((g[:, 1] > g[:, 2]).sum())}, min (A_S - dL) {int((g[:, 2] - g[:, 1]).min()) if len(g) else None}; '
          f'E > 0 on {int((v[:, 3] > 0).sum())}, E > best A_S on {int((v[:, 3] > v[:, 2]).sum())}, min (A_S - E) where E > 0: {int((v[v[:, 3] > 0][:, 2] - v[v[:, 3] > 0][:, 3]).min())}')
