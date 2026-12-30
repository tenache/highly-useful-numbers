import sys, pickle, itertools, collections, numpy as np
sys.path.insert(0, '.')
from common import C, dg, records, PR, LPR
prof = {o['j']: o for o in pickle.load(open('profile2.pkl', 'rb'))}
R = [j for j in records() if dg[j] > 290]
def gains(o, rmax=4):
    P = o['P']; ks = sorted(o['lv']); G = []
    for r in range(1, rmax + 1):
        for S in itertools.combinations(ks, r):
            if LPR[[o['lv'][k][0] for k in S]].sum() >= LPR[P]: continue
            G.append((set(S), sum(v for T, v in o['pats'].items() if set(T) <= set(S)) - o['L']))
    return G
rows = []
for a, b in zip(R[:-1], R[1:]):
    d = (C[b] - C[a]).astype(int)
    nz = [(k + 1, int(v)) for k, v in enumerate(d) if v != 0]
    if not (len(nz) == 1 and nz[0][1] == 1 and nz[0][0] >= 2): continue
    k = nz[0][0]
    D = C[:b + 1] - C[a]
    Akr = int(((D[:, 0] == 0) & (D[:, k-1] == 1) & (D <= 1).all(1) & ((D[:, 1:] > 0).sum(1) == 1)).sum())
    G = gains(prof[a])
    rob = max([g for S, g in G if k not in S] + [-10**9])
    rows.append((dg[b], k, PR[int(C[a][k-1])], rob, Akr, prof[a]['best'][0], prof[b]['best'][0], prof[b]['hun'], prof[a]['hun']))
X = np.array(rows, float)
print('single-level increases:', len(X))
for lo, hi in ((290, 962), (962, 5201)):
    s = (X[:, 0] >= lo) & (X[:, 0] < hi)
    okr = X[s, 3] >= X[s, 4]
    print('%d-%d: %d resets | predecessor robust w.r.t. reset level (gain avoiding k >= A_k^(r)): %d | gain after reset >= 0: %d' % (lo, hi, s.sum(), okr.sum(), (X[s, 6] >= 0).sum()))
    for r in X[s][~okr][:12]: print('   %.1f level %d (q=%d) robust %d A %d | best before %d after %d | HUN after %d' % tuple(r[:8]))
