import sys, pickle, collections, numpy as np
sys.path.insert(0, '.')
from multiprocessing import Pool
from common import *
out = pickle.load(open('profile2.pkl', 'rb'))
def run(o):
    j = o['j']; c = C[j]; D = C[:j+1] - c
    one = (D <= 1).all(1) & ((D[:, 1:] > 0).sum(1) == 1)
    res = []
    for k, (q, a, N) in o['lv'].items():
        Ak = int((one & (D[:, 0] == 0) & (D[:, k-1] == 1)).sum())          # current window: P in, exceed only at k
        sel = one & (D[:, 0] <= -1) & (D[:, k-1] == 1)
        cnt = collections.Counter(D[sel, 0].tolist())
        mu1 = cnt.get(-1, 0); s = len(cnt)
        res.append((k, PR[q], N, Ak, mu1, s, (o['tP'] - a) if a is not None else None))
    return o['dg'], o['L'], o['hun'], res
if __name__ == '__main__':
    sel = [o for o in out if o['dg'] > 290]
    with Pool(6) as p: R = p.map(run, sel, chunksize=4)
    pickle.dump(R, open('period.pkl', 'wb'))
    X = np.array([(r[3], r[4], r[2], r[5]) for d, L, h, rs in R for r in rs if r[2] > 0], float)   # Ak, mu1, N, s
    print('levels with N_k>0:', len(X))
    print('mu_1 == A_k exactly:', (X[:, 0] == X[:, 1]).mean().round(3), '| within factor 2:', ((X[:, 1] <= 2*X[:, 0]+1) & (X[:, 0] <= 2*X[:, 1]+1)).mean().round(3))
    print('A_k == 0 while N_k > 0:', (X[:, 0] == 0).mean().round(3))
    print('corr log(N) vs log(s*A+1):', np.corrcoef(np.log(X[:, 2]), np.log(X[:, 3]*X[:, 0]+1))[0, 1].round(3), ' log(N) vs log(s*mu1+1):', np.corrcoef(np.log(X[:, 2]), np.log(X[:, 3]*X[:, 1]+1))[0, 1].round(3))
    print('N/(s*mu1) quantiles:', np.quantile(X[X[:, 1] > 0, 2] / (X[X[:, 1] > 0, 3] * X[X[:, 1] > 0, 1]), [.05, .25, .5, .75, .95]).round(2))
