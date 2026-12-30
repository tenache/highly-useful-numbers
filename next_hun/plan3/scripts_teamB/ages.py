import sys, pickle, numpy as np
sys.path.insert(0, '.')
from common import *
out = pickle.load(open('profile.pkl', 'rb'))
T = [l.split('\t') for l in open(CERT+'/terms.tsv').read().split('\n')[1:] if l]
td = {int(np.argmin(np.abs(dg-float(r[0])))): r for r in T}
rows = []
for j, L, pats, many in out:
    c = C[j]; r = int(c[0]); e = exps(j)
    tP = int(np.argmax(C[:j+1, 0] >= r))               # first HCN index with c_1 >= r
    # first index at which the level vector is >= c_1 = r and then never... keep simple
    rec = {'j': j, 'dg': dg[j], 'L': L, 'tP': tP, 'ageP': j - tP, 'gain': int(td[j][4]), 'won': int(td[j][2])}
    lv = {}
    for k in range(2, int(e.max()) + 2):
        q = int(c[k-1])                                # index of next prime in line at level k
        if q >= len(e) - 1: continue
        hit = np.nonzero(C[:j+1, k-1] >= c[k-1] + 1)[0]
        ak = int(hit[0]) if len(hit) else None
        lv[k] = (PR[q], ak, pats.get((k,), 0), float(np.log(1+1/k)/LPR[q]))
    rec['lv'] = lv; rec['epsP'] = float(np.log(2)/LPR[len(e)-1])
    rows.append(rec)
pickle.dump(rows, open('ages.pkl', 'wb'))
# correlation: N_k vs (tP - a_k)^+ for all levels
X = []; Y = []
for rc in rows:
    for k, (q, ak, Nk, ek) in rc['lv'].items():
        lead = (rc['tP'] - ak) if ak is not None else -1
        X.append(lead); Y.append(Nk)
X = np.array(X); Y = np.array(Y)
print('pairs', len(X))
print('N_k > 0 with no old entry (a_k None or a_k >= tP):', ((Y > 0) & (X <= 0)).sum(), ' of N_k>0:', (Y > 0).sum())
print('N_k == 0 with old entry lead>0:', ((Y == 0) & (X > 0)).sum(), ' of lead>0:', (X > 0).sum())
pos = (X > 0) & (Y > 0)
print('log-log slope N_k vs lead:', np.polyfit(np.log(X[pos]), np.log(Y[pos]), 1), 'corr', np.corrcoef(np.log(X[pos]), np.log(Y[pos]))[0,1])
print('ratio N_k/lead quantiles', np.quantile(Y[pos]/X[pos], [.05,.25,.5,.75,.95]))
A = np.array([rc['ageP'] for rc in rows]); Ls = np.array([rc['L'] for rc in rows])
print('L/ageP quantiles', np.quantile(Ls/A, [.05,.25,.5,.75,.95]), 'corr log', np.corrcoef(np.log(A), np.log(Ls))[0,1])
