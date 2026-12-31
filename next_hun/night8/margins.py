"""How much room the frequency half has: Hail's one-prime-power certificates, measured.

For every stalk past 10,000 primes, avance_2027/layers/scan.py stores [stalk, d, level k, missing count m, W]:
the stalk is certified when m >= d W. Here the margin is m / (d W). This script prints
  1. the margin by band of r (the number of distinct primes), with the offset d and the levels used;
  2. which prime the missing power belongs to (p_(c_k + 1)^k);
  3. the tightest stalk for each exponent of 2;
  4. how many stalks are on top of levels 2, 3, ... among all stalks born so far (a roof is on top of all).
usage: python -I margins.py [K, default 4000000]   (needs avance_2027/layers/support_K.npz and cert_K.npz)"""
import sys
from pathlib import Path
import numpy as np

K = int(sys.argv[1]) if len(sys.argv) > 1 else 4000000
L = Path(__file__).resolve().parents[2] / 'avance_2027' / 'layers'
c = np.load(L / f'cert_{K}.npz')['cert']
rows = np.load(L / f'support_{K}.npz')['rows']
idx, d, lev, m, W = c.T
A, B = rows[idx, 0], rows[idx, 1]
x = np.maximum(A, 10000)
V = rows[idx, 2:]
ratio = m / (d * W)
pi = V[np.arange(len(idx)), lev - 2] + 1          # the missing power is p_pi ^ k

print(f'K = {K:,}: {len(c):,} certified stalks past r = 10,000; smallest margin {ratio.min():.2f} at r = {x[ratio.argmin()]:,}')
print('\n1. Margin m/(dW) by band of r')
print('   r band                    stalks     min      1%     median   d median, max')
edges = [10000, 20000, 50000, 100000, 200000, 500000, 1000000, 2000000, 4000000, 8000000, 16000001]
for lo, hi in zip(edges, edges[1:]):
    s = (x >= lo) & (x < hi)
    if s.any():
        q = np.quantile(ratio[s], [0, 0.01, 0.5])
        print(f'   {lo:>10,} - {hi:>10,} {s.sum():>8}  {q[0]:7.2f} {q[1]:7.2f} {q[2]:9.1f}   {int(np.median(d[s])):>3} {d[s].max():>4}')

print('\n2. Which prime the missing power belongs to (share of certificates)')
for lo, hi in [(10000, 100000), (100000, 1000000), (1000000, 16000001)]:
    s = (x >= lo) & (x < hi)
    if s.any():
        b = np.bincount(pi[s], minlength=8); t = s.sum()
        print(f'   r {lo:>10,} - {hi:>10,}: ' + ', '.join(f'p{i}: {100 * b[i] / t:.0f}%' for i in range(1, 7))
              + f', p7 and up: {100 * b[7:].sum() / t:.0f}%')

print('\n3. Tightest stalk for each exponent of 2 (a2 = 1 + number of repeated levels)')
a2 = 1 + (V > 0).sum(axis=1)
print('   a2    stalks          r range       min margin  at r     place in range')
for a in np.unique(a2):
    s = np.flatnonzero(a2 == a)
    if len(s) >= 50:
        lo, hi = int(x[s].min()), int(B[s].max()); j = s[ratio[s].argmin()]
        print(f'   {a:3d} {len(s):8d}  {lo:>10,} - {hi:>10,} {ratio[j]:9.1f}  {int(x[j]):>10,}  {100 * (x[j] - lo) / max(1, hi - lo):5.1f}%')

print('\n4. Stalks on top of the given levels at birth, among all stalks born so far (born past r = 10,000)')
Va = rows[:, 2:].astype(np.int64); order = np.argsort(rows[:, 0], kind='stable')
Vo = Va[order]; U = np.maximum.accumulate(Vo, axis=0); top = Vo >= U; born = rows[order, 0] >= 10000
for ks in [(2,), (3,), (2, 3), (2, 3, 4), (2, 3, 4, 5), tuple(range(2, 22))]:
    t = np.all(top[:, [k - 2 for k in ks]], axis=1) & born
    name = f'{ks[0]}..{ks[-1]}' if len(ks) > 4 else ', '.join(map(str, ks))
    print(f'   levels {name}: {int(t.sum()):,} of {int(born.sum()):,}')
roof = np.all(top | (U == 0), axis=1) & born
print(f'   every level (a roof): {int(roof.sum()):,}')
