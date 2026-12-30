"""Lemma W check (rigorous count of HCN in one SHCN window from its budget B).
In window i (critical eps, N = N_i), every HCN A in [N_i, N_{i+1}] has
  ben(A) = sum over moved primes p at level k of |eps log p - log(1+1/k)|  <=  B_i,
so level k can move by at most J_k^+ primes up / J_k^- down, where J is the largest j whose exact cost (real primes)
is <= B_i. d(A)/d(N) = 2^e2 3^e3 5^e5 ... with log ratio in (0, log 2], so e2 is fixed by the others and
  #HCN in window <= prod over odd primes l of (1 + sum_k |v_l((k+1)/k)| (J_k^+ + J_k^-)).
Also: how many windows hold HCN with a given c_1 (so that Loss(n) <= that many windows' worth).
usage: python -I window_bound.py"""
import math
import numpy as np
lev = np.load('../night4/data/lev96000.npy').astype(np.int32)
npr = int(lev[:, 0].max()) + 64
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
sv = np.ones(lim, bool); sv[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if sv[q]: sv[q*q::q] = False
pr = np.nonzero(sv)[0][:npr]; lp = np.log(pr.astype(float))
Th = np.concatenate([[0.0], np.cumsum(lp)])
K = lev.shape[1]; ell = np.log1p(1.0 / np.arange(1, K + 1))
LA = np.zeros(len(lev)); LD = np.zeros(len(lev))
for s in range(0, len(lev), 500000):
    L = lev[s:s+500000]; LA[s:s+500000] = Th[L].sum(axis=1); LD[s:s+500000] = (L * ell).sum(axis=1)
OP = [3, 5, 7, 11, 13, 17, 19, 23, 29]
def v(p, m):
    e = 0
    while m % p == 0: m //= p; e += 1
    return e
V = np.array([[abs(v(p, k + 1) - v(p, k)) for p in OP] for k in range(1, K + 1)])
lo = 962 * math.log(10); HI = LA[-1]
def shcn(eps):
    c = np.searchsorted(pr, (1 + 1 / np.arange(1, K + 1)) ** (1 / eps), side='right')
    return c, Th[c].sum(), (c * ell).sum()
e_hi = ell[0] / math.log(lo / 1.05); e_lo = ell[0] / math.log(HI)
crit = []
for k in range(K):
    a = ell[k] / e_hi; b = ell[k] / e_lo
    for i in np.nonzero((lp >= a) & (lp <= b))[0]: crit.append((ell[k] / lp[i], k))
crit.sort(reverse=True)
rows = []; win_of = np.full(len(lev), -1, np.int64)
for wi, (e, k) in enumerate(crit):
    cA, la, ld = shcn(e * (1 + 1e-12)); cB, lb, _ = shcn(e * (1 - 1e-12))
    if la < lo or lb > HI: continue
    i0, i1 = np.searchsorted(LA, la - 1e-9), np.searchsorted(LA, lb + 1e-9)
    if i1 - i0 < 2: continue
    win_of[i0:i1] = wi
    B = (e * (LA[i0:i1] - la) - (LD[i0:i1] - ld)).max()
    J = np.zeros((K, 2), np.int64)
    for kk in range(K):
        c = cA[kk]
        up = np.cumsum(e * lp[c:c + 400] - ell[kk]); J[kk, 0] = int(np.searchsorted(up, B * (1 + 1e-9), side='right'))
        if c > 0:
            dn = np.cumsum(ell[kk] - e * lp[max(c - 400, 0):c][::-1]); J[kk, 1] = int(np.searchsorted(dn, B * (1 + 1e-9), side='right'))
    dc = lev[i0:i1].astype(np.int64) - cA[None, :]
    ok = bool(((dc <= J[:, 0][None, :]) & (-dc <= J[:, 1][None, :])).all())
    bound = float(np.prod(1 + V.T @ J.sum(axis=1)))
    xk2 = 1.5 ** (1 / e)
    rows.append((la / math.log(10), i1 - i0, bound, ok, B, J[1, 0] + J[1, 1], J[3, 0] + J[3, 1], int((J.sum(axis=1) > 0).sum())))
r = np.array(rows, float)
print('windows', len(r), ' every HCN inside its level box:', bool(r[:, 3].all()))
bands = np.geomspace(962, 96001, 7)
print('band digits      HCN/window med   bound med    bound/HCN med (min)   J2 med  J4 med  levels that can move (med)')
for lo_, hi_ in zip(bands[:-1], bands[1:]):
    m = (r[:, 0] >= lo_) & (r[:, 0] < hi_)
    q = r[m, 2] / r[m, 1]
    print(f'{lo_:7.0f}-{hi_:<7.0f} {np.median(r[m,1]):10.0f} {np.median(r[m,2]):12.0f} {np.median(q):12.1f} ({q.min():.1f}) {np.median(r[m,5]):8.0f} {np.median(r[m,6]):7.0f} {np.median(r[m,7]):7.0f}')
# spread of c_1 over windows
c1 = lev[:, 0]; m = win_of >= 0
import collections
spread = collections.defaultdict(set)
for a, w in zip(c1[m], win_of[m]): spread[int(a)].add(int(w))
sp = np.array([len(s) for s in spread.values()])
print('windows holding HCN with the same top prime: median', np.median(sp), ' max', sp.max(), ' share with 1:', round(float(np.mean(sp == 1)), 3), ' share <= 2:', round(float(np.mean(sp <= 2)), 3))
np.savetxt('window_bound.tsv', r, fmt='%.3f\t%d\t%.0f\t%d\t%.6g\t%d\t%d\t%d', header='digits\tnhcn\tbound\tinside\tB\tJ2\tJ4\tnlevels', comments='')
