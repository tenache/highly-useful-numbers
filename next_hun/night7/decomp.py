"""Loss and Box of h-records, family by family. Loss(n) = families u <= v whose run contains r (one HCN each).
Box(n,S) = families w <= v + 1_S, w not <= v, each giving its run below r. S = level 2 plus the cheapest
other next items while the product stays < P (one simple member of the full family).
usage: python -I decomp.py [number of records to sample]"""
import sys, math
import numpy as np
lev = np.load('../night4/data/lev96000.npy')
h = np.load('../night4/data/h96000.npy')
inv = np.load('prof_inv.npy'); lh = np.load('prof_lohi.npy'); dig = np.load('dig96000.npy')
lo, hi, cnt, first = lh.T
rep = np.full(len(lo), -1); rep[inv[::-1]] = np.arange(len(inv))[::-1]
P = lev[rep, 1:].astype(np.int32)                 # profile matrix, one row per family
npr = int(lev[:, 0].max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]: s[q*q::q] = False
pr = np.nonzero(s)[0][:npr]
rec = np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]
rec = rec[dig[rec] > 962]
ns = int(sys.argv[1]) if len(sys.argv) > 1 else 40
pick = rec[np.linspace(0, len(rec) - 1, ns).astype(int)]
print('digits    r     A(r) Loss | S(levels)         Box  = active-part + dead-runs  (#fam act/dead) | Box/Loss  best single family run/Loss')
for i in pick:
    c = lev[i].astype(np.int32); r = int(c[0]); v = c[1:]
    Pr = int(pr[r - 1])
    # next item at level k (k>=2): prime index c_k (0-based) -> pr[c_k]; must be < P, levels with c_{k-1} > c_k
    items = []
    for k in range(2, len(c) + 1):
        ck = int(c[k - 1]); ckm = int(c[k - 2])
        if ckm > ck: items.append((int(pr[ck]), k))
    items.sort()
    S = [2] if any(k == 2 for _, k in items) else []
    prod = [q for q, k in items if k == 2][0] if S else 1
    for q, k in items:
        if k == 2: continue
        if prod * q < Pr: S.append(k); prod *= q
    up = v.copy()
    for k in S: up[k - 2] += 1
    le_v = (P <= v).all(axis=1)
    le_up = (P <= up).all(axis=1)
    W = le_up & ~le_v
    act = (lo <= r) & (hi >= r)
    loss = int((act & le_v).sum())
    part = np.clip(np.minimum(hi, r - 1) - lo + 1, 0, None)
    box_act = int(part[W & act].sum()); box_dead = int(part[W & (hi < r)].sum())
    box = box_act + box_dead
    best = int(part[W].max()) if W.any() else 0
    print(f'{dig[i]:8.0f} {r:6d} {int(act.sum()):5d} {loss:4d} | {str(S[:6])[:16]:16s} {box:7d} = {box_act:6d} + {box_dead:7d}  ({int((W&act).sum()):3d}/{int((W&(hi<r)).sum()):4d}) | {box/loss:7.1f}  {best/loss:6.2f}')
