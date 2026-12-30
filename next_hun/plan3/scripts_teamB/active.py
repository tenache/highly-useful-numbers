"""All swaps of the active family at every HCN record >= 290 digits (or a given levels file):
add a, b, c next-in-line primes at levels 2, 3, 4 (each <= 3, 1 <= a+b+c <= 4, product < P), drop P.
won/lost counted exactly from level differences D = c(h) - c(n)."""
import sys, pickle, itertools, numpy as np
from multiprocessing import Pool
sys.path.insert(0, '.')
import common
C = None; PRl = common.PR; LPR = common.LPR
def init(path):
    global C
    C = np.ascontiguousarray(np.load(path)) if path else common.C
def gains(j):
    c = C[j].astype(int); r = c[0]
    D = C[:j + 1].astype(np.int32) - c
    rest = D[:, 4:].max(1) if D.shape[1] > 4 else np.zeros(len(D), int)
    ok = (rest <= 0) & (D[:, 0] <= 0)
    f = D[ok][:, :4]
    L = int(((f[:, 0] == 0) & (f[:, 1:] <= 0).all(1)).sum())
    old = f[f[:, 0] <= -1]
    out = {}
    for a in range(4):
        for b in range(4):
            for cc in range(4):
                if not 1 <= a + b + cc <= 4: continue
                if c[1] + a > r - 1 or c[2] + b > c[1] or c[3] + cc > c[2]: continue
                prim = list(range(c[1], c[1] + a)) + list(range(c[2], c[2] + b)) + list(range(c[3], c[3] + cc))
                if LPR[prim].sum() >= LPR[r - 1]: continue
                won = int(((old[:, 1] <= a) & (old[:, 2] <= b) & (old[:, 3] <= cc) & ((old[:, 1:] > 0).any(1))).sum())
                out[(a, b, cc)] = won - L
    return j, L, out
if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != '-' else None
    js = [int(x) for x in open(sys.argv[2]).read().split()] if len(sys.argv) > 2 else [j for j in common.records() if common.dg[j] > 290]
    with Pool(4, initializer=init, initargs=(path,)) as p: res = p.map(gains, js, chunksize=8)
    pickle.dump(res, open(sys.argv[3] if len(sys.argv) > 3 else 'active.pkl', 'wb'))
    print(len(res), 'records')
