"""Double-drop active family: drop the two largest primes, add a, b, c next-in-line primes at levels 2, 3, 4
(a<=6, b<=4, c<=3, 1<=a+b+c<=8, product < P*P_prev). Exact counts from level differences."""
import sys, pickle, numpy as np
from multiprocessing import Pool
sys.path.insert(0, '.')
import common
C = common.C; LPR = common.LPR
def run(j):
    c = C[j].astype(int); r = c[0]
    D = C[:j + 1].astype(np.int32) - c
    ok = (D[:, 4:].max(1) <= 0) & (D[:, 0] <= 0)
    f = D[ok][:, :4]
    L2 = int(((f[:, 0] >= -1) & (f[:, 1:] <= 0).all(1)).sum())
    old = f[f[:, 0] <= -2]
    best = None
    for a in range(7):
        for b in range(5):
            for cc in range(4):
                if not 1 <= a + b + cc <= 8: continue
                if c[1] + a > r - 2 or c[2] + b > c[1] or c[3] + cc > c[2]: continue
                prim = list(range(c[1], c[1] + a)) + list(range(c[2], c[2] + b)) + list(range(c[3], c[3] + cc))
                if LPR[prim].sum() >= LPR[r - 1] + LPR[r - 2]: continue
                won = int(((old[:, 1] <= a) & (old[:, 2] <= b) & (old[:, 3] <= cc) & ((old[:, 1:] > 0).any(1))).sum())
                if best is None or won - L2 > best[0]: best = (won - L2, (a, b, cc))
    return j, best
if __name__ == '__main__':
    best_act = pickle.load(open('best_act.pkl', 'rb'))
    js = [j for j, g in best_act.items() if g < 0 and common.dg[j] > 960.6]
    with Pool(4) as p: res = p.map(run, js, chunksize=4)
    ok = [x for x in res if x[1] and x[1][0] >= 0]
    print('single-drop active fails 961-5200:', len(js), '| rescued by double-drop active:', len(ok))
    g = np.array([x[1][0] if x[1] else -999 for x in res])
    print('double-drop best gain on those: min', g.min(), 'median', np.median(g))
