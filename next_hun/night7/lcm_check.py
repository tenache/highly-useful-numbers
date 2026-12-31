"""Independent check of agent B's lcm competitor (AGENTS.md). L_j = lcm of the first j HCN (1 left out, as in
h96000.npy, which does not count 1). h(L_j) >= j, so an HCN n with log L_{h(n)} < log n is not a HUN. In levels,
lcm = running max of the level vectors and log n = sum_k log(p_1 ... p_{c_k}). Prints the HCN that are NOT
killed this way, by size, and the margin log10 n - log10 L_{h(n)}. usage: python -I lcm_check.py"""
import math
import numpy as np
lev = np.load('../night4/data/lev96000.npy', mmap_mode='r'); hm = np.load('../night4/data/h96000.npy')
dg = np.load('dig96000.npy'); N = len(hm)
npr = int(np.asarray(lev[:, 0]).max()) + 50
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]: s[q*q::q] = False
pr = np.nonzero(s)[0][:npr]
cl = np.concatenate([[0.0], np.cumsum(np.log10(pr.astype(float)))])
logL = np.empty(N); own = np.empty(N); C = np.zeros(lev.shape[1], np.int64)
for a in range(0, N, 200000):
    c = np.asarray(lev[a:a + 200000]).astype(np.int64)
    Cr = np.maximum.accumulate(np.vstack([C[None], c]), axis=0)[1:]; C = Cr[-1]
    logL[a:a + 200000] = cl[Cr].sum(axis=1); own[a:a + 200000] = cl[c].sum(axis=1)
print('log10 n from levels vs stored: max diff', np.abs(own - dg).max())
margin = dg - logL[hm - 1]                       # > 0: some smaller number (L_h) has at least as many HCN divisors
alive = margin <= 1e-9
np.save('lcm_margin.npy', margin)
j = np.nonzero(alive)[0]
print(f'{N} HCN; not killed by the lcm competitor: {len(j)}; the last at log10 {dg[j[-1]]:.1f}')
for a, b in ((961, 5200), (5100, 22000), (22000, 50000), (50000, 96001)):
    m = (dg >= a) & (dg < b)
    print(f' log10 {a}-{b}: not killed {alive[m].sum()}, margin min {margin[m].min():.2f} at {dg[m][np.argmin(margin[m])]:.0f}, 0.1% {np.quantile(margin[m], .001):.0f}, median {np.median(margin[m]):.0f}')
