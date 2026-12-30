import numpy as np, itertools
from multiprocessing import Pool
R = 'C:/nat/highly-useful-numbers/'
D = np.load('shcn_map.npz'); isS = D['isS']; lg = D['lg']
C = None
def init():
    global C; C = np.ascontiguousarray(np.load(R + 'next_hun/certify/levels.npy'))
def run(j):
    c = C[j].astype(np.int32); K = len(c)
    n1 = c[0]
    fn = (C[:j+1] <= c).all(1)
    lost = int((fn & (C[:j+1, 0] == n1)).sum())
    out = {}
    # single-level raises: level k (1-based) adds prime index c[k-1] (next in line)
    for k in range(2, K + 1):
        q = c[k-1]
        if q >= n1 - 1: continue
        cm = c.copy(); cm[0] -= 1; cm[k-1] += 1
        # validity: levels nonincreasing
        if not all(cm[t] >= cm[t+1] for t in range(K-1)): continue
        fm = (C[:j] <= cm).all(1)
        won = int((fm & ~fn[:j]).sum())
        out[k] = won
    return j, lost, out
if __name__ == '__main__':
    js = [j for j in np.nonzero(isS)[0] if lg[j] > 100]
    with Pool(6, initializer=init) as p: res = sorted(p.map(run, js, chunksize=4))
    import pickle; pickle.dump(res, open('shcn_swap.pkl', 'wb'))
    lost = np.array([r[1] for r in res]); dgs = np.array([lg[r[0]] for r in res])
    print('SHCN', len(res), 'lost min/median/max', lost.min(), np.median(lost), lost.max())
    # best single
    best = np.array([max(r[2].values()) - r[1] for r in res])
    print('best single-level gain: min', best.min(), 'median', np.median(best))
    # top level (prime 2) and level 2 (next square)
    for name, f in (('top (2)', lambda c: max(c)), ('level2', lambda c: 2)):
        g = []
        for r in res:
            ks = sorted(r[2]); k = f(ks)
            g.append(r[2].get(k, -10**9) - r[1])
        g = np.array(g); print(name, 'gain min', g.min(), 'median', np.median(g), 'fails', (g < 0).sum())
    # per-level: fraction where it works
    for k in range(2, 24):
        g = np.array([r[2][k] - r[1] for r in res if k in r[2]])
        if len(g): print('level', k, 'n', len(g), 'fails', (g < 0).sum(), 'min', g.min())
    for lo, hi in ((100,300),(300,1000),(1000,2000),(2000,3500),(3500,5300)):
        s = (dgs>=lo)&(dgs<hi)
        print(lo,hi,'lost median', np.median(lost[s]), 'max', lost[s].max(), 'best gain min', best[s].min())
