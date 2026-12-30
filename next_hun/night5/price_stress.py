"""Stress test of the counting step in the price model. Around each level boundary of the centre n (and around
P for level 1), shuffle the gaps between consecutive primes (same gaps, random order; endpoints fixed). Build the
model HCN (records among shapes priced <= B) with the shuffled primes, then check every model-HCN pair
w, w + e_1 with c_1(w) = r and price(w) <= B/3: is |E| <= |A_S| and dL <= |A_S|? Trial 0 is the real primes.
usage: python -I price_stress.py N digits trials B_in_log2 workers
"""
import sys, math, itertools, time
import numpy as np
from collections import Counter
from multiprocessing import Pool
N, X, TR, B2, WK = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
import os
SIG = float(os.environ.get('HUN_SIGMA', '0'))
DEBUG = os.environ.get('HUN_DEBUG') == '1'                 # 0: plain shuffle; > 0: also stretch gaps

def setup():
    lev = np.load(f'../night4/data/lev{N}.npy').astype(np.int64)
    lev = np.pad(lev, ((0, 0), (0, 4)))
    npr = int(lev[:, 0].max()) + 600
    lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
    sv = np.ones(lim, bool); sv[:2] = False
    for q in range(2, int(lim ** .5) + 1):
        if sv[q]: sv[q*q::q] = False
    pr = np.nonzero(sv)[0][:npr].astype(float)
    lp = np.log(pr); Th = np.concatenate([[0.0], np.cumsum(lp)])
    dg = Th[lev].sum(axis=1) / math.log(10)
    idx = {r.tobytes() for r in lev}
    e1 = np.zeros(lev.shape[1], np.int64); e1[0] = 1
    a = int(np.argmin(np.abs(dg - X)))
    while (lev[a] + e1).tobytes() not in idx: a += 1
    return pr, lev[a].copy()

def run(args):
    seed, pr, c = args
    rng = np.random.default_rng(seed)
    p = pr.copy()
    K = len(c); r = int(c[0]); top = int((c > 0).sum()) + 3
    if seed:
        wins = [(max(1, r - 450), r + 450)] + [(max(1, int(c[k]) - 30), int(c[k]) + 30) for k in range(1, top) if c[k] > 0]
        for lo, hi in sorted(set(wins)):
            g = np.diff(p[lo:hi + 1]); rng.shuffle(g)
            if SIG > 0:                                        # harsher: random weights, same total span
                w = g * rng.lognormal(0, SIG, len(g)); g = w * (g.sum() / w.sum())
            p[lo + 1:hi + 1] = p[lo] + np.cumsum(g)
    lp = np.log(p); Th = np.concatenate([[0.0], np.cumsum(lp)])
    ell = np.log1p(1.0 / np.arange(1, K + 1)); eps = math.log(2) / lp[r]; B = B2 * math.log(2)
    tab = []
    for k in range(top):
        DD = 400 if k == 0 else 12; opts = []
        for d in range(-DD, DD + 1):
            v = c[k] + d
            if v < 0: continue
            dC = Th[v] - Th[c[k]]; opts.append((eps * dC - d * ell[k], d, dC, d * ell[k]))
        opts.sort(); tab.append(opts)
    mins = [o[0][0] for o in tab]; rest = np.concatenate([np.cumsum(mins[::-1])[::-1], [0.0]])
    B = sum(mins) + B                                           # price limit above the cheapest shape
    found = []; cur = [0] * top
    def dfs(k, beta, dC, dV):
        if len(found) > 1_500_000: raise MemoryError
        if k == top: found.append((dC, dV, beta, tuple(cur))); return
        for b, d, c_, v_ in tab[k]:
            if beta + b + rest[k + 1] > B: break
            lvl = c[k] + d
            if k > 0 and lvl > c[k - 1] + cur[k - 1]: continue
            if k == 0 and lvl < 1: continue
            cur[k] = d; dfs(k + 1, beta + b, dC + c_, dV + v_)
        cur[k] = 0
    try: dfs(0, 0.0, 0.0, 0.0)
    except MemoryError: return seed, -1, []
    found.sort()
    best = -1e300; H = {}
    for dC, dV, beta, dl in found:
        if dV > best + 1e-12:
            v = c.copy(); v[:top] += np.array(dl); H[v.tobytes()] = beta
        best = max(best, dV)
    e1 = np.zeros(K, np.int64); e1[0] = 1
    Hv = [np.frombuffer(k, np.int64) for k in H]
    by = {}
    for v in Hv: by.setdefault(int(v[0]), []).append(v)
    out = []
    for w in Hv:
        if H[w.tobytes()] > sum(mins) + 0.02 * math.log(2) or (w + e1).tobytes() not in H: continue
        rw = int(w[0]); byr = by.get(rw, []); byr1 = by.get(rw + 1, [])
        L1 = [x for x in byr if (x[1:] <= w[1:]).all()]
        L2 = [x for x in byr1 if (x[1:] <= w[1:]).all()]
        E = sum((x - e1).tobytes() not in H for x in L2)
        A = Counter()
        for x in byr:
            d = x[1:] - w[1:]
            if (d <= 1).all() and (d == 1).any(): A[tuple(int(k) + 2 for k in np.nonzero(d == 1)[0])] += 1
        levels = sorted({k for t in A for k in t if len(t) <= 3}); AS = 0
        for m in (1, 2, 3):
            for S in itertools.combinations(levels, m):
                if sum(lp[w[k-1]] for k in S) >= lp[rw-1]: continue
                AS = max(AS, sum(n for t, n in A.items() if set(t) <= set(S)))
        out.append((E, len(L2) - len(L1), AS))
        if DEBUG and E > AS:
            mn = sum(mins); u = math.log(2)
            print(f'FAIL seed {seed}: w price {(H[w.tobytes()]-mn)/u:.4f} log2 above the cheapest (limit {B2}), r_w {rw}, '
                  f'|L1| {len(L1)} |L2| {len(L2)} E {E} A_S {AS}; max price in L2 {(max(H[x.tobytes()] for x in L2)-mn)/u:.4f}')
            fm = lambda v: ' '.join(f'{k+1}:{int(x):+d}' for k, x in enumerate(v) if x)
            for x in L2:
                if (x - e1).tobytes() not in H: print('   E  g - w:', fm(x - e1 - w))
            print('   A by lead levels:', dict(A))
            print('   w - c(n):', fm(w - c), ' | boundary gaps (gap after p_{c_k} / mean gap near it) at levels 1..8:',
                  [round(float((p[w[k]] - p[w[k]-1]) / ((p[w[k]+20] - p[w[k]-20]) / 40)), 2) for k in range(8) if w[k] > 21])
    return seed, len(H), out

if __name__ == '__main__':
    pr, c = setup()
    t0 = time.time()
    with Pool(WK) as pool:
        seeds = [int(x) for x in os.environ['HUN_SEEDS'].split(',')] if os.environ.get('HUN_SEEDS') else range(TR + 1)
        res = pool.map(run, [(s, pr, c) for s in seeds])
    print('trials over the size cap:', sum(1 for _, h, _ in res if h < 0))
    tot = sum(len(o) for _, _, o in res); withE = sum(1 for _, _, o in res for e, _, _ in o if e > 0)
    failE = [(s, e, A) for s, _, o in res for e, dl, A in o if e > A]
    failL = [(s, dl, A) for s, _, o in res for e, dl, A in o if dl > A]
    m = min((A - e for _, _, o in res for e, _, A in o if e > 0), default=None)
    base = res[0][2]
    print(f'{X} digits, sigma {SIG}, {TR} shuffles, {time.time()-t0:.0f}s: real primes: {len(base)} pairs, E > 0 on {sum(e > 0 for e, _, _ in base)}, '
          f'min (A_S - E) {min((A - e for e, _, A in base if e > 0), default=None)}')
    print(f'  all trials: pairs {tot}, with E > 0: {withE}; |E| > |A_S|: {len(failE)}; dL > |A_S|: {len(failL)}; min (A_S - E) where E > 0: {m}')
    print('  worst cases (trial, E, A_S):', sorted(failE, key=lambda x: x[2] - x[1])[:5])
