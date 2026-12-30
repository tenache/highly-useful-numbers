"""Independent check of hun certify (night 4): for a random sample of records, recount by brute force in numpy
(no band trick, no Rust): h(n) = #HCN dividing n, the swap m = n/P * (added primes) from the certificate file,
m < n, #HCN dividing m, and gain = #HCN dividing m - h(n) as written.
usage: python -I verify_sample.py N cert_file [sample size]
"""
import sys, math, random
import numpy as np

N = int(sys.argv[1]); cf = sys.argv[2]; k = int(sys.argv[3]) if len(sys.argv) > 3 else 60
lev = np.load(f'data/lev{N}.npy').astype(np.int32)
h = np.load(f'data/h{N}.npy')
KL = lev.shape[1]
npr = int(lev[:, 0].max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]:
        s[q * q::q] = False
pr = np.nonzero(s)[0][:npr]
idx = {int(p): i for i, p in enumerate(pr)}
cl = np.concatenate([[0.0], np.cumsum(np.log10(pr))])
dg = cl[lev].sum(axis=1)
rec = np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]
rows = [l.rstrip('\n').split('\t') for l in open(cf)][1:]
lo, hi = float(rows[0][0]) - 1e-3, float(rows[-1][0]) + 1e-3
recs = rec[(dg[rec] >= lo) & (dg[rec] <= hi)]
assert len(recs) == len(rows), (len(recs), len(rows))
random.seed(7)
pick = sorted(random.sample(range(len(rows)), min(k, len(rows))))
bad = 0
for t in pick:
    j = recs[t]; r = rows[t]
    c = lev[j]
    e = np.array([int((c >= i + 1).sum()) for i in range(c[0])])  # exponent of the i-th prime
    hn = int((lev[:j + 1] <= c).all(axis=1).sum())
    added = [int(x) for x in r[5].strip('()').split(',') if x.strip()]
    v = e.copy(); p = len(e) - 1
    v[p] -= 1
    for q in added:
        v[idx[q]] += 1
    smaller = sum(math.log(q) for q in added) < math.log(pr[p])
    m = np.minimum.accumulate(v)  # an HCN divides v iff it divides its prefix minimum
    cm = np.array([int((m >= i).sum()) for i in range(1, KL + 1)])
    won = int((lev[:j] <= cm).all(axis=1).sum())
    gain = won - hn
    ok = (hn == h[j]) and smaller and gain == int(r[4]) and gain >= 0
    bad += not ok
    if not ok:
        print('MISMATCH', r[:6], 'h', hn, h[j], 'gain', gain, 'm<n', smaller)
print(f'{cf}: checked {len(pick)} records by brute force; mismatches {bad}')
