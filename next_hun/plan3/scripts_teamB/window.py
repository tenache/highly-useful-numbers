import sys, pickle, numpy as np
sys.path.insert(0, '.')
from common import C, dg, H, records
prof = {o['j']: o for o in pickle.load(open('profile2.pkl', 'rb'))}
R = [j for j in records() if dg[j] > 290]
tot = hcn = inL = 0; fails = []
allkeys = {C[i].tobytes(): i for i in range(C.shape[0])}
for a, b in zip(R[:-1], R[1:]):
    d = (C[b] - C[a]).astype(int)
    if not (d[0] == 1 and (d[1:] == 0).all()): continue
    D = C[:b + 1] - C[b]
    Lb = np.nonzero((D[:, 0] == 0) & (D <= 0).all(1))[0]          # L(n'): HCN with P' dominated by n'
    for i in Lb:
        v = C[i].copy(); v[0] -= 1; t = allkeys.get(v.tobytes())
        tot += 1
        if t is not None:
            hcn += 1
    fails.append(len(Lb))
print('h in L(n\') over pure steps:', tot, '| h/P\' is an HCN:', hcn, '(%.1f%%)' % (100 * hcn / tot))
