"""Allocation test (follows section 10 of FAMILIES.md). Is being an HCN a matter of benefit alone, or are the
single-level trade shapes rarer than other shapes of the same benefit? For sampled h-records n = (r, v) and
steps s before r: probe the shapes v + e_k (pure trade) and min(v, trunk) + e_k (cheap trade), and random shapes
near the trunk as a control; record benefit / the largest HCN benefit at s, and whether the shape is an HCN at s.
Saves alloc.npy. usage: python -I alloc.py"""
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
rng = np.random.default_rng(7)
rec = np.sort(rng.choice(rec, 600, replace=False))
c1 = np.asarray(lev[:, 0]).astype(np.int64)
order = np.argsort(c1, kind='stable'); c1s = c1[order]
fam = {tuple(p): f for f, p in enumerate(Pm.tolist())}
Bcache = {}
def budget(s):                                          # largest benefit of an HCN with top prime p_s
    if s not in Bcache:
        T, eps = trunk(s)
        a, b = np.searchsorted(c1s, s), np.searchsorted(c1s, s, side='right')
        V = np.asarray(lev[order[a:b], 1:]).astype(np.int32)
        Bcache[s] = (cost(T[None, :], V - T[None, :], eps).sum(axis=1).max(), T, eps)
    return Bcache[s]
def probe(u, s, T, eps):
    if not (np.concatenate([[s], u[:-1]]) >= u).all() or u.min() < 0: return None
    if (u + 1 > len(cl) - 1).any(): return None
    f = fam.get(tuple(u.tolist()))
    hit = f is not None and lo[f] <= s <= hi[f]
    return cost(T, u - T, eps).sum(), hit
rows = []
for i in rec:
    cc = np.asarray(lev[i]).astype(np.int32); r = int(cc[0]); v = cc[1:]
    for s in range(r - 1, max(r - 1000, 2), -25):
        Bs, T, eps = budget(s)
        for k in range(K - 1):
            for kind, base in ((0, v), (1, np.minimum(v, T))):  # pure trade; cheap trade (others lowered to the trunk)
                u = base.copy(); u[k] = v[k] + 1
                if kind == 1 and k >= 1: u[0] = min(u[0], T[0])
                p = probe(u, s, T, eps)
                if p: rows.append((dg[i], s, kind, k + 2, p[0] / Bs, p[1]))
        for _ in range(30):                             # control: random shapes near the trunk
            d = np.zeros(K - 1, np.int32); m = min(6, K - 1)
            d[:m] = rng.integers(-1, 2, m); d[0] += rng.integers(-1, 2)
            p = probe(T + d, s, T, eps)
            if p: rows.append((dg[i], s, 2, 0, p[0] / Bs, p[1]))
R = np.array(rows, float)
np.save('alloc.npy', R)
edges = np.array([0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1.0, 1e9])
names = {0: 'shell, pure trade', 1: 'shell, cheap trade', 2: 'control (random near trunk)'}
print(f'{len(rec)} sampled h-records past 5,200 digits, steps r-1 ... r-1000 every 25; {len(R)} probes')
print('share that are HCN, by benefit / largest HCN benefit at that step (b/B); count in brackets')
print('b/B      ' + ''.join(f'{"<"+format(e,".1f") if e < 2 else ">1":>14}' for e in edges[1:]))
for kind in (0, 1, 2):
    M = R[R[:, 2] == kind]; j = np.digitize(M[:, 4], edges) - 1
    print(f'{names[kind]:<28}' + ''.join(f'{M[j==b,5].mean() if (j==b).any() else float("nan"):7.2f}[{(j==b).sum():5d}]' for b in range(len(edges) - 1)))
for a, b in ((5200, 22000), (22000, 50000), (50000, 96001)):
    print(f'\n{a}-{b} digits')
    for kind in (0, 1, 2):
        M = R[(R[:, 2] == kind) & (R[:, 0] >= a) & (R[:, 0] < b)]; j = np.digitize(M[:, 4], edges) - 1
        print(f'{names[kind]:<28}' + ''.join(f'{M[j==b_,5].mean() if (j==b_).any() else float("nan"):7.2f}[{(j==b_).sum():5d}]' for b_ in range(len(edges) - 1)))
