"""Cross-check our window budgets B against Flammenkamp's per-SHCN upper bounds of max benefit/eps^2
(file max_x2b_upper_bound: one byte b per SHCN index k, bound = b/256 * 3.5, see his hcn_bene.c)."""
import math, numpy as np, sys
raw = np.fromfile('../../reference/flammenkamp/max_x2b_upper_bound', dtype=np.uint8)
K = len(raw)
LIM = 80_000_000
s = np.ones(LIM + 1, dtype=bool); s[:2] = False
for i in range(2, int(LIM ** .5) + 1):
    if s[i]: s[i * i::i] = False
pi = np.cumsum(s)                      # pi[n] = #primes <= n
def index_of_level1_step(p):
    """number of SHCN steps (q, j) with critical eps strictly larger than log 2/log p"""
    L = math.log(p); k = 0; j = 1
    while True:
        xj = math.exp(L * math.log1p(1 / j) / math.log(2))
        if xj < 2: break
        n = int(math.ceil(xj)) - 1     # primes q < xj
        k += int(pi[min(n, LIM)]); j += 1
    return k
rows = [l.rstrip('\n').split('\t') for l in open('far_run.tsv')][1:]
print('file entries', K)
print('     p (x)     k(p)   our B/eps^2   Flammenkamp bound at k-1, k, k+1')
for r in rows:
    p = int(r[0]); B = float(r[3])
    if p > LIM: continue
    k = index_of_level1_step(p)
    if k + 1 >= K: continue
    eps = math.log(2) / math.log(p)
    ub = [raw[i] / 256 * 3.5 for i in (k - 1, k, k + 1)]
    print(f'{p:10d} {k:9d}   {B/eps**2:8.4f}      ' + '  '.join(f'{u:.4f}' for u in ub))

# trend over all 4.2 million windows: B/eps^2 bound per block of x
print('\n  x from .. to        windows   max B/eps^2   median   share above 2')
edges = [10 ** e for e in (2, 3, 4, 5, 6, 7)] + [3e7, LIM]
ks = [index_of_level1_step(int(pi.searchsorted(pi[int(x)]) if False else int(x))) for x in edges]
for a, b, ka, kb in zip(edges, edges[1:], ks, ks[1:]):
    kb = min(kb, K)
    if ka >= kb: continue
    v = raw[ka:kb] / 256 * 3.5
    print(f'  {a:9.0e} .. {b:7.0e}  {kb-ka:9d}   {v.max():8.3f}    {np.median(v):6.3f}   {np.mean(v > 2):6.3f}')
