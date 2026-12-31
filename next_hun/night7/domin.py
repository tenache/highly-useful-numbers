"""Do h-records dominate the families alive with them? For each h-record n = (r, v) past 5,200 digits:
census A (families alive at r), Loss (alive and <= v), the alive families not <= v and their ages, the ceiling
width W in level-1 steps, recent divisors (members in (r-W, r] of families <= v) and early misses, exact, and
the bound E_alive = sum over alive families not <= v of (age - W)^+.
usage: python -I domin.py"""
import math
import numpy as np
lev = np.load('../night4/data/lev96000.npy', mmap_mode='r'); hm = np.load('../night4/data/h96000.npy')
dg = np.load('dig96000.npy'); inv = np.load('prof_inv.npy'); lo, hi, cnt, first = np.load('prof_lohi.npy').T
L = np.asarray(lev).astype(np.int32); N = len(L); c1 = L[:, 0]
rep = np.full(len(lo), -1); rep[inv[::-1]] = np.arange(N)[::-1]
P = L[rep, 1:]                                             # fine levels of each family
exec(open('mechanism.py', encoding='utf-8').read().split('# SHCN: events')[0].split('lev = np.load')[0])
npr = int(c1.max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]: s[q*q::q] = False
pr = np.nonzero(s)[0][:npr]; cl = np.concatenate([[0.0], np.cumsum(np.log(pr.astype(float)))])
logn = cl[L].sum(axis=1)
Cr = np.maximum.accumulate(L, axis=0); X = cl[Cr].sum(axis=1) - logn
rec = np.nonzero(hm > np.concatenate([[-1], np.maximum.accumulate(hm)[:-1]]))[0]
rec = rec[dg[rec] > 5200]
rec = rec[::5]
out = []
for i in rec:
    r = int(c1[i]); v = L[i, 1:]
    j0 = np.searchsorted(logn, logn[i] - X[i], side='right')      # first HCN in the last X log-units
    Wst = r - int(c1[max(j0 - 1, 0)])                              # ceiling width in level-1 steps
    alive = (lo <= r) & (hi >= r)
    dom = (P <= v).all(axis=1)
    A = alive.sum(); loss = (alive & dom).sum()
    nd = np.nonzero(alive & ~dom)[0]; age = r - lo[nd]
    Ealive = np.clip(age - Wst, 0, None).sum()
    # exact split: early misses and recent divisors
    past = L[:i + 1]
    divs = (past <= L[i]).all(axis=1)
    rec_div = divs[j0:].sum(); early_miss = (~divs[:j0]).sum()
    out.append((dg[i], A, loss, len(nd), age.max() if len(nd) else 0, Wst, Ealive, rec_div, early_miss,
                (age >= 10 * Wst).sum()))
R = np.array(out, float)
np.save('domin.npy', R)
q = lambda a: ' '.join(f'{v:8.3g}' for v in np.quantile(a, [0, .01, .1, .5]))
print(f'{len(R)} h-records (every 5th past 5,200 digits); quantiles min 1% 10% 50%')
for a, b in ((5200, 22000), (22000, 50000), (50000, 96001)):
    M = R[(R[:, 0] >= a) & (R[:, 0] < b)]
    print(f'\nlog10 {a}-{b}: {len(M)}')
    print(' census A                       ', q(M[:, 1]))
    print(' Loss / A (share dominated)     ', q(-(M[:, 2] / M[:, 1])).replace('-', ' '), '(negated: max 99% 90% 50%)')
    print(' alive families not dominated   ', q(M[:, 3]))
    print(' ... of them aged >= 10 W       ', q(M[:, 9]))
    print(' W (level-1 steps)              ', q(-M[:, 5]).replace('-', ' '), '(negated)')
    print(' early misses / recent divisors ', q(M[:, 8] / np.maximum(M[:, 7], 1)))
    print(' E_alive / recent divisors      ', q(M[:, 6] / np.maximum(M[:, 7], 1)))
