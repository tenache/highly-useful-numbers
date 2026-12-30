"""Theorem A, exact form, on every pure step n -> n' = nP' between consecutive HCN records:
  |Loss(n')| - |Loss(n)| = |E(n')| - |F(n)|,
  E(n') = {d in Loss(n') : d/P' not HCN},  F(n) = {g in Loss(n) : g P' not HCN},
and the top-prime lemma: d in E(n')  =>  tau(d) <= 4 tau(largest HCN below d/P'^2)   (set E*).
Usage: python efcheck.py <levels.npy> <h.npy> <out.pkl>"""
import sys, pickle, numpy as np
from gaptest import PR, LPR
lev, hpath, out = sys.argv[1], sys.argv[2], sys.argv[3]
C = np.load(lev).astype(np.int16); h = np.load(hpath); K = C.shape[1]
cum = np.concatenate([[0.], np.cumsum(LPR)])
lnsize = cum[C.astype(np.int64)].sum(1)
dg = lnsize / np.log(10)
logtau = C.astype(float) @ np.log((np.arange(1, K + 1) + 1) / np.arange(1, K + 1))
keys = {C[i].tobytes(): i for i in range(len(C))}
order = np.argsort(C[:, 0], kind='stable'); c1s = C[order, 0]
def group(r):
    lo, hi = np.searchsorted(c1s, r), np.searchsorted(c1s, r, side='right'); return order[lo:hi]
rec = []; m = -1
for j in range(len(h)):
    if h[j] > m: m = h[j]; rec.append(j)
e1 = np.zeros(K, np.int16); e1[0] = 1
rows = []
for a, b in zip(rec[:-1], rec[1:]):
    if dg[b] < 290 or not ((C[b] - C[a]) == e1).all(): continue
    r = int(C[a, 0]); ca = C[a]; lP = LPR[r]                       # P' = PR[r] (0-based index r)
    g0 = group(r); Ln = g0[(C[g0, 1:] <= ca[1:]).all(1)]
    g1 = group(r + 1); Ln1 = g1[(C[g1, 1:] <= ca[1:]).all(1)]
    E = [d for d in Ln1 if (C[d] - e1).tobytes() not in keys]
    F = [g for g in Ln if (C[g] + e1).tobytes() not in keys]
    Estar = 0
    for d in Ln1:
        t = np.searchsorted(lnsize, lnsize[d] - 2 * lP, side='left') - 1   # largest HCN strictly below d/P'^2
        if t >= 0 and logtau[d] <= np.log(4) + logtau[t] + 1e-9: Estar += 1
        elif t < 0: Estar += 1
    Eset = set(E)
    bad = sum(1 for d in E if not (np.searchsorted(lnsize, lnsize[d] - 2 * lP, side='left') - 1 < 0 or
                                   logtau[d] <= np.log(4) + logtau[np.searchsorted(lnsize, lnsize[d] - 2 * lP, side='left') - 1] + 1e-9))
    rows.append((float(dg[b]), len(Ln), len(Ln1), len(E), len(F), Estar, bad))
R = np.array(rows, float)
pickle.dump(R, open(out, 'wb'))
ok = (R[:, 2] - R[:, 1] == R[:, 3] - R[:, 4]).sum()
print('pure steps', len(R), '| identity dLoss = |E| - |F| holds:', int(ok))
print('E nonempty in', int((R[:, 3] > 0).sum()), 'steps | max |E| per step', int(R[:, 3].max()), '| total |E|', int(R[:, 3].sum()), '| total |E*|', int(R[:, 5].sum()), '| E not in E* (lemma violations):', int(R[:, 6].sum()))
for lo, hi in ((290, 5200), (5200, 9000), (9000, 15000), (15000, 22100)):
    s = (R[:, 0] >= lo) & (R[:, 0] < hi)
    if s.any(): print('  %5d-%5d: steps %4d | max|E| %2d | mean|E| %.3f | max(|E|-|F|) %3d | median Loss %d' % (lo, hi, s.sum(), R[s, 3].max(), R[s, 3].mean(), (R[s, 3] - R[s, 4]).max(), np.median(R[s, 1])))
