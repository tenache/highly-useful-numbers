"""Single-level swaps n' = n q_k / P (q_k = next item at level k) seen family by family. The k-shell of
n = (r, v) is the families w with w_k = v_k + 1 and w <= v elsewhere; Box_k = their runs below r.
For every h-record from 962 to 96,000 digits: the best single level, the largest single family run
below r (one old family), the census A(r) and Loss.
usage: python -I singles.py"""
import numpy as np
lev = np.load('../night4/data/lev96000.npy')
h = np.load('../night4/data/h96000.npy')
inv = np.load('prof_inv.npy'); lh = np.load('prof_lohi.npy'); dig = np.load('dig96000.npy')
lo, hi, cnt, first = lh.T
rep = np.full(len(lo), -1); rep[inv[::-1]] = np.arange(len(inv))[::-1]
Pm = lev[rep, 1:].astype(np.int32)
rec = np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]
rec = rec[dig[rec] > 962]
K = Pm.shape[1]
out = []
for i in rec:
    c = lev[i].astype(np.int32); r = int(c[0]); v = c[1:]
    act = (lo <= r) & (hi >= r)
    le_v = (Pm <= v).all(axis=1)
    loss = int((act & le_v).sum()); A = int(act.sum())
    cand = np.nonzero(lo <= r - 1)[0]
    d = Pm[cand] - v
    pos = d > 0
    one = (pos.sum(axis=1) == 1) & ((d * pos).sum(axis=1) == 1)
    w = cand[one]; kk = np.argmax(pos[one], axis=1)           # level index (0 = level 2)
    run = np.minimum(hi[w], r - 1) - lo[w] + 1
    boxk = np.bincount(kk, weights=run, minlength=K)
    maxk = np.zeros(K); np.maximum.at(maxk, kk, run)
    kb = int(np.argmax(boxk))
    out.append((dig[i], r, A, loss, boxk[kb], kb + 2, maxk.max(), int(np.argmax(maxk)) + 2, boxk[0], r - lo[inv[i]]))
R = np.array(out, float)
np.save('singles.npy', R)
print(f'{len(R)} h-records')
print(' digits band       best single level: Box_k/Loss min / 1% / median | one family: max run/Loss min / 1% ; max run/A(r) min / 1% | winning level (share)')
for a, b in ((962, 5200), (5200, 22000), (22000, 50000), (50000, 96001)):
    m = (R[:, 0] >= a) & (R[:, 0] < b)
    q = R[m, 4] / R[m, 3]; f = R[m, 6] / R[m, 3]; fa = R[m, 6] / R[m, 2]
    lv, ct = np.unique(R[m, 5].astype(int), return_counts=True); top = sorted(zip(ct, lv))[::-1][:4]
    print(f' {a:>6}-{b:<6} {q.min():7.2f} {np.quantile(q,.01):7.2f} {np.median(q):8.1f} | {f.min():6.2f} {np.quantile(f,.01):6.2f} ; {fa.min():6.2f} {np.quantile(fa,.01):6.2f} | ' + ', '.join(f'{l}:{c/m.sum():.2f}' for c, l in top))
m = R[:, 0] > 5200
print('past 5,200 digits: records where no single level wins:', int((R[m, 4] < R[m, 3]).sum()), ' where no single family run >= Loss:', int((R[m, 6] < R[m, 3]).sum()), ' >= A(r):', int((R[m, 6] < R[m, 2]).sum()), 'of', int(m.sum()))
w = np.argsort(R[m, 4] / R[m, 3])[:8]
print('tightest (digits, A, Loss, best Box_k, level, own age):', [(round(R[m][j,0],1), int(R[m][j,2]), int(R[m][j,3]), int(R[m][j,4]), int(R[m][j,5]), int(R[m][j,9])) for j in w])
