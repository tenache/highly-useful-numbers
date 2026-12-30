"""The 89,000-96,000-digit window (window96.sh): level-2 resets with the prime squared, the gap after it, the best
active / narrow / squares-only gain (exhaustive certify, full family skipped), and the certificate (normal certify:
is every record ruled out?) and counting step (estep) totals.
usage: python -I window96.py
"""
import math
import numpy as np

lev = np.load('data/lev96000.npy').astype(np.int64)
h = np.load('data/h96000w.npy')
npr = int(lev[:, 0].max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]:
        s[q * q::q] = False
pr = np.nonzero(s)[0][:npr]
cl = np.concatenate([[0.0], np.cumsum(np.log10(pr))])
dg = cl[lev].sum(axis=1)
rec = np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]
recd = rec[(dg[rec] > 89000) & (dg[rec] < 95900)]
cex = [l.rstrip('\n').split('\t') for l in open('cert_ex_89000_96000.tsv')][1:]
cert = [l.rstrip('\n').split('\t') for l in open('cert_89000_96000.tsv')][1:]
assert len(recd) == len(cex) == len(cert), (len(recd), len(cex), len(cert))
row = {int(j): c for j, c in zip(recd, cex)}
print(f'records 89,000-95,900 digits: {len(cert)}; not ruled out (narrow, squares, active, full): '
      f'{sum(int(c[4]) < 0 for c in cert)}; families used: '
      + ', '.join(f'{f} {sum(c[3] == f for c in cert)}' for f in ('narrow', 'squares', 'active', 'full')))
worst = min(cert, key=lambda c: int(c[4]))
print(f'smallest certificate gain (first swap found): {worst[4]} at {worst[0]} digits ({worst[3]}, {worst[5]})')
e = [l.rstrip('\n').split('\t') for l in open('estep_89000_96000.tsv')][1:]
print(f'estep: {len(e)} pure steps, min margin {min(int(x[10]) for x in e)}, min Delta_S {min(int(x[8]) for x in e)}, '
      f'max |E| {max(int(x[4]) for x in e)}')
g = lambda c, i: int(c[i]) if c[i + 1] != '()' else None
e2 = np.zeros(lev.shape[1], np.int64); e2[1] = 1
print('\nlevel-2 resets: digits, prime squared, gap to the next prime, best active, best narrow, squares only')
for a, b in zip(rec[:-1], rec[1:]):
    if int(b) in row and np.array_equal(lev[b], lev[a] + e2):
        q = pr[lev[b, 1] - 1]; gap = pr[lev[b, 1]] - q; c = row[int(b)]
        print(f'  {float(c[0]):9.1f}  {q:5d}  gap {gap:3d}  active {str(g(c, 8)):>7} {c[9]:<12} narrow {str(g(c, 4)):>7} {c[5]:<16} '
              f'squares {str(g(c, 6)):>7} {c[7]}')
