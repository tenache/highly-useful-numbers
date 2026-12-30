"""Direct check at every record past lo digits whose step from the previous record is NOT pure (resets, flickers), plus the first record:
best swap with one next-in-line prime at each of <= 3 levels (size rule). Exact counts. Usage: nonpure.py lev h lo out"""
import sys, pickle, itertools, numpy as np
from collections import Counter
from multiprocessing import Pool
from gaptest import LPR
C = None
def init(p):
    global C; C = np.load(p, mmap_mode='r')
def best_at(b):
    c = np.asarray(C[b]).astype(np.int64); r = int(c[0]); K = len(c)
    D = np.asarray(C[:b + 1]).astype(np.int32) - c
    up = (D[:, 1:] <= 1).all(1); cap = (D[:, 1:] <= 0).all(1)
    L = int(((D[:, 0] == 0) & cap).sum())
    sel = up & ~cap & (D[:, 0] <= -1)
    U, cnt = np.unique(D[sel][:, 1:] == 1, axis=0, return_counts=True)
    pats = Counter({tuple(np.flatnonzero(row) + 2): int(v) for row, v in zip(U, cnt)})
    lev = [k for k in range(2, K + 1) if c[k - 1] < (c[k - 2] if k > 2 else r - 1)]
    best = (-10**9, None)
    for s in range(1, 4):
        for S in itertools.combinations(lev, s):
            if sum(LPR[c[k - 1]] for k in S) >= LPR[r - 1]: continue
            won = sum(v for p, v in pats.items() if set(p) <= set(S))
            if won - L > best[0]: best = (won - L, S)
    return b, L, best
if __name__ == '__main__':
    lev, hp, lo, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
    Cf = np.load(lev); h = np.load(hp)
    cum = np.concatenate([[0.], np.cumsum(LPR)]); dg = cum[Cf.astype(np.int64)].sum(1) / np.log(10)
    rec = []; m = -1
    for j in range(len(h)):
        if h[j] > m: m = h[j]; rec.append(j)
    e1 = np.zeros(Cf.shape[1], Cf.dtype); e1[0] = 1
    big = [i for i in range(1, len(rec)) if dg[rec[i]] > lo]
    todo = [rec[big[0]]] + [rec[i] for i in big[1:] if not (Cf[rec[i]] - Cf[rec[i - 1]] == e1).all()]
    kinds = Counter()
    for i in big[1:]:
        d = Cf[rec[i]].astype(int) - Cf[rec[i - 1]]
        kinds['pure' if (d == e1).all() else ('reset%d' % (np.flatnonzero(d)[0] + 1) if (d >= 0).all() and d.sum() == 1 else 'other')] += 1
    del Cf
    print('records past %g: %d | steps: %s | direct checks: %d' % (lo, len(big), dict(kinds), len(todo)), flush=True)
    with Pool(2, initializer=init, initargs=(lev,)) as p: res = p.map(best_at, todo, chunksize=2)
    neg = [(round(float(dg[b]), 1), g, S) for b, L, (g, S) in res if g < 0]
    print('ruled out by <= 3 single levels: %d of %d | min gain %d | failures: %s' % (sum(x[2][0] >= 0 for x in res), len(res), min(x[2][0] for x in res), neg[:20]))
    sizes = Counter(len(x[2][1]) for x in res); print('|S| of best:', dict(sizes))
    pickle.dump(res, open(out, 'wb'))
