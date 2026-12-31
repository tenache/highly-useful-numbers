"""Two consequences of the 1-2-3 balance, checked at every 5th h-record past 5,200 digits:
(a) a family u alive at r and dominated by n = (r, v) with u_3 = v_3 - 1 has v_2 in {u_2, u_2 + 1};
    with u_3 <= v_3 - 2 it needs a prime gap after p_{v_2} of more than about 2 p_{v_2} / p_{v_3};
(b) no family alive before r exceeds n at both levels 2 and 3 (from p_{w2} p_{w3} < p_r < p_{v2+1} p_{v3+1}).
usage: python -I classes2.py"""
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
pr = np.concatenate([[1], np.nonzero(s)[0][:npr]]).astype(np.int64)
rep = np.full(len(lo), -1); rep[inv[::-1]] = np.arange(N)[::-1]
P = L[rep, 1:]
rec = np.nonzero(hm > np.concatenate([[-1], np.maximum.accumulate(hm)[:-1]]))[0]
rec = rec[dg[rec] > 5200][::5]
a_ok = a_bad = b_bad = b_all = 0; gaps = []
for i in rec:
    r = int(c1[i]); v = L[i, 1:]
    al = np.nonzero((lo <= r) & (hi >= r))[0]
    U = P[al]; dom = (U <= v).all(axis=1)
    m1 = dom & (U[:, 1] == v[1] - 1)
    ok = np.isin(v[0] - U[m1, 0], (0, 1)); a_ok += ok.sum(); a_bad += (~ok).sum()
    m2 = dom & (U[:, 1] <= v[1] - 2)
    for u in U[m2]:
        gaps.append(((pr[v[0] + 1] - pr[v[0]]) / (2 * pr[v[0]] / pr[v[1]]), dg[i]))
    past = np.nonzero(lo <= r - 1)[0]
    both = (P[past, 0] > v[0]) & (P[past, 1] > v[1]); b_bad += both.sum(); b_all += len(past)
print(f'(a) dominated with u_3 = v_3 - 1: v_2 - u_2 in {{0, 1}} for {a_ok} of {a_ok + a_bad}')
g = np.array(gaps)
if len(g): print(f'    dominated with u_3 <= v_3 - 2: {len(g)} cases; gap after p_(v2) / (2 p_(v2)/p_(v3)): min {g[:,0].min():.2f}, median {np.median(g[:,0]):.2f}')
print(f'(b) families alive before r that exceed n at both levels 2 and 3: {b_bad} of {b_all} family-record pairs')
