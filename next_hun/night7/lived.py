"""Where the trade lived (follows section 9 of FAMILIES.md). For every h-record n past 5,200 digits, take the\nwinning family (longest run below r in a single-level shell, as in mechanism.py) and measure its own benefit\nagainst the trunk at each HCN of its run, at that HCN's eps, instead of at the record's eps.\nSaves lived.npy and prints the summary. usage: python -I lived.py"""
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
out = []
for i in rec:
    cc = np.asarray(lev[i]).astype(np.int32); r = int(cc[0]); v = cc[1:]
    T, eps = trunk(r)
    Cv = cost(T, v - T, eps).sum()
    cand = np.nonzero(lo <= r - 1)[0]
    d = Pm[cand] - v; pos = d > 0
    one = (pos.sum(axis=1) == 1) & ((d * pos).sum(axis=1) == 1)
    w = cand[one]; kw = np.argmax(pos[one], axis=1)
    run = np.minimum(hi[w], r - 1) - lo[w] + 1
    j = int(np.argmax(run)); wf = int(w[j]); kf = int(kw[j])
    u = Pm[wf]
    at_rec = cost(T, u - T, eps).sum()                 # the family's cost at the record's eps
    a, b = int(lo[wf]), int(min(hi[wf], r - 1))
    lived = []
    for s in range(a, b + 1):                          # its own benefit at each HCN of its run
        Ts, es = trunk(s)
        lived.append((cost(Ts, u - Ts, es).sum(), es))
    L = np.array(lived)
    m = (a + b) // 2 - a
    out.append((dg[i], r, eps, Cv, at_rec, L[:, 0].min(), L[:, 0].max(), L[m, 0], L[m, 1], kf + 2, b - a + 1, r - (a + b) // 2))
R = np.array(out, float)
np.save('lived.npy', R)
dg_, r_, eps_, Cv_, atr, lmin, lmax, lmid, emid, lvl, runl, back = R.T
q = lambda x: '  '.join(f'{v:9.3g}' for v in np.nanquantile(x, [.01, .1, .5, .9, .99]))
lx = math.log(2) / emid
print(f'{len(R)} h-records past 5,200 digits: the winning family (longest single-level run) where it lived')
print('quantiles 1% 10% 50% 90% 99%')
for lo_, hi_ in ((5200, 22000), (22000, 50000), (50000, 96001)):
    k = (dg_ >= lo_) & (dg_ < hi_)
    print(f'\n{lo_}-{hi_} digits, {k.sum()} records; family run median {np.median(runl[k]):.0f}, mid-run {np.median(back[k]):.0f} steps back')
    print(' cost at the record eps / Cv           ', q(atr[k] / Cv_[k]))
    print(' benefit at mid-run / its eps^2        ', q(lmid[k] / emid[k]**2))
    print(' benefit at mid-run / Cv               ', q(lmid[k] / Cv_[k]))
    print(' largest benefit over its run / Cv     ', q(lmax[k] / Cv_[k]))
    print(' benefit at mid-run / 0.23 x^-0.29     ', q(lmid[k] / (0.23 * np.exp(-0.29 * lx[k]))))
    print(' benefit at mid-run / x^-0.302         ', q(lmid[k] / np.exp(-0.302 * lx[k])))
