"""The h-records that come closest to beating the lcm (smallest G / X), and what their misses are made of.
G = log n - log HCN_{h(n)} (miss depth), X = log lcm(HCN <= HCN_{h(n)}) - log HCN_{h(n)} (ceiling width there).
For each: the gap slots (level k, primes c_k(n)+1 .. C_k), whether n is below its own SHCN at that level
(lowered, L) or the slot is above the SHCN (raised by an earlier HCN, R), how many HCN occupy each level's gap,
how far back they go, and the count K of HCN in the last X log-units.
usage: python -I worst.py NWORST"""
import sys, math
import numpy as np
exec(open('mechanism.py', encoding='utf-8').read().split('rec = np.nonzero')[0].split('def trunk')[0])
L = np.asarray(lev).astype(np.int32); N = len(L)
logn = cl[L].sum(axis=1)
assert np.allclose(logn / math.log(10), dg, atol=1e-6)
Cr = np.maximum.accumulate(L, axis=0); logC = cl[Cr].sum(axis=1); X = logC - logn
shl = cl[sh].sum(axis=1)                                   # log of each SHCN
rec = np.nonzero(hm > np.concatenate([[-1], np.maximum.accumulate(hm)[:-1]]))[0]
rec = rec[dg[rec] > 5200]
y = hm[rec] - 1; G = logn[rec] - logn[y]; Xy = X[y]; ratio = G / Xy
M = rec + 1 - hm[rec]
order = np.argsort(ratio)[:int(sys.argv[1])]
print(f'{len(rec)} h-records past 5,200 digits; G/X quantiles 1% 10% 50%:', np.quantile(ratio, [.01, .1, .5]).round(2))
for t in order:
    i = rec[t]; v = L[i]; C = Cr[i]
    T = sh[np.searchsorted(shl, logn[i] + 1e-9) - 1]
    K = i + 1 - np.searchsorted(logn, logn[i] - X[i], side='right')
    print(f'\n#{i} digits {dg[i]:.0f}: G/X {ratio[t]:.2f} (G {G[t]:.0f}, X {Xy[t]:.0f} natural log), M {M[t]}, K {K}, M/K {M[t]/K:.2f}')
    print('  level: n vs its SHCN, ceiling gap, HCN occupying the first gap slot, how far back the first such (log)')
    allm = np.zeros(i, bool)
    for k in np.nonzero(C > v)[0]:
        occ = L[:i, k] > v[k]; allm |= occ
        far = logn[i] - logn[np.argmax(occ)]
        typ = 'L' if v[k] < T[k] else 'R'
        print(f'   k={k+1:2d}: c={v[k]} SHCN {T[k]:+d}  gap {C[k]-v[k]} ({typ}{"+R" if typ=="L" and C[k] > T[k] else ""}),'
              f' {occ.sum():6d} HCN, back to {far:7.0f};  X part {cl[C[k]]-cl[v[k]]:.0f}'.replace(f'SHCN {T[k]:+d}', f'SHCN {v[k]-T[k]:+d}'))
    assert allm.sum() == M[t]
