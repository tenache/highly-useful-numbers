"""Does every new loss fit under its own payer? For each E element d, g = d/P' (levels (r, u)); edges to the A_S
elements a with u <= u(a) componentwise (g divides a). Maximum bipartite matching: is every E element matched?
Run on all HCN pairs n, n*P' in a digit range, best admissible S.
usage: python -I fits.py N lo hi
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
def match(adj, nr):
    m = {}
    def aug(u, seen):
        for w in adj[u]:
            if w in seen: continue
            seen.add(w)
            if w not in m or aug(m[w], seen): m[w] = u; return True
        return False
    return sum(aug(u, set()) for u in range(nr))
nE = nM = steps = full = 0; iso = 0; short = []
for a in np.nonzero((dg >= LO) & (dg <= HI))[0]:
    if (lev[a] + e1).tobytes() not in idx: continue
    c = lev[a]; r = int(c[0])
    E = [lev[i] - e1 for i in by1[r+1] if (lev[i, 1:] <= c[1:]).all() and (lev[i] - e1).tobytes() not in idx]
    if not E: continue
    A = []
    for i in by1[r]:
        d = lev[i, 1:] - c[1:]
        if (d <= 1).all() and (d == 1).any(): A.append((lev[i], tuple(int(k) + 2 for k in np.nonzero(d == 1)[0])))
    T = Counter(t for _, t in A); levels = sorted({k for t in T for k in t if len(t) <= 3}); best = (0, ())
    for m_ in (1, 2, 3):
        for S in itertools.combinations(levels, m_):
            if sum(lp[c[k-1]] for k in S) >= lp[r-1]: continue
            best = max(best, (sum(n for t, n in T.items() if set(t) <= set(S)), S))
    AS = [x for x, t in A if set(t) <= set(best[1])]
    adj = [[j for j, x in enumerate(AS) if (g[1:] <= x[1:]).all()] for g in E]
    iso += sum(1 for l in adj if not l)
    k = match(adj, len(E)); nE += len(E); nM += k; steps += 1; full += k == len(E)
    if k < len(E) and len(short) < 5: short.append((round(float(dg[a]), 1), len(E), k, len(AS)))
print(f'steps with E: {steps}, every E matched: {full}; E elements {nE}, matched {nM}, with no payer above them {iso}')
print('examples of unmatched (digits, |E|, matched, |A_S|):', short)
