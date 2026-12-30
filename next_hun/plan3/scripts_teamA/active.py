"""Best swap per HCN record past 961 digits, by repertoire:
 low  : added primes only next-in-line at levels 2,3,4 (each level up to 3 primes in line, total <= 4 primes)
 top  : added primes only at levels >= 5 (small primes' top exponents)
gain = exact h(m) - h(n) via levels (minimum.accumulate fixes shape), m < n required."""
import numpy as np, itertools
from multiprocessing import Pool
R = 'C:/nat/highly-useful-numbers/'
C = None
def init():
    global C; C = np.ascontiguousarray(np.load(R + 'next_hun/certify/levels.npy'))
def primes(n):
    s = np.ones(n + 1, bool); s[:2] = False
    for i in range(2, int(n ** .5) + 1):
        if s[i]: s[i*i::i] = False
    return np.nonzero(s)[0]
PR = primes(40000); LPR = np.log(PR)
def ev(j, e, adds):
    K = C.shape[1]; P = len(e) - 1
    v = e.copy(); v[P] -= 1
    for q in adds: v[q] += 1
    w = np.minimum.accumulate(v); c = np.array([(w >= k).sum() for k in range(1, K + 1)], np.int16)
    cn = C[j]
    fn = (C[:j+1] <= cn).all(1); fm = np.zeros(j+1, bool); fm[:j] = (C[:j] <= c).all(1)
    return int((fm & ~fn).sum()) - int((fn & ~fm).sum()), int((fn & ~fm).sum())
def run(a):
    j, e = a; P = len(e) - 1; lp = LPR[P]
    lev = [int((e >= k).sum()) for k in range(1, int(e.max()) + 2)]
    # next-in-line prime indices at level k: lev[k-1], lev[k-1]+1, ...
    low = []
    for k in (2, 3, 4):
        if k - 1 < len(lev):
            low += [lev[k-1] + t for t in range(3) if lev[k-1] + t < P]
    low = sorted(set(low))
    top = sorted(set(lev[k-1] for k in range(5, len(lev) + 1) if lev[k-1] < P))
    res = {}
    for name, pool in (('low', low), ('top', top)):
        b = None
        for r in (1, 2, 3, 4):
            for S in itertools.combinations(pool, r):
                if LPR[list(S)].sum() >= lp: continue
                g, L = ev(j, e, S)
                if b is None or g > b[0]: b = (g, L, tuple(int(PR[q]) for q in S))
        res[name] = b
    return j, res
if __name__ == '__main__':
    Z = np.load(R + 'study/hcn_table.npz'); M = Z['M']; dg = Z['dg']
    H = np.load(R + 'next_hun/certify/h.npy')
    best = -1; rec = []
    for j in range(len(H)):
        if H[j] > best: best = H[j]; rec.append(j)
    rec = [j for j in rec if dg[j] > 961]
    tasks = [(j, M[j][:np.count_nonzero(M[j])].astype(np.int64)) for j in rec]
    with Pool(6, initializer=init) as p: out = sorted(p.imap_unordered(run, tasks, chunksize=4))
    import pickle; pickle.dump(out, open('active.pkl', 'wb'))
    D = np.array([dg[j] for j, _ in out])
    gl = np.array([r['low'][0] if r['low'] else -10**9 for _, r in out]); gt = np.array([r['top'][0] if r['top'] else -10**9 for _, r in out])
    for lo, hi in ((961,1500),(1500,2500),(2500,3500),(3500,4500),(4500,5201)):
        s = (D>=lo)&(D<hi)
        print(f'{lo}-{hi}: {s.sum()} records | levels2-4 only: fails {(gl[s]<0).sum()} min {gl[s].min()} median {int(np.median(gl[s]))} | top levels only: fails {(gt[s]<0).sum()} min {gt[s].min()} median {int(np.median(gt[s]))}')
