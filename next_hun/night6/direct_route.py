"""Direct route instead of the counting step: at every h-record n (962-96,000 digits), compare the best swap's
Box(n,S) = gain + |Loss(n)| with |Loss(n)| and with U = the largest |Loss| among nearby records.
Gains: night4/cert_ex_962_96000.tsv (best of the narrow, squares and active families; the full family,
which the certificate also uses, can only do better). Loss from the HCN list.
usage: python -I direct_route.py"""
import math
import numpy as np
from collections import defaultdict
lev = np.load('../night4/data/lev96000.npy').astype(np.int32)
h = np.load('../night4/data/h96000.npy')
npr = int(lev[:, 0].max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]: s[q*q::q] = False
pr = np.nonzero(s)[0][:npr]; cl = np.concatenate([[0.0], np.cumsum(np.log10(pr))])
rec = np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]
by1 = defaultdict(list)
for i, r1 in enumerate(lev[:, 0]): by1[int(r1)].append(i)
by1 = {k: np.array(v) for k, v in by1.items()}
cert = {}
for l in list(open('../night4/cert_ex_962_96000.tsv'))[1:]:
    v = l.rstrip('\n').split('\t'); cert[round(float(v[0]), 3)] = max(int(v[4]), int(v[6]), int(v[8]))
out = []
prev = None
for i in rec:
    c = lev[i]; d = cl[c].sum()
    kind = 'first' if prev is None else None
    if prev is not None:
        dd = c - prev; nz = np.nonzero(dd)[0]
        kind = f'L{nz[0]+1}' if len(nz) == 1 and dd[nz[0]] == 1 else 'other'
    prev = c
    if d < 962: continue
    g = cert.get(round(d, 3))
    if g is None: continue
    rows = by1[int(c[0])]
    loss = int((lev[rows, 1:] <= c[1:]).all(axis=1).sum())
    out.append((d, kind, g, loss))
d = np.array([o[0] for o in out]); kind = np.array([o[1] for o in out]); g = np.array([o[2] for o in out], float); L = np.array([o[3] for o in out], float)
box = g + L
U = np.array([L[max(0, j - 50):j + 50].max() for j in range(len(L))])
print(f'{len(out)} records; Loss median {np.median(L):.0f}, max {L.max():.0f}')
for k in ('L1', 'L2', 'other'):
    m = (kind == k) | ((k == 'other') & ~np.isin(kind, ['L1', 'L2']))
    r = box[m] / L[m]; ru = box[m] / U[m]
    print(f'{k:6s} n {m.sum():6d}  Box/Loss min {r.min():6.2f} 1% {np.quantile(r,.01):6.2f} median {np.median(r):7.1f}   Box/U min {ru.min():6.2f}  share Box<U {np.mean(ru<1):.3f}')
for lo, hi in ((962, 5200), (5200, 22000), (22000, 50000), (50000, 96001)):
    m = (d >= lo) & (d < hi)
    ru = box[m] / U[m]
    print(f'{lo:>6}-{hi:<6} Box/U: min {ru.min():6.2f}  share below 1: {np.mean(ru<1):.3f}  below 2: {np.mean(ru<2):.3f}   (where min: {kind[m][ru.argmin()]} at {d[m][ru.argmin()]:.0f})')
np.savetxt('direct_route.tsv', np.c_[d, g, L, U], fmt='%.3f\t%d\t%d\t%d', header='digits\tgain\tloss\tU', comments='')
