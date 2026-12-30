"""Same-swap inheritance on pure steps n -> n' = nP' where L grows (the only steps where Delta_S can drop, by (A4)).
S = best set of <= 3 single levels at n (one next-in-line prime each, size rule). Check Delta_S(n') >= 0 and |A_S| >= dL."""
import sys, pickle, itertools, numpy as np
from collections import Counter
from multiprocessing import Pool
from gaptest import LPR
C = None
def init(p):
    global C; C = np.load(p, mmap_mode='r')
def one(ab):
    a, b = ab
    c = np.asarray(C[a]).astype(np.int64); r = int(c[0]); K = len(c)
    D = np.asarray(C[:b + 1]).astype(np.int32) - c
    up = (D[:, 1:] <= 1).all(1); cap = (D[:, 1:] <= 0).all(1)
    L0 = int(((D[:, 0] == 0) & cap).sum()); L1 = int(((D[:, 0] == 1) & cap).sum())
    if L1 <= L0: return a, b, L0, L1, None
    sel = up & ~cap & (D[:, 0] <= 0)
    U, cnt = np.unique(np.hstack([(D[sel][:, :1] <= -1), D[sel][:, 1:] == 1]), axis=0, return_counts=True)
    p0 = Counter(); pA = Counter()
    for row, v in zip(U, cnt):
        (p0 if row[0] else pA)[tuple(np.flatnonzero(row[1:]) + 2)] += int(v)
    lev = [k for k in range(2, K + 1) if c[k - 1] < (c[k - 2] if k > 2 else r - 1)]
    best = None
    for s in range(1, 4):
        for S in itertools.combinations(lev, s):
            if sum(LPR[c[k - 1]] for k in S) >= LPR[r - 1]: continue
            w0 = sum(v for p, v in p0.items() if set(p) <= set(S)); wA = sum(v for p, v in pA.items() if set(p) <= set(S))
            if best is None or w0 - L0 > best[0]: best = (w0 - L0, w0 + wA - L1, wA, S)
    return a, b, L0, L1, best
if __name__ == '__main__':
    lev, hp, lo, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
    Cf = np.load(lev); h = np.load(hp)
    cum = np.concatenate([[0.], np.cumsum(LPR)]); dg = cum[Cf.astype(np.int64)].sum(1) / np.log(10)
    rec = []; m = -1
    for j in range(len(h)):
        if h[j] > m: m = h[j]; rec.append(j)
    e1 = np.zeros(Cf.shape[1], Cf.dtype); e1[0] = 1
    steps = [(a, b) for a, b in zip(rec[:-1], rec[1:]) if dg[a] > lo and (Cf[b] - Cf[a] == e1).all()]
    # L grows iff some HCN with c1 = r+1, levels <= c(n) is new: compute cheaply via counts
    del Cf
    with Pool(2, initializer=init, initargs=(lev,)) as p: res = p.map(one, steps, chunksize=4)
    grow = [x for x in res if x[4] is not None]
    print('pure steps past %g digits: %d | L grows on %d' % (lo, len(res), len(grow)))
    print('at L-growth steps, best Delta_S(n) >= 0 on all:', all(x[4][0] >= 0 for x in grow), '| min best Delta_S(n): %d' % min(x[4][0] for x in grow))
    print('same S at n\': Delta_S(n\') >= 0 on all:', all(x[4][1] >= 0 for x in grow), '| min %d' % min(x[4][1] for x in grow))
    print('|A_S| >= dL (Delta_S does not drop) on %d of %d L-growth steps; min (|A_S| - dL) = %d' % (sum(x[4][2] >= x[3] - x[2] for x in grow), len(grow), min(x[4][2] - (x[3] - x[2]) for x in grow)))
    print('min Delta_S(n) - dL over L-growth steps (Corollary A slack): %d' % min(x[4][0] - (x[3] - x[2]) for x in grow))
    pickle.dump(res, open(out, 'wb'))
