"""Does squaring the next prime in line carry the win?  For every HCN record past 961 digits (exact, to 5,200):
  full  : best swap of 1-4 added primes from the first 15 and the level-raising primes (as terms.py)
  narrow: best swap whose added primes are the next 1-3 primes in line to be squared, plus any of 2, 3, 5 (at least one square)
  sq    : best swap that only squares the next 1-3 primes in line
Each with its won and lost.  Narrow conjecture: past some size the narrow swap never loses (gain >= 0).
python next_hun/certify/squares.py [cores]"""
import os, sys, itertools, numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
C = None
def init():
    global C; C = np.ascontiguousarray(np.load(os.path.join(HERE, 'levels.npy')))
PR = [2]
while len(PR) < 4000:
    k = PR[-1] + 1
    while any(k % p == 0 for p in PR if p * p <= k): k += 1
    PR.append(k)
LPR = np.log(np.array(PR, float))
def run(a):
    j, e, K = a; P = len(e) - 1; lp = LPR[P]
    cn = np.array([(e >= k).sum() for k in range(1, K + 1)], np.int16)
    fn = (C[:j + 1] <= cn).all(1)
    lev = [int((e >= k).sum()) for k in range(1, int(e.max()) + 2)]
    s0 = lev[1]                                     # index of the next prime in line to be squared
    full_q = sorted(set(range(min(P, 15))) | {lev[k - 1] for k in range(2, len(lev) + 1) if lev[k - 1] < P})
    sq_q = [q for q in (s0, s0 + 1, s0 + 2) if q < P and e[q] == 1]
    cache = {}
    def ev(S):
        if S in cache: return cache[S]
        v = e.copy(); v[P] -= 1
        for q in S: v[q] += 1
        w = np.minimum.accumulate(v); c = np.array([(w >= k).sum() for k in range(1, K + 1)], np.int16)
        fm = np.zeros(j + 1, bool); fm[:j] = (C[:j] <= c).all(1)
        cache[S] = (int((fm & ~fn).sum()), int((fn & ~fm).sum())); return cache[S]
    def best(qs, need=None):
        b = None
        for r in (1, 2, 3, 4):
            for S in itertools.combinations(qs, r):
                if need is not None and not (set(S) & need): continue
                if LPR[list(S)].sum() >= lp: continue
                won, lost = ev(S)
                if b is None or won - lost > b[0] - b[1]: b = (won, lost, tuple(PR[q] for q in S))
        return b or (0, 0, ())
    return j, best(full_q), best(sorted(set(sq_q) | {0, 1, 2}), set(sq_q)), best(sq_q), PR[s0]
if __name__ == '__main__':
    cores = int(sys.argv[1]) if len(sys.argv) > 1 else 21
    Z = np.load(os.path.join(REPO, 'study', 'hcn_table.npz')); M = Z['M']; dg = Z['dg']
    K = np.load(os.path.join(HERE, 'levels.npy')).shape[1]
    rows = [l.split('\t') for l in open(os.path.join(HERE, 'records.tsv')).read().split('\n')[1:] if l]
    js = [int(np.argmin(np.abs(dg - float(r[0])))) for r in rows if float(r[0]) > 960.6]
    tasks = [(j, M[j][:np.count_nonzero(M[j])].astype(np.int64), K) for j in js]
    with Pool(cores, initializer=init) as pool: out = sorted(pool.imap_unordered(run, tasks, chunksize=2))
    with open(os.path.join(HERE, 'squares.tsv'), 'w') as f:
        f.write('digits\tnext_square\tfull_gain\tfull_won\tlost\tfull_added\tnarrow_gain\tnarrow_won\tnarrow_added\tsq_gain\tsq_won\tsq_added\n')
        for j, fb, nb, sb, s0 in out:
            f.write('%.4f\t%d\t%d\t%d\t%d\t%s\t%d\t%d\t%s\t%d\t%d\t%s\n' % (dg[j], s0, fb[0]-fb[1], fb[0], fb[1], fb[2], nb[0]-nb[1], nb[0], nb[2], sb[0]-sb[1], sb[0], sb[2]))
    D = np.array([dg[j] for j, *_ in out]); G = {k: np.array([o[i][0] - o[i][1] for o in out]) for k, i in (('full', 1), ('narrow', 2), ('sq', 3))}
    for lo, hi in ((961, 1500), (1500, 2500), (2500, 3500), (3500, 4500), (4500, 5201)):
        s = (D >= lo) & (D < hi)
        if s.any(): print(f"{lo}-{hi}: {s.sum()} records | min gain full {G['full'][s].min()} narrow {G['narrow'][s].min()} squares only {G['sq'][s].min()} | narrow < 0: {(G['narrow'][s] < 0).sum()}  squares-only < 0: {(G['sq'][s] < 0).sum()}")
