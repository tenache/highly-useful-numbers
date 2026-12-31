"""Spare budget of the winning trades (next step proposed in FAMILIES.md, 31 December).
For every h-record n past 5,200 digits, with the trunk's eps at its top prime (as in mechanism.py):
Cv = benefit of n against the trunk, best = cheapest usable single-level trade, win = trade at the level of
the longest old family. Spare = Cv - trade. Saves spare.npy; summary in spare_report.py.
usage: python -I spare.py [all]   (all: a sample of 20,000 HCN, not only records; saves spare_all.npy)"""
import math
import numpy as np

lev = np.load('../night4/data/lev96000.npy', mmap_mode='r')
hm = np.load('../night4/data/h96000.npy')
inv = np.load('prof_inv.npy'); lh = np.load('prof_lohi.npy'); dg = np.load('dig96000.npy')
lo, hi, cnt, first = lh.T
rep = np.full(len(lo), -1); rep[inv[::-1]] = np.arange(len(inv))[::-1]
Pm = np.asarray(lev[rep, 1:]).astype(np.int32)
K = Pm.shape[1] + 1                                   # levels 1..K
c1max = int(lev[-1, 0])
npr = c1max + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]: s[q*q::q] = False
pr = np.nonzero(s)[0][:npr]
cl = np.concatenate([[0.0], np.cumsum(np.log(pr.astype(float)))])   # cl[c] = log(p_1 ... p_c)
wk = np.log1p(1 / np.arange(2, K + 1))                                # weights of levels 2..K

# SHCN: events (eps, level, prime index) by decreasing eps
thr = math.log(2) / math.log(float(pr[-3]))
ev = []
for k in range(1, K + 1):
    lk = math.log1p(1 / k)
    for j, p in enumerate(pr):
        e = lk / math.log(float(p))
        if e < thr: break
        ev.append((e, k, j))
ev.sort(key=lambda t: -t[0])
c = np.zeros(K, np.int32); sh = []; she = []
for e, k, j in ev:
    assert c[k - 1] == j, (k, j, c[k - 1])
    c[k - 1] += 1
    if c[0] > c1max + 1: break
    sh.append(c.copy()); she.append(e)
sh = np.array(sh); she = np.array(she)
last = np.full(c1max + 2, -1)
for i in range(len(sh)): last[sh[i, 0]] = i
assert (last[1:c1max + 1] >= 0).all()


def trunk(r):
    i = last[r]
    return sh[i, 1:], 0.5 * (she[i] + she[i + 1])


def cost(T, d, eps):                                    # benefit of levels 2..K with deviation d from the trunk
    return eps * (cl[T + d] - cl[T]) - d * wk


rec = np.nonzero(hm > np.concatenate([[-1], np.maximum.accumulate(hm)[:-1]]))[0]
rec = rec[dg[rec] > 5200]
import sys
ALL = len(sys.argv) > 1 and sys.argv[1] == 'all'
if ALL:                                               # every HCN past 5,200 digits, sampled (not only records)
    allx = np.nonzero(dg > 5200)[0]
    rec = np.sort(np.random.default_rng(1).choice(allx, 20000, replace=False))
SH = sh[:, 1:]

out = []
for i in rec:
    cc = np.asarray(lev[i]).astype(np.int32); r = int(cc[0]); v = cc[1:]
    T, eps = trunk(r)
    dv = v - T
    cv = cost(T, dv, eps); Cv = cv.sum()
    cmin = cost(T, np.minimum(dv, 0), eps)
    up = cost(T, dv + 1, eps)
    adm = np.concatenate([[r], v[:-1]]) > v
    trade = np.empty(K - 1)
    trade[0] = up[0] + cmin[1:].sum()
    trade[1:] = up[1:] + (cmin[1:].sum() - cmin[1:])
    # winning family (longest run below r) and its level, as in mechanism.py
    cand = np.nonzero(lo <= r - 1)[0]
    d = Pm[cand] - v; pos = d > 0
    one = (pos.sum(axis=1) == 1) & ((d * pos).sum(axis=1) == 1)
    w = cand[one]; kw = np.argmax(pos[one], axis=1)
    run = np.minimum(hi[w], r - 1) - lo[w] + 1
    j = int(np.argmax(run)); kf = int(kw[j])
    tb = trade[adm].min() if adm.any() else np.nan
    out.append((dg[i], r, eps, Cv, tb, trade[kf], bool(adm[kf]), kf + 2))
R = np.array(out, float)
np.save('spare_all.npy' if ALL else 'spare.npy', R)
