import sys, pickle, collections, numpy as np
sys.path.insert(0, '.')
from common import C, dg, H, records, PR
prof = {o['j']: o for o in pickle.load(open('profile2.pkl', 'rb'))}
R = [j for j in records() if dg[j] > 290]
allkeys = {C[i].tobytes(): i for i in range(C.shape[0])}
steps = []; Ecount = collections.Counter(); kinds = collections.Counter()
for a, b in zip(R[:-1], R[1:]):
    d = (C[b] - C[a]).astype(int)
    if not (d[0] == 1 and (d[1:] == 0).all()): continue
    D = C[:b + 1] - C[b]
    Lb = np.nonzero((D[:, 0] == 0) & (D <= 0).all(1))[0]
    Da = C[:a + 1] - C[a]
    La = set(np.nonzero((Da[:, 0] == 0) & (Da <= 0).all(1))[0].tolist())
    img = set(); E = []
    for i in Lb:
        v = C[i].copy(); v[0] -= 1; t = allkeys.get(v.tobytes())
        if t is None: E.append(i)
        else: img.add(t); assert t in La, (dg[b], i, t)
    free = La - img
    S = prof[a]['best'][2]
    AS = sum(v for T, v in prof[b]['pats'].items() if set(T) <= set(S)) - sum(v for T, v in prof[a]['pats'].items() if set(T) <= set(S))
    # for exceptions: what is the HCN-ness of nearby vectors?
    for i in E:
        v = C[i].copy(); v[0] -= 1
        # nearest HCN below v (dominated) with c1 = r: count candidates
        kinds['exception at levels differing'] += 1
    steps.append((dg[b], len(Lb), len(La), len(E), len(free), AS, len(Lb) - len(La)))
X = np.array(steps, float)
print('pure steps', len(X), '| steps with exceptions', (X[:, 3] > 0).sum(), '| max exceptions in a step', X[:, 3].max())
print('steps where exceptions exceed unused L(n) (free):', (X[:, 3] > X[:, 4]).sum(), '| of those A_S covers the rest:', ((X[:, 3] > X[:, 4]) & (X[:, 3] - X[:, 4] <= X[:, 5])).sum())
print('min A_S over steps with exceptions > free:', X[X[:, 3] > X[:, 4], 5].min() if (X[:, 3] > X[:, 4]).any() else None)
print('digits of steps with exceptions:', sorted(set(int(x) for x in X[X[:, 3] > 0, 0]))[:40])
