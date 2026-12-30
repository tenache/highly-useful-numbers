import sys, pickle, numpy as np
sys.path.insert(0, '.')
from common import *
out = pickle.load(open('profile2.pkl', 'rb'))
PRa = np.array(PR, float)
def pi_le(x):  # number of primes <= x (x up to PR[-1])
    return int(np.searchsorted(PRa, x, side='right'))
res = []
for o in out:
    j = o['j']; P = o['P']; epsP = np.log(2) / LPR[P]
    for k, (q, a, N) in o['lv'].items():
        ek = np.log(1 + 1/k) / LPR[q]
        # level-1 steps between: primes p with ek >= log2/log p >= epsP  <=>  2^(1/ek) <= p <= P
        lam = (P + 1) - pi_le(2 ** (1 / ek) - 1e-9) if ek > epsP else -((pi_le(2 ** (1 / ek)) - (P + 1)))
        lead = (o['tP'] - a) if a is not None else -10**6
        res.append((o['dg'], k, PR[q], lam, lead, N, o['hun']))
R = np.array([(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) for r in res], float)
lam = R[:, 3]; lead = R[:, 4]; N = R[:, 5]
print('pairs', len(R))
print('SHCN-order lead lam>0 (q_k^k due before P):', (lam > 0).sum(), '| of those N_k>0:', ((lam > 0) & (N > 0)).sum())
print('lam<=0 but N_k>0 (pair appeared early, within window):', ((lam <= 0) & (N > 0)).sum())
for lo, hi in ((-50, -10), (-10, -3), (-3, 0), (0, 1), (1, 3), (3, 10), (10, 50), (50, 1000)):
    s = (lam > lo) & (lam <= hi)
    if s.any(): print('lam in (%d,%d]: %5d pairs, N>0 %5.1f%%, median N %.0f, median N/max(lam,1) %.2f' % (lo, hi, s.sum(), 100*(N[s] > 0).mean(), np.median(N[s]), np.median(N[s] / np.maximum(lam[s], 1))))
pickle.dump(res, open('neartie.pkl', 'wb'))
