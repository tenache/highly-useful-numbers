import sys, pickle, collections, numpy as np
sys.path.insert(0, '.')
from common import *
out = pickle.load(open('profile2.pkl', 'rb'))
def per_step(o, show=False):
    j = o['j']; c = C[j]; r = int(c[0])
    D = C[:j+1] - c
    res = {}
    for k, (q, a, N) in o['lv'].items():
        if N == 0: continue
        sel = (D[:, 0] <= -1) & (D <= 1).all(1) & ((D > 0).sum(1) == 1) & (D[:, k-1] == 1)
        idx = np.nonzero(sel)[0]
        cnt = collections.Counter(D[idx, 0].tolist())
        res[k] = (PR[q], N, len(cnt), min(cnt), dict(sorted(cnt.items())))
    lost = np.nonzero((D[:, 0] == 0) & (D <= 0).all(1))[0]
    # HCN count per c1 value in the last steps
    return res, len(lost)
for d0 in (963.9, 4860.6, 2952.8, 1869.5):
    o = min(out, key=lambda o: abs(o['dg'] - d0))
    res, L = per_step(o)
    print('== %.1f digits  L=%d  best=%d' % (o['dg'], L, o['best'][0]))
    for k, (q, N, nsteps, mn, cnt) in res.items():
        tail = list(cnt.items())[-8:]
        print('  level %2d q=%d N=%d over %d distinct c1 values (from %d): last steps %s' % (k, q, N, nsteps, mn, tail))
