import math, sys, numpy as np
sys_path_fix = __import__("sys").path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
sys.argv = ['x']
import far_window as fw
lev = np.load('../night4/data/lev96000.npy', mmap_mode='r')
pr = fw.small_primes(3_000_000); lp = np.log(pr.astype(float)); Th = np.concatenate([[0.0], np.cumsum(lp)])
Kmax = lev.shape[1]; ell = np.log1p(1.0 / np.arange(1, Kmax + 1))
target = float(sys.argv[1]) if len(sys.argv) > 1 else 15583.0
# find window: level-1 critical value near target digits
LA_first = None
q = pr[np.searchsorted(pr, target * math.log(10) * 1.0) - 400: np.searchsorted(pr, target * math.log(10)) + 400]
best = None
for p in pr[np.searchsorted(pr, 30000):np.searchsorted(pr, 300000)]:
    e = ell[0] / math.log(p)
    c = np.searchsorted(pr, (1 + 1 / np.arange(1, Kmax + 1)) ** (1 / (e * (1 + 1e-12))), side='right')
    d = Th[c].sum() / math.log(10)
    if abs(d - target) < 0.5: best = (p, e, c, d); break
p, e, cA, dg = best
print('window', dg, 'prime', p)
LA = None
# rows of lev in window
import bisect
lo_, hi_ = Th[cA].sum(), Th[cA].sum() + math.log(p)
# find rows by scanning around
n = len(lev); a, b = 0, n
L0 = np.asarray(lev[:, 0])
rows = np.nonzero((L0 >= cA[0] - 60) & (L0 <= cA[0] + 60))[0]
LAr = Th[np.asarray(lev[rows], np.int64)].sum(axis=1)
inw = rows[(LAr >= lo_ - 1e-9) & (LAr <= hi_ + 1e-9)]
dc = np.asarray(lev[inw], np.int64) - cA[None, :Kmax]
LD = (np.asarray(lev[inw]) * ell).sum(axis=1); ld = (cA * ell).sum()
ben = e * (Th[np.asarray(lev[inw], np.int64)].sum(axis=1) - lo_) - (LD - ld)
print('table HCN', len(inw), 'B', ben.max())
r = fw.window(e, 1, B=2 * ben.max() + 1e-4)
print('far HCN', r['nhcn'], 'B', r['B'], 'K', r['K'], 'Kmax table', Kmax)
# compare Lr sets
Lr_t = np.sort(dc @ np.r_[ell[:Kmax]] if False else (LD - ld))
Lr_f = np.sort(r['Lr'])
missing = [x for x in Lr_t if np.min(np.abs(Lr_f - x)) > 1e-9]
extra = [x for x in Lr_f if np.min(np.abs(Lr_t - x)) > 1e-9]
print('missing', len(missing), 'extra', len(extra))
for x in missing[:5]:
    i = np.argmin(np.abs((LD - ld) - x)); print('  missing: dc', dc[i][:14], 'ben', ben[i])
for x in extra[:5]:
    i = np.argmin(np.abs(r['Lr'] - x)); print('  extra: j2..5', r['j'][i], 'j1', r['j1'][i], 'ben', r['ben'][i], 'Lr', x)
print('J per level', r['J'][:14])
print('cA', cA[:14])
