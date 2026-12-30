"""Take a failing stress world apart: rebuild it (same seed and sigma as price_stress.py), then
(a) restore one perturbed window at a time to the real primes, (b) keep only one window perturbed,
and report the failures (|E| > |A_S|) in each variant. Says which windows (levels) the failure needs.
usage: python -I culprit.py N digits seed sigma B
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from multiprocessing import Pool
if __name__ == '__main__':
    N, X, SEED, SIG, B2 = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
    sys.argv = [sys.argv[0], N, X, B2, '8', 'unused']
import gap_inject as gi                                            # workers import it with the parent's settings

def world(pr, c, SEED, SIG):
    rng = np.random.default_rng(SEED); p = pr.copy(); r = int(c[0]); top = int((c > 0).sum()) + 3
    wins = [(max(1, r - 450), r + 450)] + [(max(1, int(c[k]) - 30), int(c[k]) + 30) for k in range(1, top) if c[k] > 0]
    ws = sorted(set(wins))
    for lo, hi in ws:
        g = np.diff(p[lo:hi + 1]); rng.shuffle(g)
        if SIG > 0: w = g * rng.lognormal(0, SIG, len(g)); g = w * (g.sum() / w.sum())
        p[lo + 1:hi + 1] = p[lo] + np.cumsum(g)
    return p, ws

if __name__ == '__main__':
    pr, c = gi.setup(); pf, ws = world(pr, c, SEED, SIG)
    jobs = [('failing world', pr, c, pf)]
    if os.environ.get('HUN_COMBO'):                               # real primes + the failing world's gaps in some
        def transplant(chunks):                                     # chunks, rescaled to each chunk's real span
            q = pr.copy()
            for lo, hi in chunks:
                g = np.diff(pf[lo - 1:hi + 1]); g = g * (pr[hi] - pr[lo - 1]) / g.sum()
                q[lo:hi + 1] = pr[lo - 1] + np.cumsum(g)
            return q
        for spec in os.environ['HUN_COMBO'].split(';'):
            chunks = [tuple(int(x) for x in ch.split('-')) for ch in spec.split('+')]
            jobs.append((f'real + failing gaps in {spec}', pr, c, transplant(chunks)))
        ws = []
    if os.environ.get('HUN_CHUNK'):                               # restore one chunk of primes at a time
        ch = int(os.environ['HUN_CHUNK']); top_i = max(hi for _, hi in ws)
        ws = [(lo, min(lo + ch - 1, top_i)) for lo in range(1, top_i + 1, ch)]
        for lo, hi in ws:
            q = pf.copy(); q[lo:hi + 1] = pr[lo:hi + 1]
            if hi + 1 < len(q): q[hi + 1:] = q[hi + 1:]            # (positions after hi keep the failing world)
            jobs.append((f'restore primes #{lo+1}-{hi+1} (p = {int(pr[lo])}-{int(pr[hi])})', pr, c, q))
        ws = []
    for i, (lo, hi) in enumerate(ws):
        q = pf.copy(); q[lo:hi + 1] = pr[lo:hi + 1]; jobs.append((f'restore window {lo}-{hi}', pr, c, q))
        q = pr.copy(); q[lo:hi + 1] = pf[lo:hi + 1]; jobs.append((f'only window {lo}-{hi}', pr, c, q))
    with Pool(8) as pool: res = pool.map(gi.run, jobs)
    print('levels of n: c =', [int(x) for x in c[:8]], '...')
    for tag, out in res:
        if out is None: print(f'{tag}: over the size cap'); continue
        f = [o for o in out if o[0] > o[1]]
        print(f'{tag}: pairs {len(out)}, failures {len(f)}' + (f'  e.g. E {f[0][0]} A_S {f[0][1]} r_w {f[0][5]} c2_w {f[0][6]}' if f else ''))
