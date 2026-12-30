import sys, pickle, numpy as np
sys.path.insert(0, '.')
from common import *
out = pickle.load(open('profile2.pkl', 'rb'))
T = {}
for o in out:
    j = o['j']; c = C[j]; P = o['P']; e = exps(j)
    epsP = np.log(2) / LPR[P]; step = epsP - np.log(2) / LPR[P + 1]
    ins = []; outs = []
    for k in range(2, int(e.max()) + 2):
        if c[k-1] >= 1: ins.append((np.log(1+1/k) / LPR[c[k-1]-1], k, PR[c[k-1]-1]))
        if c[k-1] < P: outs.append((np.log(1+1/k) / LPR[c[k-1]], k, PR[c[k-1]]))
    # spread of in-frontier just above eps_n: count in-pairs within 1 P-step... use units of P-steps rel. eps_P
    zin = sorted(((x - epsP) / step, k, p) for x, k, p in ins)
    zout = sorted(((x - epsP) / step, k, p) for x, k, p in outs)
    T[j] = (o['dg'], o['best'][0], o['L'], o['hun'], zin, zout)
pickle.dump(T, open('frontier.pkl', 'wb'))
# statistic 1: min over cheap levels (k<=4 or q<=7) of in-age; statistic 2: number of in-pairs with z < 5 (recent)
rows = []
for j, (d, g, L, hun, zin, zout) in T.items():
    recent = sum(1 for z, k, p in zin if z < 3)
    overdue = sum(1 for z, k, p in zout if z > -3)
    minin = min(z for z, k, p in zin)
    maxout = max(z for z, k, p in zout)
    rows.append((d, g, L, hun, recent, overdue, minin, maxout))
A = np.array(rows)
s = A[:, 0] > 290
print('records >290:', s.sum())
from scipy.stats import spearmanr
for name, col in (('#in-pairs within 3 P-steps of P', 4), ('#out-pairs within 3 P-steps', 5), ('min in z', 6), ('max out z', 7)):
    print('%-35s spearman with gain/L: %.3f' % (name, spearmanr(A[s, col], A[s, 1] / A[s, 2]).correlation))
calm = s & (A[:, 1] / A[:, 2] < 0.5)
print('calm or HUN records (gain < L/2):', calm.sum(), ' mean recent', A[calm, 4].mean(), 'vs others', A[s & ~calm, 4].mean())
print('  mean overdue', A[calm, 5].mean(), 'vs others', A[s & ~calm, 5].mean())
