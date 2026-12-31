"""SHCN anchors. The superior HCN are explicit; each lies in some family. For every h-record n = (r, v):
is there a level k and a SHCN family w with w_k = v_k + 1, w <= v elsewhere, whose run below r is at least
Loss(n)? (If so, the old family of the single-level criterion can be taken explicit.)
usage: python -I anchors.py"""
import math
import numpy as np
lev = np.load('../night4/data/lev96000.npy')
h = np.load('../night4/data/h96000.npy')
inv = np.load('prof_inv.npy'); lh = np.load('prof_lohi.npy'); dig = np.load('dig96000.npy')
lo, hi, cnt, first = lh.T
rep = np.full(len(lo), -1); rep[inv[::-1]] = np.arange(len(inv))[::-1]
Pm = lev[rep, 1:].astype(np.int32)
key = {Pm[i].tobytes(): i for i in range(len(Pm))}
K = Pm.shape[1] + 1
npr = int(lev[:, 0].max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]: s[q*q::q] = False
pr = np.nonzero(s)[0][:npr]
# SHCN sequence: events (eps, k, index) sorted by decreasing eps
ev = []
for k in range(1, K + 1):
    lk = math.log1p(1 / k)
    for j, p in enumerate(pr):
        e = lk / math.log(float(p))
        if e < math.log(2) / math.log(float(pr[-9])): break
        ev.append((e, k, j))
ev.sort(key=lambda t: -t[0])
c = np.zeros(K, np.int32); shcn = []
for e, k, j in ev:
    assert c[k - 1] == j, (k, j, c[k - 1])
    c[k - 1] += 1
    if c[0] <= lev[-1, 0]: shcn.append(c.copy())
shcn = np.array(shcn)
fam = np.array([key.get(x[1:].tobytes(), -1) for x in shcn])
print(f'{len(shcn)} SHCN up to c_1 = {shcn[-1,0]}; in a known family: {np.mean(fam >= 0)*100:.2f}%  (distinct families: {len(set(fam[fam>=0]))})')
sf = np.unique(fam[fam >= 0]); SP = Pm[sf]
print(f'run lengths of SHCN families vs all: median {np.median(cnt[sf]):.0f} vs {np.median(cnt):.0f}')
rec = np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]
rec = rec[dig[rec] > 5200]
out = []
for i in rec:
    cc = lev[i].astype(np.int32); r = int(cc[0]); v = cc[1:]
    act = (lo <= r) & (hi >= r)
    loss = int((act & (Pm <= v).all(axis=1)).sum())
    ok = lo[sf] <= r - 1
    d = SP[ok] - v; pos = d > 0
    one = (pos.sum(axis=1) == 1) & ((d * pos).sum(axis=1) == 1)
    w = sf[ok][one]
    run = np.minimum(hi[w], r - 1) - lo[w] + 1
    best = int(run.max()) if len(run) else 0
    out.append((dig[i], loss, best, len(w)))
R = np.array(out, float)
for a, b in ((5200, 22000), (22000, 50000), (50000, 96001)):
    m = (R[:, 0] >= a) & (R[:, 0] < b)
    f = R[m, 2] / R[m, 1]
    print(f'{a:>6}-{b:<6} {m.sum():6d} records: some SHCN family in a single-level shell: {np.mean(R[m,3]>0)*100:5.1f}%;'
          f' its run below r >= Loss: {np.mean(f>=1)*100:5.1f}%  (ratio min {f.min():.2f}, median {np.median(f):.2f})')
