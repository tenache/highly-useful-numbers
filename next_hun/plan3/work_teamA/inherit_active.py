"""Q1: along record transitions past 961 digits, does the best ACTIVE-level swap (levels 2-4) inherit?
For each consecutive record pair n -> n', classify the step, evaluate at n' the active S that was best at n."""
import numpy as np, pickle, sys
import active as A
from multiprocessing import Pool
R = A.R
def evalS(args):
    j, e, Sprimes = args
    idx = [int(np.searchsorted(A.PR, p)) for p in Sprimes]
    P = len(e) - 1
    if len(idx) == 0 or A.LPR[idx].sum() >= A.LPR[P]: return j, None
    return j, A.ev(j, e, idx)
if __name__ == '__main__':
    Z = np.load(R + 'study/hcn_table.npz'); M = Z['M']; dg = Z['dg']
    C = np.load(R + 'next_hun/certify/levels.npy').astype(int)
    out = pickle.load(open('active.pkl', 'rb'))
    js = [j for j, _ in out]; best = {j: r['low'] for j, r in out}
    steps = []
    for a, b in zip(js[:-1], js[1:]):
        d = C[b] - C[a]
        if (d == np.eye(C.shape[1], dtype=int)[0]).all(): t = 'pure'
        elif (d >= 0).all() and d.sum() == 1: t = 'reset%d' % (int(np.argmax(d)) + 1)
        else: t = 'flicker'
        steps.append((a, b, t))
    tasks = [(b, M[b][:np.count_nonzero(M[b])].astype(np.int64), best[a][2]) for a, b, t in steps if best[a]]
    with Pool(4, initializer=A.init) as p: res = dict(p.map(evalS, tasks, chunksize=8))
    from collections import Counter
    cnt = Counter(); rows = []
    for a, b, t in steps:
        g0 = best[a][0]; r = res.get(b)
        if r is None: cnt[(t, 'S not admissible')] += 1; continue
        g1 = r[0]
        tt = 'pure' if t == 'pure' else ('reset2' if t == 'reset2' else ('reset3-4' if t in ('reset3','reset4') else ('reset>=5' if t.startswith('reset') else 'flicker')))
        rows.append((dg[a], tt, g0, g1, best[b][0]))
    rows = np.array(rows, dtype=object)
    for tt in ('pure', 'reset2', 'reset3-4', 'reset>=5', 'flicker'):
        s = rows[:, 1] == tt
        if not s.any(): continue
        g0 = rows[s, 2].astype(int); g1 = rows[s, 3].astype(int); gb = rows[s, 4].astype(int)
        print(f'{tt:9s} steps {s.sum():4d} | active S good at n: {(g0>=0).sum():4d}, still good at n\': {((g0>=0)&(g1>=0)).sum():4d} | change g1-g0 min {np.min(g1-g0)} median {int(np.median(g1-g0))} | n\' active-best fails {(gb<0).sum()}')
    # failures of active-best: which step type led into them
    fail_into = Counter(rows[rows[:, 4].astype(int) < 0, 1])
    print('active-best fails at n\' by step type into n\':', dict(fail_into))
    # births of active failure stretches: n active-best >=0 and n' < 0
    birth = Counter(rows[(rows[:, 2].astype(int) >= 0) & (rows[:, 4].astype(int) < 0), 1])
    print('active failure stretches born at:', dict(birth))
    pickle.dump(rows, open('inherit_active.pkl', 'wb'))
