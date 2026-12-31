"""Family-level matching. Each lost family u (active at r, u <= v) must be sent to a shell family w
(w <= v + 1_S, w not <= v, run starting before r) with w >= u; shell family w can take at most
|run(w) below r| lost families. Max-flow decides whether every lost family is placed (Hall's condition).
Also the simplest rule, 'project to one more square than v': w = u with level 2 set to v_2 + 1.
S: swap sets as in lift.py (with and without level 2), best of the two.
usage: python -I fam_match.py"""
import math
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow
lev = np.load('../night4/data/lev96000.npy')
h = np.load('../night4/data/h96000.npy')
inv = np.load('prof_inv.npy'); lh = np.load('prof_lohi.npy'); dig = np.load('dig96000.npy')
lo, hi, cnt, first = lh.T
rep = np.full(len(lo), -1); rep[inv[::-1]] = np.arange(len(inv))[::-1]
Pm = lev[rep, 1:].astype(np.int32)
key = {Pm[i].tobytes(): i for i in range(len(Pm))}
npr = int(lev[:, 0].max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]: s[q*q::q] = False
pr = np.nonzero(s)[0][:npr]
rec = np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]
rec = rec[dig[rec] > 962]
def swap_sets(c):
    r = int(c[0]); Pr = int(pr[r - 1]); items = []
    for k in range(2, len(c) + 1):
        if int(c[k - 2]) > int(c[k - 1]): items.append((int(pr[int(c[k - 1])]), k))
    items.sort(); out = []
    for with2 in (True, False):
        S, prod = [], 1
        if with2:
            q2 = [q for q, k in items if k == 2]
            if not q2: continue
            S, prod = [2], q2[0]
        for q, k in items:
            if k == 2: continue
            if prod * q < Pr: S.append(k); prod *= q
        out.append(S)
    return out
res = []
for i in rec:
    c = lev[i].astype(np.int32); r = int(c[0]); v = c[1:]
    act = np.nonzero((lo <= r) & (hi >= r))[0]
    lossf = act[(Pm[act] <= v).all(axis=1)]
    L = len(lossf)
    best = (-1, 0, 0, None)
    for S in swap_sets(c):
        up = v.copy()
        for k in S: up[k - 2] += 1
        cand = np.nonzero((lo <= r - 1))[0]
        cand = cand[(Pm[cand] <= up).all(axis=1) & ~(Pm[cand] <= v).all(axis=1)]
        capw = np.minimum(hi[cand], r - 1) - lo[cand] + 1
        box = int(capw.sum())
        # projection rule
        proj = 0; load = {}
        if 2 in S:
            for u in lossf:
                w = Pm[u].copy(); w[0] = v[0] + 1
                t = key.get(w.tobytes())
                if t is not None and lo[t] <= r - 1: load[t] = load.get(t, 0) + 1
            proj = sum(min(n_, int(min(hi[t], r - 1) - lo[t] + 1)) for t, n_ in load.items())
        # max flow with w >= u: nodes 0 = source, 1..L lost, L+1..L+W shell, L+W+1 = sink
        W = len(cand); flow = 0
        if L and W:
            A = Pm[cand]; rows, cols, caps = [], [], []
            for a_, u in enumerate(lossf):
                rows.append(0); cols.append(1 + a_); caps.append(1)
                for j in np.nonzero((A >= Pm[u]).all(axis=1))[0]:
                    rows.append(1 + a_); cols.append(1 + L + j); caps.append(1)
            for j in range(W):
                rows.append(1 + L + j); cols.append(1 + L + W); caps.append(int(min(capw[j], L)))
            n_ = L + W + 2
            M = csr_matrix((np.array(caps, np.int32), (np.array(rows), np.array(cols))), shape=(n_, n_))
            flow = int(maximum_flow(M, 0, n_ - 1).flow_value)
        if (flow, proj) > best[:2]: best = (flow, proj, box, S)
    res.append((dig[i], L, best[0], best[1], best[2], int(r - lo[inv[i]])))
R = np.array(res)
print(f'{len(R)} h-records 962-96,000 digits')
for a, b in ((962, 5200), (5200, 22000), (22000, 50000), (50000, 96001)):
    m = (R[:, 0] >= a) & (R[:, 0] < b)
    allm = np.mean(R[m, 2] == R[m, 1]); allp = np.mean(R[m, 3] == R[m, 1])
    print(f'  {a:>6}-{b:<6} {m.sum():6d} records: every lost family placed above itself (flow) {allm*100:6.2f}%;'
          f' projection rule places all {allp*100:6.2f}%; Box >= Loss {np.mean(R[m,4]>=R[m,1])*100:6.2f}%')
bad = R[R[:, 2] < R[:, 1]]
print('records where the flow fails (digits, Loss, placed, Box, own age):', [tuple(int(x) if j else round(x,1) for j, x in enumerate(b_)) for b_ in bad[:20]])
print('number:', len(bad), ' past 5,200 digits:', int((bad[:, 0] > 5200).sum()))
np.save('fam_match.npy', R)
