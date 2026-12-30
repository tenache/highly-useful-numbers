import sys, pickle, numpy as np
sys.path.insert(0, '.')
from common import C, dg, H, records
prof = {o['j']: o for o in pickle.load(open('profile2.pkl', 'rb'))}
R = [j for j in records() if dg[j] > 290]
def gainS(o, S):
    return sum(v for T, v in o['pats'].items() if set(T) <= set(S)) - o['L']
res = []
for a, b in zip(R[:-1], R[1:]):
    d = (C[b] - C[a]).astype(int)
    if not (d[0] == 1 and (d[1:] == 0).all()): continue
    S = prof[a]['best'][2]
    ga = gainS(prof[a], S); gb = gainS(prof[b], S)
    Adelta = gb - ga + (prof[b]['L'] - prof[a]['L'])     # = sum_T A_T
    res.append((dg[b], ga, gb, prof[b]['L'] - prof[a]['L'], Adelta, prof[a]['hun']))
X = np.array(res, float)
print('pure steps:', len(X))
print('same-S gain decreases:', (X[:, 2] < X[:, 1]).sum())
nz = X[:, 3] > 0
print('steps with L up:', nz.sum(), '| of those, A_S >= dL:', (X[nz, 4] >= X[nz, 3]).sum())
print('min of (A_S - dL):', (X[:, 4] - X[:, 3]).min(), ' quantiles', np.quantile(X[:, 4] - X[:, 3], [0, .01, .05, .5]))
bad = X[X[:, 2] < X[:, 1]]
for r in bad[:10]: print('  %.1f gain %d -> %d dL %d A_S %d hun %d' % tuple(r))
