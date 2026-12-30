"""Data for the R1 explainer page (r1_explained.html).
1. arches: every HCN between consecutive SHCN, with its benefit at that step's critical epsilon, in a window
   around the level-2 resets of 113 and 127 (about 1,450 to 1,800 digits). Benefit 0 = on the ideal path.
2. sizes: per measured size (1,000 to 2,000,000 digits), the largest benefit B and the cost of the real next
   prime to square, from the spectrum runs (night4/gamma, plan3/work_teamA/agg).
usage: python -I r1_data.py > r1_data.json"""
import sys, glob, re, math, json
import numpy as np
lev = np.load('../../next_hun/night4/data/lev30000.npy').astype(np.int64)
lev = np.pad(lev, ((0, 0), (0, 2)))
npr = int(lev[:, 0].max()) + 64
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
sv = np.ones(lim, bool); sv[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if sv[q]: sv[q*q::q] = False
pr = np.nonzero(sv)[0][:npr]; lp = np.log(pr.astype(float))
Th = np.concatenate([[0.0], np.cumsum(lp)])
K = lev.shape[1]; ell = np.log1p(1.0 / np.arange(1, K + 1))
LA = Th[lev].sum(axis=1); LD = (lev * ell).sum(axis=1)
LO, HI = 1430 * math.log(10), 1800 * math.log(10)
# SHCN levels at eps: c_k = pi((1+1/k)^(1/eps)); critical values ell_k / log p, taken in decreasing order
def shcn(eps):
    c = np.array([np.searchsorted(pr, (1 + 1 / k) ** (1 / eps), side='right') for k in range(1, K + 1)])
    return c, Th[c].sum(), (c * ell).sum()
crit = sorted({(ell[k] / lp[i], k) for k in range(K) for i in range(npr) if 1e-3 < ell[k] / lp[i] < 0.2}, reverse=True)
arches, steps = [], []
for e, k in crit:
    cA, la, ld = shcn(e * (1 + 1e-12))          # just before: N_i
    cB, lb, _ = shcn(e * (1 - 1e-12))           # just after: N_{i+1}
    if lb < LO or la > HI: continue
    m = (LA >= la - 1e-9) & (LA <= lb + 1e-9)
    ben = e * (LA[m] - la) - (LD[m] - ld)
    q = pr[cB[1]]                               # next prime to be squared on the ideal path
    price = e * math.log(q) - ell[1]
    early = lev[m, 1] > cB[1]
    steps.append(dict(a=round(la / math.log(10), 3), b=round(lb / math.log(10), 3), lev=int(k + 1),
                      q=int(q), price=round(price, 6), B=round(float(ben.max()), 6), y=round(1.5 ** (1 / e), 3)))
    for v, ah, er in zip(ben, LA[m], early):
        arches.append([round(ah / math.log(10), 3), round(float(v), 6), int(er)])
# sizes
rows = []
for d in ('../../next_hun/night4/gamma', '../../next_hun/plan3/work_teamA/agg'):
    for f in glob.glob(d + '/a*.agg'):
        A = np.loadtxt(f, ndmin=2)
        if A.size == 0: continue
        A = A[A[:, 5] > 0]
        eps = A[:, 2]; y = 1.5 ** (1 / eps)
        act = np.where(A[:, 12] > y, eps * np.log(np.maximum(A[:, 12], 1) / y), np.nan)
        rows.append([round(float(np.median(A[:, 1])), 1), round(float(np.median(2 ** (1 / eps))), 1),
                     float(f'{np.median(A[:, 6]):.4g}'), float(f'{np.nanmax(act):.4g}'), float(f'{np.nanmedian(act):.4g}'), len(A)])
rows.sort()
json.dump(dict(arches=arches, steps=steps, sizes=rows), sys.stdout, separators=(',', ':'))
