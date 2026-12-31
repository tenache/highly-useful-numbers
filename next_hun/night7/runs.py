"""Family runs (De Vlieger 2018): group every HCN to 96,000 digits by its profile u = (c_2, c_3, ...),
the levels above 1. For each profile, the c_1 values that give an HCN: is it an unbroken run, and how long?
usage: python -I runs.py"""
import numpy as np, math
lev = np.load('../night4/data/lev96000.npy')
n = len(lev)
npr = int(lev[:, 0].max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]: s[q*q::q] = False
pr = np.nonzero(s)[0][:npr]; cl = np.concatenate([[0.0], np.cumsum(np.log10(pr))])
dig = np.zeros(n)
for a in range(0, n, 500_000):
    dig[a:a+500_000] = cl[lev[a:a+500_000].astype(np.int64)].sum(axis=1)
prof = np.ascontiguousarray(lev[:, 1:])
vv = prof.view(np.dtype((np.void, prof.dtype.itemsize * prof.shape[1]))).ravel()
_, inv = np.unique(vv, return_inverse=True)
inv = inv.ravel()
m = inv.max() + 1
c1 = lev[:, 0].astype(np.int64)
lo = np.full(m, 1 << 40); hi = np.full(m, -1); cnt = np.bincount(inv, minlength=m)
np.minimum.at(lo, inv, c1); np.maximum.at(hi, inv, c1)
first = np.full(m, n); np.minimum.at(first, inv, np.arange(n))
solid = (hi - lo + 1 == cnt)
print(f'{n} HCN, {m} profiles; solid runs: {solid.sum()} ({solid.mean()*100:.3f}%)')
bad = np.nonzero(~solid)[0]
if len(bad):
    print('first broken runs (digits of first HCN, count, span):', [(round(dig[first[b]]), int(cnt[b]), int(hi[b]-lo[b]+1)) for b in bad[:10]])
fd = dig[first]
print('run length by size of the profile\'s first HCN:')
for a, b in ((0, 100), (100, 1000), (1000, 5000), (5000, 20000), (20000, 50000), (50000, 90000)):
    k = (fd >= a) & (fd < b)
    if k.sum() == 0: continue
    L = cnt[k]
    print(f'  {a:>6}-{b:<6} profiles {k.sum():8d}  run length mean {L.mean():6.2f} median {np.median(L):5.0f} 90% {np.quantile(L,.9):5.0f} max {L.max():5d}  share of HCN in runs >= 10: {L[L>=10].sum()/L.sum():.3f}')
np.save('prof_inv.npy', inv.astype(np.int32)); np.save('prof_lohi.npy', np.c_[lo, hi, cnt, first]); np.save('dig96000.npy', dig)
