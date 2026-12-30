"""Round 4 (a): independent benefit spectrum on the exact table to 22,002 digits.
SHCN chain from critical values eps_{p,k} = log(1+1/k)/log p (descending); each SHCN located in the HCN table by its level vector.
For each interval S_i -> S_{i+1} at eps_i (its critical value): every HCN A_j between them (all rows, the table is complete),
 ben_j = eps_i*log(A_j/S_i) - log(d(A_j)/d(S_i))  (>= 0 is checked),  B_i = max_j ben_j,
 L2_j = sum over primes squared in A_j beyond S_i's level 2 of (eps_i*log p - log 3/2),  L2max_i = max_j L2_j.
Output: far/spec22k.npz with per-interval arrays."""
import numpy as np, heapq, sys
from gaptest import PR, LPR
C = np.load('far/lev22000.npy'); K = C.shape[1]
cum = np.concatenate([[0.], np.cumsum(LPR)])
lnA = cum[C.astype(np.int64)].sum(1); dg = lnA / np.log(10)
w = np.log((np.arange(1, K + 1) + 1) / np.arange(1, K + 1))
lnd = C.astype(float) @ w
key = {C[i].tobytes(): i for i in range(len(C))}
eps_min = np.log(2) / np.log(PR[C[-1, 0] - 1] * 1.05)          # a bit below the last row's level-1 threshold
# all critical values above eps_min
cv = []
for k in range(1, K + 1):
    wk = np.log(1 + 1 / k)
    for j in range(len(PR)):
        e = wk / LPR[j]
        if e < eps_min: break
        cv.append((e, j, k))
cv.sort(key=lambda t: -t[0])
lev = np.zeros(K, np.int16); chain = [(np.inf, 0, 0, key.get(lev.tobytes(), -1))]
bad = 0
for e, j, k in cv:
    if lev[k - 1] != j: bad += 1
    lev[k - 1] += 1
    r = key.get(lev.tobytes(), -1)
    if r < 0: break
    chain.append((e, j, k, r))
print('SHCN found in table:', len(chain), '| last at %.1f digits | order inconsistencies %d' % (dg[chain[-1][3]], bad))
out = dict(eps=[], dg=[], a=[], b=[], k=[], M=[], B=[], L2=[], minben=[], jB=[], c2gain=[])
for (e0, _, _, a), (e1, j1, k1, b) in zip(chain[:-1], chain[1:]):
    if a < 0 or dg[a] < 990: continue
    eps = e1                                   # both S_i (row a) and S_{i+1} (row b) optimal at eps = e1
    ben = eps * (lnA[a:b + 1] - lnA[a]) - (lnd[a:b + 1] - lnd[a])
    c2a = int(C[a, 1]); c2 = C[a:b + 1, 1].astype(np.int64)
    l2pref = np.concatenate([[0.], np.cumsum(eps * LPR - np.log(1.5))])
    L2 = np.where(c2 > c2a, l2pref[np.maximum(c2, c2a)] - l2pref[c2a], 0.)
    out['eps'].append(eps); out['dg'].append(dg[a]); out['a'].append(a); out['b'].append(b); out['k'].append(k1)
    out['M'].append(b - a); out['B'].append(ben.max()); out['L2'].append(L2.max()); out['minben'].append(ben.min())
    out['jB'].append(a + int(ben.argmax())); out['c2gain'].append(int(c2.max() - c2a))
out = {kk: np.array(v) for kk, v in out.items()}
print('intervals from 990 digits:', len(out['B']), '| min benefit over all HCN (should be ~0, >= -1e-9): %.3g' % out['minben'].min())
np.savez('far/spec22k.npz', **out)
