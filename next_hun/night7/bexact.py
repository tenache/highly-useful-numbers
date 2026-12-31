"""Step (B) of the lcm route, exactly, at every h-record past 961 digits.
For an h-record n: j = h(n), y = HCN_j, X = log lcm(HCN <= y) - log y (the ceiling width at y).
n is killed iff log n - log y > X. Count form: K = #HCN in [n e^-X, n], M = misses of n;
killed iff M >= K, iff early misses (before the window) >= divisors of n in the window.
usage: python -I bexact.py"""
import math
import numpy as np
lev = np.load('../night4/data/lev96000.npy', mmap_mode='r'); hm = np.load('../night4/data/h96000.npy')
dg = np.load('dig96000.npy'); L = np.asarray(lev).astype(np.int64); N = len(L)
lnn = dg * math.log(10)
npr = int(L[:, 0].max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]: s[q*q::q] = False
pr = np.nonzero(s)[0][:npr]
th = np.concatenate([[0.0], np.cumsum(np.log(pr))])     # th[c] = log of the product of the first c primes
C = np.maximum.accumulate(L, axis=0)                     # ceiling levels
Xall = (th[C] - th[L]).sum(axis=1)                       # ceiling width at each HCN, natural log
rec = np.nonzero(hm > np.concatenate([[-1], np.maximum.accumulate(hm)[:-1]]))[0]
rec = rec[dg[rec] > 961]
rows = []
for i in rec:
    j = int(hm[i]); t = j - 1                            # array index of y = HCN_j
    X = Xall[t]; G = lnn[i] - lnn[t]
    a = int(np.searchsorted(lnn, lnn[i] - X, 'left'))
    K = i - a + 1; M = i + 1 - j
    Dw = int((L[a:i + 1] <= L[i]).all(axis=1).sum())
    rows.append((dg[i], G, X, K, M, Dw, M - (K - Dw)))
R = np.array(rows); np.save('bexact.npy', R)
d, G, X, K, M, Dw, Me = R.T
kill = G > X
print(f'h-records past 961 digits: {len(R)}; killed {kill.sum()}; last survivor at {d[~kill].max():.0f} digits')
print('consistency: (G > X) == (M >= K) for', int(((G > X) == (M >= K)).sum()), 'of', len(R))
for lo, hi in [(961, 5200), (5200, 22000), (22000, 50000), (50000, 96001)]:
    m = (d > lo) & (d <= hi)
    if not m.any(): continue
    r = Me[m] / Dw[m]
    print(f'{lo:>6}-{hi:<6} n={m.sum():5d}  X median {np.median(X[m]):6.1f}  K median {np.median(K[m]):6.0f}  '
          f'divisors in window median {np.median(Dw[m]):5.0f} max {Dw[m].max():5.0f}  '
          f'early misses / window divisors: min {r.min():6.2f} 1% {np.quantile(r, .01):6.2f} median {np.median(r):7.1f}')
