"""How many single levels win at each h-record (Box_k >= Loss), and at how many one family alone wins
(some w in the k-shell with run below r >= Loss)? 5,200-96,000 digits.
usage: python -I levels_won.py"""
import numpy as np
lev = np.load('../night4/data/lev96000.npy')
h = np.load('../night4/data/h96000.npy')
inv = np.load('prof_inv.npy'); lh = np.load('prof_lohi.npy'); dig = np.load('dig96000.npy')
lo, hi, cnt, first = lh.T
rep = np.full(len(lo), -1); rep[inv[::-1]] = np.arange(len(inv))[::-1]
Pm = lev[rep, 1:].astype(np.int32); K = Pm.shape[1]
rec = np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]
rec = rec[dig[rec] > 5200]
out = []
for i in rec:
    c = lev[i].astype(np.int32); r = int(c[0]); v = c[1:]
    act = (lo <= r) & (hi >= r)
    loss = int((act & (Pm <= v).all(axis=1)).sum())
    cand = np.nonzero(lo <= r - 1)[0]
    d = Pm[cand] - v; pos = d > 0
    one = (pos.sum(axis=1) == 1) & ((d * pos).sum(axis=1) == 1)
    w = cand[one]; kk = np.argmax(pos[one], axis=1)
    run = np.minimum(hi[w], r - 1) - lo[w] + 1
    boxk = np.bincount(kk, weights=run, minlength=K)
    mx = np.zeros(K); np.maximum.at(mx, kk, run)
    nonempty = int((boxk > 0).sum())
    out.append((dig[i], int((boxk >= loss).sum()), int((mx >= loss).sum()), nonempty))
R = np.array(out, float)
np.save('levels_won.npy', R)
for a, b in ((5200, 22000), (22000, 50000), (50000, 96001)):
    m = (R[:, 0] >= a) & (R[:, 0] < b)
    print(f'{a:>6}-{b:<6} {m.sum():6d} records: levels that win alone: min {R[m,1].min():.0f} median {np.median(R[m,1]):.0f};'
          f' levels where one family wins: min {R[m,2].min():.0f} median {np.median(R[m,2]):.0f}; nonempty shells median {np.median(R[m,3]):.0f}')
    print('      distribution of winning levels:', dict(zip(*np.unique(R[m, 1].astype(int), return_counts=True))))
