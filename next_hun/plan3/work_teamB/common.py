import os, numpy as np
REPO = 'C:/nat/highly-useful-numbers'
CERT = REPO + '/next_hun/certify'
C = np.ascontiguousarray(np.load(CERT + '/levels.npy'))
Z = np.load(REPO + '/study/hcn_table.npz'); M = Z['M']; dg = Z['dg']
H = np.load(CERT + '/h.npy')
K = C.shape[1]
PR = [2]
while len(PR) < 4000:
    k = PR[-1] + 1
    while any(k % p == 0 for p in PR if p * p <= k): k += 1
    PR.append(k)
LPR = np.log(np.array(PR, float))
def records():
    rows = [l.split('\t') for l in open(CERT + '/records.tsv').read().split('\n')[1:] if l]
    return [int(np.argmin(np.abs(dg - float(r[0])))) for r in rows]
def exps(j):
    return M[j][:np.count_nonzero(M[j])].astype(np.int64)
def levels_of(v):
    w = np.minimum.accumulate(v)
    return np.array([(w >= k).sum() for k in range(1, K + 1)], np.int16)
def swap_levels(e, S):
    """S = tuple of prime indices added; drop P (last)."""
    v = e.copy(); P = len(e) - 1; v[P] -= 1
    for q in S: v[q] += 1
    return levels_of(v)
def lost_won(j, S):
    e = exps(j); cn = C[j]
    fn = (C[:j + 1] <= cn).all(1)
    c = swap_levels(e, S)
    fm = np.zeros(j + 1, bool); fm[:j] = (C[:j] <= c).all(1)
    return np.nonzero(fn & ~fm)[0], np.nonzero(fm & ~fn)[0], c
