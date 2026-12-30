import numpy as np
exec(open('eflook.py').read().split('rec = []')[0])
rec = []; m = -1
for j in range(len(h)):
    if h[j] > m: m = h[j]; rec.append(j)
e1 = np.zeros(K, np.int32); e1[0] = 1
from collections import Counter
lowdiff = Counter(); bands = {}
Fdiff = Counter()
for a, b in zip(rec[:-1], rec[1:]):
    if dg[b] < 962 or not ((C[b] - C[a]) == e1).all(): continue
    r = int(C[a, 0]); ca = C[a]
    g0 = group(r); Ln = g0[(C[g0, 1:] <= ca[1:]).all(1)]
    g1 = group(r + 1); Ln1 = g1[(C[g1, 1:] <= ca[1:]).all(1)]
    E = [d for d in Ln1 if (C[d] - e1).tobytes() not in keys]
    F = [g for g in Ln if (C[g] + e1).tobytes() not in keys]
    band = int(dg[b] // 5000)
    for d in E:
        diff = np.flatnonzero(C[d] != C[b]) + 1          # levels where d differs from n'
        lo = int(diff.min()) if len(diff) else 0
        lowdiff[lo] += 1
        # which primes: the exponent profile difference - smallest prime index whose exponent differs
        bands.setdefault(band, []).append(lo)
    for g in F:
        diff = np.flatnonzero(C[g] != C[a]) + 1
        Fdiff[int(diff.min()) if len(diff) else 0] += 1
print('E: lowest level (>=2) where d differs from n\', counts:', sorted(lowdiff.items()))
print('F: lowest level where g differs from n, counts:', sorted(Fdiff.items()))
for k in sorted(bands):
    v = np.array(bands[k]); print(f'band {k*5000}-{k*5000+5000}: |E| total {len(v)}, lowest differing level median {np.median(v)}, share >= 8: {(v>=8).mean():.2f}')
# level index -> which prime has exponent ~ level: report exponent of 2,3,5,7 at n' for reference
print('exponents of 2,3,5,7,11 at a typical n\' near 20k digits: c_k counts -> exps')
