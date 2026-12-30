"""R1 play test 1: build the worst world RH allows and measure the spare budget B there.
Theorem B (plan3/teamA_round3.md 2.4) says RH alone allows B ~ x^-0.302 instead of x^-0.227, through gaps of
order sqrt(x_k) at the thresholds x_2 = y, x_3, x_4 (no cheap moves at those levels). Here: real primes, except
one gap of size G straddling x_k (other gaps within 30 primes rescaled to keep the span), G = m*sqrt(x_k) for
m = 1, 2, 4, or Dudek's (4/pi) sqrt(x_k) log x_k; at level 2, 3, 4 alone and together.
B = the largest benefit among model HCN between N and N*P' at eps = log 2 / log P' (price model, night5).
usage: python -I worst_world.py N digits1,digits2,... B_in_log2 workers out.tsv"""
import sys, math, os
import numpy as np
from multiprocessing import Pool

def setup(N, X):
    lev = np.load(f'../night4/data/lev{N}.npy', mmap_mode='r')
    npr = int(lev[:, 0].max()) + 600
    lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
    sv = np.ones(lim, bool); sv[:2] = False
    for q in range(2, int(lim ** .5) + 1):
        if sv[q]: sv[q*q::q] = False
    pr = np.nonzero(sv)[0][:npr].astype(float)
    Th = np.concatenate([[0.0], np.cumsum(np.log(pr))])
    LA = np.empty(len(lev))
    for s in range(0, len(lev), 400000): LA[s:s+400000] = Th[np.asarray(lev[s:s+400000], np.int64)].sum(axis=1)
    a = int(np.searchsorted(LA, X * math.log(10)))
    c = np.pad(np.asarray(lev[a], np.int64), (0, 4))
    return pr, c

def straddle(p, t, G, W=30):
    """put one gap of size G across the point t (moving primes near t), rescaling the other gaps nearby."""
    best = None
    j0 = int(np.searchsorted(p, t))
    for j in range(max(2, j0 - 6), j0 + 7):
        lo, hi = max(1, j - W), j + W
        g = np.diff(p[lo - 1:hi + 1]).copy(); span = g.sum(); i = j - lo
        if G >= 0.8 * span: continue
        g2 = g * (span - G) / (span - g[i]); g2[i] = G
        q = p.copy(); q[lo:hi + 1] = p[lo - 1] + np.cumsum(g2)
        if q[j - 1] < t < q[j]:
            off = abs((q[j - 1] + q[j]) / 2 - t)
            if best is None or off < best[0]: best = (off, q)
    return None if best is None else best[1]

def cluster(p, j, n, f, W=30):
    """gaps j..j+n-1 shrunk to f times their size, the other gaps within W rescaled to keep the span."""
    lo, hi = max(1, j - W), j + n + W
    g = np.diff(p[lo - 1:hi + 1]).copy(); span = g.sum(); i = j - lo
    g[i:i + n] *= f; rest = np.ones(len(g), bool); rest[i:i + n] = False
    g[rest] *= (span - g[~rest].sum()) / g[rest].sum()
    q = p.copy(); q[lo:hi + 1] = p[lo - 1] + np.cumsum(g); return q

def budget(args):
    tag, p, c, B2 = args
    K = len(c); r = int(c[0]); top = int((c > 0).sum()) + 3
    lp = np.log(p); Th = np.concatenate([[0.0], np.cumsum(lp)])
    ell = np.log1p(1.0 / np.arange(1, K + 1)); eps = math.log(2) / lp[r]
    tab = []
    for k in range(top):
        DD = 400 if k == 0 else 14; opts = []
        for d in range(-DD, DD + 1):
            v = c[k] + d
            if v < 0 or v >= len(p) - 2: continue
            dC = Th[v] - Th[c[k]]; opts.append((eps * dC - d * ell[k], d, dC, d * ell[k]))
        opts.sort(); tab.append(opts)
    mins = [o[0][0] for o in tab]; rest = np.concatenate([np.cumsum(mins[::-1])[::-1], [0.0]])
    m0 = sum(mins); LIM = m0 + B2 * math.log(2)
    found = []; cur = [0] * top
    def dfs(k, beta, dC, dV):
        if len(found) > 4_000_000: raise MemoryError
        if k == top: found.append((dC, dV, beta)); return
        for b, d, c_, v_ in tab[k]:
            if beta + b + rest[k + 1] > LIM: break
            lvl = c[k] + d
            if k > 0 and lvl > c[k - 1] + cur[k - 1]: continue
            if k == 0 and lvl < 1: continue
            cur[k] = d; dfs(k + 1, beta + b, dC + c_, dV + v_)
        cur[k] = 0
    try: dfs(0, 0.0, 0.0, 0.0)
    except MemoryError: return tag, None
    found.sort()
    cheap = [f[0] for f in found if f[2] < m0 + 1e-9]
    lo, hi = min(cheap), max(cheap)
    best = -1e300; B = 0.0; n = 0
    for dC, dV, beta in found:
        if dV > best + 1e-12:
            if lo - 1e-9 <= dC <= hi + 1e-9: B = max(B, beta - m0); n += 1
        best = max(best, dV)
    y = 1.5 ** (1 / eps); q = p[int(np.searchsorted(p, y))]
    return tag, (B, n, len(found), B / (B2 * math.log(2)), eps * math.log(q / y))

if __name__ == '__main__':
    N = int(sys.argv[1]); XS = [float(v) for v in sys.argv[2].split(',')]; B2 = float(sys.argv[3]); WK = int(sys.argv[4]); OUT = sys.argv[5]
    jobs = []
    for X in XS:
        pr, c = setup(N, X); r = int(c[0]); eps = math.log(2) / math.log(pr[r])
        th = {k: (1 + 1 / k) ** (1 / eps) for k in (2, 3, 4)}
        jobs.append(((X, 'real', 0), pr, c, B2))
        MODE = os.environ.get('WW', 'after')
        if MODE == 'straddle':
          for ks in ((2,), (3,), (4,), (2, 4), (2, 3, 4)):
            for m in (1, 2, 4, 'D'):
                p = pr.copy(); ok = True
                for k in ks:
                    t = th[k]; G = 4 / math.pi * math.sqrt(t) * math.log(t) if m == 'D' else m * math.sqrt(t)
                    q = straddle(p, t, G)
                    if q is None: ok = False; break
                    p = q
                if ok: jobs.append(((X, 'L' + ''.join(map(str, ks)), m), p, c, B2))
        else:
          for cl in ('', 'C34', 'C345'):
            for m in (0, 1, 2, 4, 'D'):
                p = pr.copy(); ok = True
                for k in ([3, 4] if cl == 'C34' else [3, 4, 5] if cl == 'C345' else []):
                    t = (1 + 1 / k) ** (1 / eps); j = int(np.searchsorted(p, t)) - 4
                    if j < 2: ok = False; break
                    p = cluster(p, j, 8, 0.25)
                if m != 0 and ok:
                    t = th[2]; G = 4 / math.pi * math.sqrt(t) * math.log(t) if m == 'D' else m * math.sqrt(t)
                    q = straddle(p, t + 0.45 * G, G); ok = q is not None; p = q
                if ok and (cl or m != 0): jobs.append(((X, (cl or 'none') + '+gap', m), p, c, B2))
    with Pool(WK) as pool, open(OUT, 'w') as f:
        f.write('digits\tworld\tm\tB\tnhcn\tshapes\tB_over_limit\tprice2\n')
        for tag, res in pool.imap_unordered(budget, jobs):
            line = f'{tag[0]}\t{tag[1]}\t{tag[2]}\t' + ('cap\t\t\t\t' if res is None else f'{res[0]:.6g}\t{res[1]}\t{res[2]}\t{res[3]:.2f}\t{res[4]:.6g}')
            f.write(line + '\n'); f.flush(); print(line, flush=True)
