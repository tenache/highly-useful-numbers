"""How uneven must prime gaps be before the counting step fails? Real primes, except one gap made f times the
local mean gap (the other gaps in a window of 60 shrink to keep the span): at level 1 (the gap after p_j near P)
or at level 2 (near the last squared prime p_{c_2}), or one at each. For every model-HCN pair w, w+e_1 near n,
record |E|, |A_S|, dL, and the two gaps that matter for w, normalised by log p: g1 = gap after its largest prime
P_w, g2 = gap after its last squared prime.
usage: python -I gap_inject.py N digits B_in_log2 workers out.tsv
"""
import sys, math, itertools, time, os
import numpy as np
from collections import Counter
from multiprocessing import Pool
N, X, B2, WK, OUT = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]

def setup():
    lev = np.load(f'../night4/data/lev{N}.npy').astype(np.int64)
    lev = np.pad(lev, ((0, 0), (0, 4)))
    npr = int(lev[:, 0].max()) + 600
    lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
    sv = np.ones(lim, bool); sv[:2] = False
    for q in range(2, int(lim ** .5) + 1):
        if sv[q]: sv[q*q::q] = False
    pr = np.nonzero(sv)[0][:npr].astype(float)
    Th = np.concatenate([[0.0], np.cumsum(np.log(pr))])
    dg = Th[lev].sum(axis=1) / math.log(10)
    idx = {r.tobytes() for r in lev}
    e1 = np.zeros(lev.shape[1], np.int64); e1[0] = 1
    a = int(np.argmin(np.abs(dg - X)))
    while (lev[a] + e1).tobytes() not in idx: a += 1
    return pr, lev[a].copy()

def inject(p, j, f, W=30):
    """gaps j, j+1, ... (gap j = p[j] - p[j-1]) set to f[i] times the local mean; f a number or a list."""
    f = [f] if np.isscalar(f) else list(f)
    lo, hi = max(1, j - W), j + W + len(f)
    g = np.diff(p[lo - 1:hi + 1]).copy(); m = g.mean(); t = j - lo
    span = g.sum(); others = np.ones(len(g), bool)
    for i, x in enumerate(f): g[t + i] = x * m; others[t + i] = False
    g[others] *= (span - g[~others].sum()) / g[others].sum()
    q = p.copy(); q[lo:hi + 1] = p[lo - 1] + np.cumsum(g); return q

def run(args):
    tag, pr, c, injs = args
    if isinstance(injs, np.ndarray): p = injs.copy()            # an explicit list of primes
    else:
        p = pr.copy()
        for j, f in injs: p = inject(p, j, f)
    K = len(c); r = int(c[0]); top = int((c > 0).sum()) + 3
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
    B = sum(mins) + B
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
    except MemoryError: return tag, None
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
        c2 = int(w[1])
        g1 = (p[rw] - p[rw - 1]) / lp[rw - 1]; g2 = (p[c2] - p[c2 - 1]) / lp[c2 - 1]
        out.append((E, AS, len(L2) - len(L1), g1, g2, rw, c2))
    return tag, out

if __name__ == '__main__':
    pr, c = setup(); r = int(c[0]); c2 = int(c[1])
    jobs = [('real', pr, c, [])]
    MODE = os.environ.get('HUN_MODE', 'gap')
    if MODE == 'gap':
        for f in (2, 3, 4, 6, 8, 12, 16):
            for o in range(-20, 21, 4):
                jobs.append((f'L1 f{f} o{o}', pr, c, [(r + o, f)]))
                jobs.append((f'L2 f{f} o{o}', pr, c, [(c2 + o, f)]))
                jobs.append((f'L12 f{f} o{o}', pr, c, [(r + o, f), (c2 + o, f)]))
    else:                                                          # clusters of close primes, plus a long gap at level 1
        for m in (3, 5, 8):
            for sc in (0.1, 0.25, 0.5):
                for f in (1, 4, 8):
                    for o in range(-16, 17, 8):
                        cl = [sc] * m
                        jobs.append((f'C2 m{m} s{sc} f{f} o{o}', pr, c, [(c2 + o, cl)] + ([(r + o, f)] if f > 1 else [])))
                        jobs.append((f'C1 m{m} s{sc} f{f} o{o}', pr, c, [(r + o - m, cl + [f])]))
                        jobs.append((f'C12 m{m} s{sc} f{f} o{o}', pr, c, [(c2 + o, cl), (r + o - m, cl + [f])]))
    t0 = time.time()
    with Pool(WK) as pool: res = pool.map(run, jobs)
    with open(OUT, 'w') as fo:
        fo.write('world\tE\tA_S\tdL\tg1\tg2\tr_w\tc2_w\n')
        for tag, out in res:
            for o in out or []: fo.write(tag + '\t' + '\t'.join(f'{x:.4f}' if isinstance(x, float) else str(x) for x in o) + '\n')
    skipped = sum(1 for _, o in res if o is None)
    allp = [(t, o) for t, out in res for o in (out or [])]
    fails = [(t, o) for t, o in allp if o[0] > o[1]]
    print(f'{X} digits: {len(jobs)} worlds ({skipped} over the size cap), {len(allp)} pairs, {len(fails)} with |E| > |A_S|, {time.time()-t0:.0f}s')
    real = [o for t, out in res if t == 'real' for o in (out or [])]
    print(f'  real primes: largest g1 {max(o[3] for o in real):.2f}, largest g2 {max(o[4] for o in real):.2f} (gaps / log p)')
    for t, o in sorted(fails, key=lambda x: x[1][1] - x[1][0])[:12]:
        print(f'  FAIL {t}: E {o[0]} A_S {o[1]} dL {o[2]}  g1 {o[3]:.2f} g2 {o[4]:.2f}')
