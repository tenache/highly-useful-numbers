"""Lemma W, joint form: #HCN in an SHCN window <= #distinct divisor ratios d(A)/d(N) reachable by level moves of
TOTAL exact cost <= B (B = the window's largest benefit), with log ratio in (0, log 2].
The odd part (e3, e5, ..., e29) of the ratio fixes e2, so we count odd parts. Exact DP over levels 2..K (numpy, keys
packed in int64), then level 1 (factor 2 per prime) closes e2. Partition constraints ignored (only overcounts).
usage: python -I window_dp.py STEP  (every STEP-th window from 962 to 96,000 digits)"""
import sys, math
import numpy as np
STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 100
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
P_ALL = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
def v(p, m):
    e = 0
    while m % p == 0: m //= p; e += 1
    return e
VV = np.array([[v(p, k + 1) - v(p, k) for p in P_ALL] for k in range(1, K + 1)], np.int64)   # level k -> exponent vector
OFF = 32; BASE = 64                                               # each odd coordinate in [-32, 31]
W = BASE ** np.arange(len(P_ALL) - 1, dtype=np.int64)              # odd primes 3..29: 64^9 = 2^54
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
def moves(e, c, kk, B):
    """(j, cost) for level kk moved by j primes from count c, cost <= B."""
    out = [(0, 0.0)]
    up = np.cumsum(e * lp[c:c + 400] - ell[kk])
    for j, cst in enumerate(up, 1):
        if cst > B: break
        out.append((j, cst))
    if c > 0:
        dn = np.cumsum(ell[kk] - e * lp[max(c - 400, 0):c][::-1])
        for j, cst in enumerate(dn, 1):
            if cst > B: break
            out.append((-j, cst))
    return out
print('digits\tnhcn\tB\tdp_count\tratio\tstates_max', flush=True)
res = []
valid = []
for e, k in crit:
    cA, la, ld = shcn(e * (1 + 1e-12)); cB, lb, _ = shcn(e * (1 - 1e-12))
    if la < lo or lb > HI: continue
    i0, i1 = np.searchsorted(LA, la - 1e-9), np.searchsorted(LA, lb + 1e-9)
    if i1 - i0 < 2: continue
    valid.append((e, k, cA, la, ld, i0, i1))
for e, k, cA, la, ld, i0, i1 in valid[::STEP]:
    B = (e * (LA[i0:i1] - la) - (LD[i0:i1] - ld)).max() * (1 + 1e-9)
    keys = np.array([OFF * W.sum()], np.int64); e2s = np.zeros(1, np.int64); cost = np.zeros(1)
    smax = 1
    for kk in range(1, K):                                   # levels 2..K
        mv = moves(e, int(cA[kk]), kk, B)
        if len(mv) == 1: continue
        nk = []; ne = []; nc = []
        for j, cst in mv:
            nk.append(keys + j * int((VV[kk, 1:] * W).sum())); ne.append(e2s + j * int(VV[kk, 0])); nc.append(cost + cst)
        keys = np.concatenate(nk); e2s = np.concatenate(ne); cost = np.concatenate(nc)
        m = cost <= B; keys = keys[m]; e2s = e2s[m]; cost = cost[m]
        o = np.lexsort((cost, e2s, keys)); keys = keys[o]; e2s = e2s[o]; cost = cost[o]
        first = np.r_[True, (keys[1:] != keys[:-1]) | (e2s[1:] != e2s[:-1])]; keys = keys[first]; e2s = e2s[first]; cost = cost[first]
        smax = max(smax, len(keys))
    # decode e2 (coordinate 0) and odd part
    odd = (keys[:, None] // W[None, :]) % BASE - OFF            # shape (n, 9)
    assert np.abs(odd).max() < OFF - 1, 'coordinate range'
    e2p = e2s
    lodd = odd @ np.log(np.array(P_ALL[1:], float))
    # need e2 = e2p + j1 with 0 < e2 log2 + lodd <= log2  ->  e2 = floor(-lodd/log2) + 1 (exact up to ties)
    e2 = np.floor(-lodd / math.log(2) + 1e-12).astype(np.int64) + 1
    j1 = e2 - e2p
    mv1 = dict(moves(e, int(cA[0]), 0, B))
    c1 = np.array([mv1.get(int(j), np.inf) for j in j1])
    tot = cost + c1
    okk = tot <= B
    oddkey = keys[okk]
    cnt = len(np.unique(oddkey))
    res.append((la / math.log(10), i1 - i0, B, cnt))
    print(f'{la/math.log(10):.1f}\t{i1-i0}\t{B:.5g}\t{cnt}\t{cnt/(i1-i0):.2f}\t{smax}', flush=True)
r = np.array(res)
print('windows', len(r), ' bound >= HCN count everywhere:', bool((r[:, 3] >= r[:, 1]).all()),
      ' ratio bound/HCN: median %.2f, max %.2f' % (np.median(r[:, 3] / r[:, 1]), (r[:, 3] / r[:, 1]).max()))
np.savetxt('window_dp.tsv', r, fmt='%.3f\t%d\t%.6g\t%d', header='digits\tnhcn\tB\tdp_bound', comments='')
