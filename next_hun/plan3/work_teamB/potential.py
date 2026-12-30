import sys, pickle, itertools, numpy as np
sys.path.insert(0, '.')
from common import *
out = {round(o['dg'], 4): o for o in pickle.load(open('profile2.pkl', 'rb'))}
R = pickle.load(open('period.pkl', 'rb'))
rows = []
for d, L, hun, rs in R:
    o = out[round(d, 4)]; r = int(C[o['j']][0]); P = o['P']
    sk = {}
    for (k, q, N, Ak, mu1, s, lead) in rs:
        a = o['lv'][k][1]
        sk[k] = (r - int(C[a][0])) if (a is not None and C[a][0] < r) else 0
    A = {k: Ak for (k, q, N, Ak, mu1, s, lead) in rs}
    best = 0
    ks = list(A)
    for rr in (1, 2):
        for S in itertools.combinations(ks, rr):
            if LPR[[o['lv'][k][0] for k in S]].sum() >= LPR[P]: continue
            best = max(best, sum(sk[k] * A[k] for k in S))
    rows.append((d, hun, L, best, o['best'][0]))
A = np.array(rows, float)
s = A[:, 0] > 290
pred = A[:, 3] >= A[:, 2]; act = A[:, 4] >= 0
print('records >290:', s.sum(), ' HUN:', int(A[s, 1].sum()))
print('potential (s_k*A_k, |S|<=2) predicts ruled-out:', (pred & s).sum(), ' actual ruled-out:', (act & s).sum())
print('agreement:', ((pred == act) & s).sum(), '/', s.sum())
print('HUN predicted HUN:', ((~pred) & (A[:, 1] == 1) & s).sum(), '/', int(A[s, 1].sum()), '| non-HUN predicted HUN:', ((~pred) & (A[:, 1] == 0) & s).sum())
r = A[s, 3] / A[s, 2]; g = (A[s, 4] + A[s, 2]) / A[s, 2]
print('spearman(potential/L, (gain+L)/L):', round(__import__('scipy.stats', fromlist=['x']).spearmanr(r, g).correlation, 3))
