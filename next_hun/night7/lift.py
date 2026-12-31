"""The lift injection. For an h-record n = (r, v) and a swap set S (levels whose next items multiply to < P),
each lost family u (active at r, u <= v) is sent to a lift w = u + 1_T, T a nonempty set of levels of S where
u is at v's value. Lifts of different u are always different (if u + 1_T = u' + 1_T' then T = T' and u = u').
So if every lost family has a lift that is itself a family whose run starts before r, Box >= Loss.
Test on every h-record from 962 to 96,000 digits.
usage: python -I lift.py"""
import math, itertools
import numpy as np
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
order_r = np.argsort(lo)
def swap_sets(c):
    """level 2 first if possible, then cheapest next items; plus the same without level 2"""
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
stats = []
worst = []
for i in rec:
    c = lev[i].astype(np.int32); r = int(c[0]); v = c[1:]
    act = np.nonzero((lo <= r) & (hi >= r))[0]
    lossf = act[(Pm[act] <= v).all(axis=1)]
    best = None
    for S in swap_sets(c):
        cov1 = covT = 0; cap = 0
        for u in lossf:
            U = Pm[u]; K = [k for k in S if U[k - 2] == v[k - 2]]
            ok1 = okT = False
            for k in K:
                w = U.copy(); w[k - 2] += 1
                t = key.get(w.tobytes())
                if t is not None and lo[t] <= r - 1: ok1 = True; break
            if ok1: okT = True
            else:
                for m in range(2, len(K) + 1):
                    for T in itertools.combinations(K, m):
                        w = U.copy()
                        for k in T: w[k - 2] += 1
                        t = key.get(w.tobytes())
                        if t is not None and lo[t] <= r - 1: okT = True; break
                    if okT: break
            cov1 += ok1; covT += okT
        res = (covT, cov1, S)
        if best is None or res[0] > best[0]: best = res
    L = len(lossf)
    stats.append((dig[i], L, best[1], best[0]))
    if best[0] < L: worst.append((round(dig[i], 1), L, best[0], best[2][:5]))
st = np.array([(a, b, c_, d) for a, b, c_, d in stats])
print(f'{len(st)} h-records, 962-96,000 digits')
for a, b in ((962, 5200), (5200, 22000), (22000, 50000), (50000, 96001)):
    m = (st[:, 0] >= a) & (st[:, 0] < b)
    full1 = np.mean(st[m, 2] == st[m, 1]); fullT = np.mean(st[m, 3] == st[m, 1])
    frac = st[m, 3].sum() / st[m, 1].sum()
    print(f'  {a:>6}-{b:<6} records {m.sum():6d}: all lost families lifted (single level) {full1*100:5.1f}%, (any T) {fullT*100:5.1f}%; share of lost families lifted {frac*100:5.1f}%')
print('records with an unlifted family (first 15):', worst[:15])
print('count:', len(worst))
np.save('lift_stats.npy', st)
