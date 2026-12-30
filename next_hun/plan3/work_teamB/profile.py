"""Per HCN record j (past 960 digits): L = #HCN with D_1 = 0, D <= 0 (lost: use P, divide n),
N_T = #HCN with D_1 <= -1, D <= 1, positive set exactly T (exceed n by exactly one at levels T).
D = c(h) - c(n). Gain of swap S = sum_{T subset S} N_T - L (if prod q_k < P)."""
import sys, pickle, numpy as np
sys.path.insert(0, '.')
from multiprocessing import Pool
from common import *
def run(j):
    D = C[:j + 1] - C[j]
    L = int(((D[:, 0] == 0) & (D <= 0).all(1)).sum())
    sel = (D[:, 0] <= -1) & (D <= 1).all(1)
    Dp = D[sel] > 0
    npos = Dp.sum(1)
    keep = (npos >= 1) & (npos <= 4)
    pats = {}
    for row in Dp[keep]:
        T = tuple((np.nonzero(row)[0] + 1).tolist())
        pats[T] = pats.get(T, 0) + 1
    # also: >4 positive count
    many = int((npos > 4).sum())
    return j, L, pats, many
if __name__ == '__main__':
    R = [j for j in records() if dg[j] > 960.6]
    with Pool(6) as p: out = p.map(run, R, chunksize=4)
    pickle.dump(out, open('profile.pkl', 'wb'))
    print(len(out))
