"""For every HCN record past 961 digits: the best 1-4 box swap (full search, no early exit) split into its two
terms, lost (HCN dividing n but not m: the ones that need P's box) and won (HCN dividing m but not n).
A proof for all sizes needs won - lost >= 0 for every record; this shows how each term grows with size.
Run after certify.py: python next_hun/certify/terms.py [cores]"""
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
def run(a):
    j, e, K = a; P = len(e) - 1; lp = np.log(PR[P])
    cn = np.array([(e >= k).sum() for k in range(1, K + 1)], np.int16)
    fn = (C[:j + 1] <= cn).all(1)
    lev = [int((e >= k).sum()) for k in range(1, int(e.max()) + 2)]
    qs = sorted(set(range(min(P, 15))) | {lev[k - 1] for k in range(2, len(lev) + 1) if lev[k - 1] < P})
    best = None
    for r in (1, 2, 3, 4):
        for S in itertools.combinations(qs, r):
            if sum(np.log(PR[q]) for q in S) >= lp: continue
            v = e.copy(); v[P] -= 1
            for q in S: v[q] += 1
            w = np.minimum.accumulate(v); c = np.array([(w >= k).sum() for k in range(1, K + 1)], np.int16)
            fm = np.zeros(j + 1, bool); fm[:j] = (C[:j] <= c).all(1)
            lost = int((fn & ~fm).sum()); won = int((fm & ~fn).sum())
            if best is None or won - lost > best[0] - best[1]: best = (won, lost, tuple(PR[q] for q in S))
    return j, int(fn.sum()), best
if __name__ == '__main__':
    cores = int(sys.argv[1]) if len(sys.argv) > 1 else 21
    Z = np.load(os.path.join(REPO, 'study', 'hcn_table.npz')); M = Z['M']; dg = Z['dg']
    K = np.load(os.path.join(HERE, 'levels.npy')).shape[1]
    rows = [l.split('\t') for l in open(os.path.join(HERE, 'records.tsv')).read().split('\n')[1:] if l]
    js = [int(np.argmin(np.abs(dg - float(r[0])))) for r in rows if float(r[0]) > 960.6]
    tasks = [(j, M[j][:np.count_nonzero(M[j])].astype(np.int64), K) for j in js]
    with Pool(cores, initializer=init) as pool: out = sorted(pool.imap_unordered(run, tasks, chunksize=2))
    with open(os.path.join(HERE, 'terms.tsv'), 'w') as f:
        f.write('digits\th\twon\tlost\tgain\tadded_primes\n')
        for j, h, (w, l, S) in out: f.write('%.4f\t%d\t%d\t%d\t%d\t%s\n' % (dg[j], h, w, l, w - l, S))
    D = np.array([dg[j] for j, _, _ in out]); W = np.array([b[0] for _, _, b in out]); L = np.array([b[1] for _, _, b in out])
    for lo, hi in ((961, 1500), (1500, 2500), (2500, 3500), (3500, 4500), (4500, 5201)):
        s = (D >= lo) & (D < hi)
        if s.any(): print(f"{lo}-{hi} digits: {s.sum()} records | lost median {int(np.median(L[s]))} max {L[s].max()} | won median {int(np.median(W[s]))} min {W[s].min()} | gain min {(W-L)[s].min()}")
