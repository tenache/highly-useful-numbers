import sys, pickle, collections, numpy as np
sys.path.insert(0, '.')
from common import C, dg, H, records, PR
R = [j for j in records() if dg[j] > 290]
allkeys = {C[i].tobytes(): i for i in range(C.shape[0])}
shown = 0; fix = collections.Counter(); tot = 0
for a, b in zip(R[:-1], R[1:]):
    d = (C[b] - C[a]).astype(int)
    if not (d[0] == 1 and (d[1:] == 0).all()): continue
    D = C[:b + 1] - C[b]
    Lb = np.nonzero((D[:, 0] == 0) & (D <= 0).all(1))[0]
    for i in Lb:
        v = C[i].copy(); v[0] -= 1
        if allkeys.get(v.tobytes()) is not None: continue
        tot += 1
        # try moves: v + e_k (k>=2) and v - e_j + e_k
        found = []
        K = len(v)
        for k in range(1, K):
            w = v.copy(); w[k] += 1
            if allkeys.get(w.tobytes()) is not None: found.append(('+%d' % (k + 1)))
        for j in range(1, K):
            w = v.copy(); w[j] -= 1
            if (w >= 0).all() and allkeys.get(w.tobytes()) is not None: found.append(('-%d' % (j + 1)))
        fix[tuple(sorted(set(x[0] for x in found)))] += 1
        if shown < 6:
            print('%.1f: h idx %d (%.2f dg) delta vs n %s | h/P\' levels not HCN; HCN at %s' % (dg[b], i, dg[i], (C[i] - C[b])[:22].tolist(), found[:6]))
            # neighbouring HCN in sequence
            shown += 1
print('exceptions', tot, '| neighbour moves that land on an HCN:', fix.most_common())
