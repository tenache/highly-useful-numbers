"""What makes an h-record miss earlier HCN (towards step (B) of the lcm route, section 12).
For a sample of h-records n past 5,200 digits: G = log10 n - log10 HCN_{h(n)} (the miss depth), and for every
HCN m < n that does not divide n, the responsible prime(s): at each level k with c_k(m) > c_k(n), the primes
p_{c_k(n)+1} .. p_{c_k(m)} at level k. Classify by prime size: small (2..13), or near the level's threshold.
usage: python -I misses.py NSAMPLE"""
import sys, math
import numpy as np
lev = np.load('../night4/data/lev96000.npy', mmap_mode='r'); hm = np.load('../night4/data/h96000.npy')
dg = np.load('dig96000.npy'); N = len(hm)
L = np.asarray(lev).astype(np.int32)
rec = np.nonzero(hm > np.concatenate([[-1], np.maximum.accumulate(hm)[:-1]]))[0]
rec = rec[dg[rec] > 5200]
rng = np.random.default_rng(3)
samp = np.sort(rng.choice(rec, int(sys.argv[1]), replace=False))
rows = []
for i in samp:
    v = L[i]
    m = np.nonzero(~(L[:i] <= v).all(axis=1))[0]            # missed HCN
    j = hm[i]; G = dg[i] - dg[j - 1]
    assert len(m) == i + 1 - j, (len(m), i + 1 - j)
    # responsible primes for each miss: smallest prime index among the extra items, over levels
    ex = L[m] > v                                             # (misses, levels): levels where m exceeds n
    # the smallest responsible prime index: min over exceeding levels of (c_k(n) + 1)
    first = np.where(ex, (v + 1)[None, :], 10**9).min(axis=1)
    # the level count of 2 is the number of non-zero levels: a miss "at 2" means m has more levels than n
    at2 = (L[m][:, (v > 0).sum()] > 0) if (v > 0).sum() < L.shape[1] else np.zeros(len(m), bool)
    small = first <= 6                                        # responsible prime among 2, 3, 5, 7, 11, 13
    depth = dg[i] - dg[m.min()]
    d = dg[i] - dg[m]
    rows.append((dg[i], G, len(m), small.mean(), at2.mean(), depth, np.median(d),
                 (d <= 0.5 * G).mean() if G > 0 else np.nan))
R = np.array(rows)
np.save('misses.npy', R)
q = lambda a: '  '.join(f'{v:8.3g}' for v in np.nanquantile(a, [.1, .5, .9]))
print(f'{len(R)} sampled h-records; quantiles 10% 50% 90%')
for a, b in ((5200, 22000), (22000, 50000), (50000, 96001)):
    k = (R[:, 0] >= a) & (R[:, 0] < b)
    M = R[k]
    print(f'\nlog10 {a}-{b}: {k.sum()} records')
    print(' G (log10)                         ', q(M[:, 1]))
    print(' G / log10 n                       ', q(M[:, 1] / M[:, 0]))
    print(' misses M                          ', q(M[:, 2]))
    print(' share of misses due to a prime <= 13', q(M[:, 3]))
    print(' share of misses due to the prime 2 ', q(M[:, 4]))
    print(' deepest miss (log10 back)          ', q(M[:, 5]))
    print(' median miss distance (log10 back)  ', q(M[:, 6]))
