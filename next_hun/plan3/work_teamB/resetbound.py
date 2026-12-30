"""At non-pure record transitions n -> n': for the best swap S at n, compare gain_S(n') with gain_S(n).
Single-level increase c(n') = c(n) + e_k, k not in S: proved bound gain_S(n') >= gain_S(n) - A_k^(r),
A_k^(r) = #HCN with c_1 = r (uses P) exceeding n exactly at level k by one (plus those also exceeding inside S)."""
import sys, pickle, collections, numpy as np
sys.path.insert(0, '.')
from common import C, dg, records, PR
prof = {o['j']: o for o in pickle.load(open('profile2.pkl', 'rb'))}
R = [j for j in records() if dg[j] > 290]
def gainS(o, S): return sum(v for T, v in o['pats'].items() if set(T) <= set(S)) - o['L']
stats = collections.Counter(); viol = []; drops = []
for a, b in zip(R[:-1], R[1:]):
    d = (C[b] - C[a]).astype(int)
    nz = [(k + 1, int(v)) for k, v in enumerate(d) if v != 0]
    if not (len(nz) == 1 and nz[0][1] == 1 and nz[0][0] >= 2): continue
    k = nz[0][0]; S = prof[a]['best'][2]
    stats['single-level increase'] += 1
    if k in S: stats['reset level in best S'] += 1; continue
    D = C[:b + 1] - C[a]
    Akr = int(((D[:, 0] == 0) & (D[:, k-1] == 1) & (D <= 1).all(1) & ((D[:, 1:] > 0).sum(1) >= 1) &
               np.all((D[:, 1:] <= 0) | np.isin(np.arange(2, D.shape[1] + 1), list(S) + [k])[None, :], axis=1)).sum())
    ga = gainS(prof[a], S); gb = gainS(prof[b], S) if all(x in prof[b]['lv'] for x in S) else None
    if gb is None: stats['S not admissible after'] += 1; continue
    stats['checked'] += 1; drops.append((ga - gb, Akr))
    if gb < ga - Akr: viol.append((round(dg[b], 1), k, S, ga, gb, Akr))
print(dict(stats)); print('violations of gain_S(n\') >= gain_S(n) - A_k^(r):', len(viol), viol[:5])
X = np.array(drops, float)
if len(X): print('drop vs A_k^(r): max drop', X[:, 0].max(), '| max A', X[:, 1].max(), '| median A', np.median(X[:, 1]))
