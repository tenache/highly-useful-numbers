import sys, numpy as np
sys.path.insert(0, '.')
from common import C, dg, records, PR, LPR, K
logd = C.astype(float) @ np.log((np.arange(1, K + 1) + 1) / np.arange(1, K + 1))
ln10 = np.log(10)
allkeys = {C[i].tobytes(): i for i in range(C.shape[0])}
R = [j for j in records() if dg[j] > 290]
n_all = n_E = flag_E = flag_nonE = viol = 0
for a, b in zip(R[:-1], R[1:]):
    d = (C[b] - C[a]).astype(int)
    if not (d[0] == 1 and (d[1:] == 0).all()): continue
    D = C[:b + 1] - C[b]
    Lb = np.nonzero((D[:, 0] == 0) & (D <= 0).all(1))[0]
    lP = LPR[int(C[b][0]) - 1]                                 # log P'
    for i in Lb:
        v = C[i].copy(); v[0] -= 1
        isH = allkeys.get(v.tobytes()) is not None
        x = dg[i] * ln10 - 2 * lP                              # log(h / P'^2)
        t = np.searchsorted(dg * ln10, x, side='right') - 1     # largest HCN <= h/P'^2
        Dx = logd[t] if t >= 0 else 0.0
        crit = Dx < logd[i] - np.log(4) - 1e-9                  # D(h/P'^2) < d(h)/4  => h/P' is HCN
        n_all += 1; n_E += (not isH)
        if crit and not isH: viol += 1
        if not crit: flag_E += (not isH); flag_nonE += isH
print('h in L(n\'):', n_all, '| exceptions E:', n_E)
print('criterion D(h/P\'^2) < d(h)/4 holds but h/P\' not HCN (would contradict the lemma):', viol)
print('criterion fails (flagged):', flag_E + flag_nonE, '= E', flag_E, '+ harmless', flag_nonE)
