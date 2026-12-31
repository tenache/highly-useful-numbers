"""Trunk and trades. The trunk is the superior HCN (SHCN), which are always HCN. For every h-record
n = (r, v) past 5,200 digits:
(a) its deviation from the trunk at its own top prime, level by level, and how many SHCN lie in each
    single-level shell before r (a lower bound for Box_k that needs no data about other HCN);
(b) 'room': levels k where the cheapest family of the k-shell costs less than n itself (benefit at the
    trunk's epsilon; for k >= 3 the squares are reset by moving back in time, for every k the other levels
    are lowered to the trunk where n is ahead of it);
(c) the winning single family (longest run below r): is it n with one more item at level k and fewer
    squares (a 'trade')?
usage: python -I mechanism.py"""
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
SH = sh[:, 1:]
out = []
for i in rec:
    cc = np.asarray(lev[i]).astype(np.int32); r = int(cc[0]); v = cc[1:]
    T, eps = trunk(r)
    dv = v - T
    cv = cost(T, dv, eps); Cv = cv.sum()
    assert cv.min() > -1e-9 and cost(T, np.ones_like(T), eps).min() > -1e-9
    cmin = cost(T, np.minimum(dv, 0), eps)
    up = cost(T, dv + 1, eps)
    adm = np.concatenate([[r], v[:-1]]) > v
    trade = np.empty(K - 1)
    trade[0] = up[0] + cmin[1:].sum()
    trade[1:] = up[1:] + (cmin[1:].sum() - cmin[1:])
    room = adm & (trade < Cv)
    # SHCN in the single-level shells before r
    m = sh[:, 0] <= r - 1
    d = SH[m] - v; pos = d > 0
    one = (pos.sum(axis=1) == 1) & ((d * pos).sum(axis=1) == 1)
    S = np.bincount(np.argmax(pos[one], axis=1), minlength=K - 1)
    # all families
    act = (lo <= r) & (hi >= r)
    loss = int((act & (Pm <= v).all(axis=1)).sum())
    cand = np.nonzero(lo <= r - 1)[0]
    d = Pm[cand] - v; pos = d > 0
    one = (pos.sum(axis=1) == 1) & ((d * pos).sum(axis=1) == 1)
    w = cand[one]; kw = np.argmax(pos[one], axis=1)
    run = np.minimum(hi[w], r - 1) - lo[w] + 1
    box = np.bincount(kw, weights=run, minlength=K - 1)
    kb = int(np.argmax(box))
    j = int(np.argmax(run)); wf = int(w[j]); kf = int(kw[j])
    dlt = Pm[wf] - v
    rest = np.delete(dlt[1:], kf - 1) if kf >= 1 else dlt[1:]
    pure = bool((rest == 0).all()) if kf >= 1 else bool((dlt[1:] <= 0).all())
    mid = int((lo[wf] + min(hi[wf], r - 1)) // 2)
    Tm, _ = trunk(mid)
    out.append((dg[i], r, loss, Cv, room.sum(), adm.sum(), room[kb], room[kf], S.max(), np.argmax(S) + 2,
                (dv[1:] <= -1).any(), (dv[1:] <= -2).any(), (dv >= 0).all(), dv[0], pure, dlt[0],
                (Pm[wf] - Tm)[0], kf + 2, run[j], box[kb], r - mid))
R = np.array(out, float)
np.save('mechanism.npy', R)
bands = ((5200, 22000), (22000, 50000), (50000, 96001))
print(f'{len(R)} h-records past 5,200 digits')
print('\n(a) deviation from the trunk, and SHCN alone in a single-level shell')
for a, b in bands:
    M = R[(R[:, 0] >= a) & (R[:, 0] < b)]
    print(f' {a:>6}-{b:<6} {len(M):5d}: behind at some level >= 3 by 1+: {M[:,10].mean()*100:5.1f}%  by 2+: {M[:,11].mean()*100:5.1f}%;'
          f' ahead-or-level everywhere: {M[:,12].mean()*100:5.1f}%;  squares vs trunk median {np.median(M[:,13]):+.0f}'
          f' (10%..90%: {np.quantile(M[:,13],.1):+.0f}..{np.quantile(M[:,13],.9):+.0f})')
    ok = M[:, 8] >= M[:, 2]
    print(f'                 SHCN alone give Box_k >= Loss: {ok.mean()*100:5.1f}%  (among 2+ behind: {ok[M[:,11]>0].mean()*100 if (M[:,11]>0).any() else float("nan"):5.1f}%);'
          f' best SHCN level: ' + ', '.join(f'{int(l)}:{c/len(M):.2f}' for c, l in sorted(zip(*np.unique(M[:,9], return_counts=True)[::-1]))[::-1][:4]))
print('\n(b) room: levels whose cheapest shell family costs less than the record')
for a, b in bands:
    M = R[(R[:, 0] >= a) & (R[:, 0] < b)]
    print(f' {a:>6}-{b:<6}: no room at all: {(M[:,4]==0).mean()*100:5.1f}%;  room levels median {np.median(M[:,4]):.0f} of {np.median(M[:,5]):.0f} usable;'
          f' best level has room: {M[:,6].mean()*100:5.1f}%;  level of the longest family has room: {M[:,7].mean()*100:5.1f}%')
print('\n(c) the winning single family (longest run below r)')
for a, b in bands:
    M = R[(R[:, 0] >= a) & (R[:, 0] < b)]
    k3 = M[:, 17] >= 3
    print(f' {a:>6}-{b:<6}: pure trade (one more at level k, nothing else more, any change in squares): {M[:,14].mean()*100:5.1f}%;'
          f' level >= 3 winners: {k3.mean()*100:5.1f}%, their change in squares median {np.median(M[k3,15]) if k3.any() else float("nan"):+.0f};'
          f' its squares vs trunk at mid-run median {np.median(M[:,16]):+.0f} (record: {np.median(M[:,13]):+.0f}); mid-run {np.median(M[:,20]):.0f} steps back')
