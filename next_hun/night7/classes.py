"""The balance constraint between levels 1, 2, 3 (d(n) is unchanged by: one prime fewer at level 1, one more at
levels 2 and 3, and the reverse), so every HCN has p_{c2} p_{c3} < p_{c1+1} and p_{c1} < p_{c2+1} p_{c3+1}.
Checks it on all HCN up to 96,000 digits, then for h-records: among the families alive at r = c_1(n) and
dominated by n, how their level-3 count u_3 compares with n's v_3.
usage: python -I classes.py"""
import math
import numpy as np
lev = np.load('../night4/data/lev96000.npy', mmap_mode='r'); hm = np.load('../night4/data/h96000.npy')
dg = np.load('dig96000.npy'); inv = np.load('prof_inv.npy'); lo, hi, cnt, first = np.load('prof_lohi.npy').T
L = np.asarray(lev).astype(np.int64); N = len(L); c1 = L[:, 0]
npr = int(c1.max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]: s[q*q::q] = False
pr = np.concatenate([[1], np.nonzero(s)[0][:npr]]).astype(np.int64)    # pr[i] = i-th prime, pr[0] = 1
c2, c3, c4 = L[:, 1], L[:, 2], L[:, 3]
ok = (c4 < c3) & (c3 < c2) & (c2 < c1)
big = dg > 100
a = pr[c2] * pr[c3] < pr[c1 + 1]; b = pr[c1] < pr[c2 + 1] * pr[c3 + 1]
print(f'HCN past 100 digits with c4<c3<c2<c1: {(ok & big).sum()}; balance holds: {(a & b)[ok & big].mean()*100:.4f}%')
rep = np.full(len(lo), -1); rep[inv[::-1]] = np.arange(N)[::-1]
P = L[rep, 1:]
rec = np.nonzero(hm > np.concatenate([[-1], np.maximum.accumulate(hm)[:-1]]))[0]
rec = rec[dg[rec] > 5200][::5]
d3 = np.zeros(7, np.int64); nd3 = np.zeros(7, np.int64); bd = []
for i in rec:
    r = int(c1[i]); v = L[i, 1:]
    al = np.nonzero((lo <= r) & (hi >= r))[0]
    dom = (P[al] <= v).all(axis=1)
    dd = np.clip(P[al, 1] - v[1] + 3, 0, 6)
    d3 += np.bincount(dd[dom], minlength=7); nd3 += np.bincount(dd[~dom], minlength=7)
    bd.append((dom.sum(), (dom & (P[al, 1] == v[1])).sum(), len(np.unique(P[al, 1]))))
bd = np.array(bd)
print('alive families dominated by the record, by u_3 - v_3 = -3..+3:', d3.tolist())
print('alive families not dominated,           by u_3 - v_3 = -3..+3:', nd3.tolist())
print(f'share of Loss in the record\'s own level-3 class: {bd[:,1].sum()/bd[:,0].sum()*100:.1f}%;'
      f' distinct u_3 values in the census: median {np.median(bd[:,2]):.0f}, min {bd[:,2].min()}, max {bd[:,2].max()}')
