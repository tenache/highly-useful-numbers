"""Profile for every HCN record from 100 digits: L, singles N_k, multis, ages, known HUN flag, best gain (|S|<=4, size rule)."""
import sys, pickle, itertools, numpy as np
sys.path.insert(0, '.')
from multiprocessing import Pool
from common import *
rows = [l.split('\t') for l in open(CERT + '/records.tsv').read().split('\n')[1:] if l]
HUNF = {int(np.argmin(np.abs(dg - float(r[0])))): int(r[4]) for r in rows}
def run(j):
    e = exps(j); P = len(e) - 1; c = C[j]; r = int(c[0])
    D = C[:j + 1] - c
    L = int(((D[:, 0] == 0) & (D <= 0).all(1)).sum())
    sel = (D[:, 0] <= -1) & (D <= 1).all(1)
    Dp = D[sel] > 0; npos = Dp.sum(1)
    pats = {}
    for row in Dp[(npos >= 1) & (npos <= 4)]:
        T = tuple((np.nonzero(row)[0] + 1).tolist()); pats[T] = pats.get(T, 0) + 1
    tP = int(np.argmax(C[:j + 1, 0] >= r))
    lv = {}
    for k in range(2, int(e.max()) + 2):
        q = int(c[k - 1])
        if q >= P: continue
        hit = np.nonzero(C[:j + 1, k - 1] >= c[k - 1] + 1)[0]
        lv[k] = (q, int(hit[0]) if len(hit) else None, pats.get((k,), 0))
    # best gain over level sets S (|S|<=4) with sum log q_k < log P; won = sum_{T subset S} N_T
    ks = sorted(lv); best = None
    for rr in (1, 2, 3, 4):
        for S in itertools.combinations(ks, rr):
            qs = [lv[k][0] for k in S]
            # levels with the same next prime need consecutive plateau; allow only distinct primes or accept (rare)
            if LPR[qs].sum() >= LPR[P]: continue
            won = sum(v for T, v in pats.items() if set(T) <= set(S))
            if best is None or won - L > best[0]: best = (won - L, won, S)
    return dict(j=j, dg=float(dg[j]), L=L, pats=pats, tP=tP, lv=lv, P=P, hun=HUNF.get(j, 0), best=best)
if __name__ == '__main__':
    R = [j for j in records() if dg[j] > 100]
    with Pool(6) as p: out = p.map(run, R, chunksize=4)
    pickle.dump(out, open('profile2.pkl', 'wb'))
    print(len(out), 'records,', sum(o['hun'] for o in out), 'HUN')
