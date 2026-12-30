"""Round 3, task 1: C3 at level-2 resets, and its link with the prime gap at the level-2 threshold.
Usage: python gaptest.py <levels.npy> <h.npy> <out.pkl> [workers]
- records: h-records of the table; level-2 reset: consecutive records n -> n' with c(n') = c(n) + e_2 exactly.
- at n': best ACTIVE swap (drop P; add a, b, c next-in-line primes at levels 2, 3, 4; each <= 3, 1 <= a+b+c <= 4,
  product < P), exact counts from level differences (same family as Team A's active.py; reproduces 214/1216).
- q = last squared prime of n', q' = next prime; g = (q' - q)/ln q.
- W(gamma) = number of primes in (q, q(1 + x^-gamma)], x = P(n') (largest prime), gamma = 0.29 and 0.45.
- lead2 = max over earlier HCN of c_2(h) - c_2(n'): how many primes past q some earlier HCN already squared."""
import sys, pickle, numpy as np
from multiprocessing import Pool

def sieve(n):
    s = np.ones(n + 1, bool); s[:2] = False
    for i in range(2, int(n ** .5) + 1):
        if s[i]: s[i * i::i] = False
    return np.flatnonzero(s)
PR = sieve(400000); LPR = np.log(PR.astype(float))
C = None
def init(path):
    global C; C = np.load(path)
def active_best(b):
    c = C[b].astype(np.int64); r = int(c[0])
    D = C[:b + 1].astype(np.int32) - c
    ok = (D[:, 4:].max(1) <= 0) & (D[:, 0] <= 0)
    f = D[ok][:, :4]
    L = int(((f[:, 0] == 0) & (f[:, 1:] <= 0).all(1)).sum())
    old = f[f[:, 0] <= -1]
    best = None
    for a in range(4):
        for bb in range(4):
            for cc in range(4):
                if not 1 <= a + bb + cc <= 4: continue
                if c[1] + a > r - 1 or c[2] + bb > c[1] or c[3] + cc > c[2]: continue
                prim = list(range(c[1], c[1] + a)) + list(range(c[2], c[2] + bb)) + list(range(c[3], c[3] + cc))
                if LPR[prim].sum() >= LPR[r - 1]: continue
                won = int(((old[:, 1] <= a) & (old[:, 2] <= bb) & (old[:, 3] <= cc) & ((old[:, 1:] > 0).any(1))).sum())
                if best is None or won - L > best[0]: best = (won - L, (a, bb, cc), won)
    lead2 = int(C[:b, 1].max()) - int(c[1])
    return b, L, best, lead2

if __name__ == '__main__':
    lev, hpath, out = sys.argv[1], sys.argv[2], sys.argv[3]
    W = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    Cl = np.load(lev); h = np.load(hpath)
    cum = np.concatenate([[0.], np.cumsum(LPR)])
    dg = cum[Cl.astype(np.int64)].sum(1) / np.log(10)
    rec = []; m = -1
    for j in range(len(h)):
        if h[j] > m: m = h[j]; rec.append(j)
    e2 = np.zeros(Cl.shape[1], int); e2[1] = 1
    resets = [(a, b) for a, b in zip(rec[:-1], rec[1:]) if dg[b] > 290 and ((Cl[b].astype(int) - Cl[a]) == e2).all()]
    print('records', len(rec), 'to %.1f digits | level-2 resets past 290 digits: %d' % (dg[rec[-1]], len(resets)), flush=True)
    with Pool(W, initializer=init, initargs=(lev,)) as p: res = p.map(active_best, [b for a, b in resets], chunksize=1)
    rows = []
    for (a, b), (b2, L, best, lead2) in zip(resets, res):
        c2 = int(Cl[b, 1]); q = int(PR[c2 - 1]); qn = int(PR[c2]); x = float(PR[int(Cl[b, 0]) - 1])
        g = (qn - q) / np.log(q)
        w = {gm: int(np.searchsorted(PR, q * (1 + x ** -gm), side='right') - np.searchsorted(PR, q, side='right')) for gm in (0.29, 0.45)}
        rows.append(dict(a=a, b=b, dg=float(dg[b]), q=q, qn=qn, g=g, W29=w[0.29], W45=w[0.45], lead2=lead2, L=L,
                         gain=best[0] if best else None, swap=best[1] if best else None, x=x))
    pickle.dump(dict(rows=rows, dg_last=float(dg[rec[-1]]), nrec=len(rec)), open(out, 'wb'))
    print('done', len(rows), flush=True)
