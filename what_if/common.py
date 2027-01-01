"""Shared data for the what-if experiments: every HCN below 10^D with its exponents, h(n) and the HUN.

h(n) = number of HCN (1 included) dividing n; a HUN is an HCN whose h is larger than that of every smaller HCN.
Built with the playground's general search (validated there against the 107 known HUN), cached in data/.
load(D) -> dict(lnn, h, rec (h-record among HCN), hun, E (exponent matrix, one row per HCN, columns = primes 2, 3, 5, ...), P (primes))"""
import sys, math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
FP = HERE.parent / 'playground' / '2026-12-31-fake-primes'


def primes_upto(m):
    s = np.ones(m + 1, bool); s[:2] = False
    for i in range(2, int(m ** 0.5) + 1):
        if s[i]: s[i * i::i] = False
    return np.nonzero(s)[0]


def build(D):
    sys.path.insert(0, str(FP))
    import layer_margin as LM
    H = LM.H
    S, lam, rows, what = LM.hcn_list('real', D, 1)
    levels = [v for _, v in rows]
    N = len(rows)
    masks = H.masks_for(levels)
    h = np.empty(N, dtype=np.int64)
    for i, v in enumerate(levels):
        miss = 0
        for k, col in enumerate(masks):
            miss |= col[v[k] if k < len(v) else 0]
        h[i] = i + 1 - (miss & ((1 << (i + 1)) - 1)).bit_count()
    rmax = max((v[0] for v in levels if v), default=0)
    E = np.zeros((N, rmax), dtype=np.int16)
    for i, v in enumerate(levels):
        for c in v: E[i, :c] += 1          # c_k primes have exponent >= k
    P = primes_upto(max(100, int(rmax * (math.log(rmax + 2) + math.log(math.log(rmax + 3)) + 3))))[:rmax]
    lnn = E @ np.log(P.astype(float)) if rmax else np.zeros(N)
    best = np.maximum.accumulate(np.concatenate([[-1], h[:-1]]))
    rec = h > best                          # h-records among HCN only
    # HUN: an h-record that no smaller integer beats (same lcm filter and rival search as the playground's run())
    sizes = [x for x, _ in rows]
    lcm, cur = [], []
    for v in levels:
        if len(v) > len(cur): cur += [0] * (len(v) - len(cur))
        for k, c in enumerate(v):
            if c > cur[k]: cur[k] = c
        lcm.append(sum(S[c] for c in cur))
    hun = np.zeros(N, bool)
    for i in np.nonzero(rec)[0]:
        if h[i] - 1 < i and lcm[h[i] - 1] < sizes[i]: continue
        m = H.rival(masks, S, sizes[i], int(i), int(h[i]))
        assert m != 'cap', 'unresolved rival search'
        hun[i] = m is None
    np.savez_compressed(HERE / 'data' / f'hcn_{D}.npz', lnn=lnn, h=h, rec=rec, hun=hun, E=E, P=P)


def load(D=1100):
    f = HERE / 'data' / f'hcn_{D}.npz'
    if not f.exists(): build(D)
    z = np.load(f)
    return {k: z[k] for k in z.files}


def value(e, P):
    """The integer with exponent row e."""
    n = 1
    for p, a in zip(P, e):
        if a: n *= int(p) ** int(a)
    return n


def hnn(P):
    """Every HNN below 10^2000 (the independent list in reference/), factored over the primes P.
    Returns (values, h, is_hcn, exponent matrix with one column per prime in P); cached in data/hnn.npz."""
    f = HERE / 'data' / 'hnn.npz'
    vals = [tuple(map(int, l.split())) for l in open(HERE.parent / 'reference' / 'first_search_hnn_2000_digits.txt')]
    if f.exists():
        z = np.load(f)
        if z['X'].shape[1] == len(P): return [v[0] for v in vals], z['h'], z['c'], z['X']
    X = np.zeros((len(vals), len(P)), dtype=np.int16)
    for r, (n, _, _) in enumerate(vals):
        m = n
        for i, p in enumerate(P):
            p = int(p)
            while m % p == 0: m //= p; X[r, i] += 1
            if m == 1: break
        assert m == 1, f'HNN #{r} has a prime beyond the table'
    hh = np.array([v[1] for v in vals]); cc = np.array([v[2] for v in vals], bool)
    np.savez_compressed(f, h=hh, c=cc, X=X)
    return [v[0] for v in vals], hh, cc, X


if __name__ == '__main__':
    D = int(sys.argv[1]) if len(sys.argv) > 1 else 1100
    d = load(D)
    print(D, 'digits:', len(d['h']), 'HCN,', int(d['rec'].sum()), 'h-records among HCN,', int(d['hun'].sum()), 'HUN, last HUN at',
          int(d['lnn'][d['hun']].max() / math.log(10)) + 1, 'digits')
