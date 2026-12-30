"""D1 check: the HCN in one SHCN window as points of the divisor-ratio lattice (Nicolas 1971, sec. 3 and 5).
For every SHCN step i (critical eps_i, N_i -> N_{i+1}), every HCN A in [N_i, N_{i+1}] has
d(A)/d(N_i) = prod_k ((k+1)/k)^(dc_k), dc = c(A) - c(N_i), i.e. 2^e2 3^e3 5^e5 7^e7 ...
HCN have distinct d, so #HCN in the window = #distinct exponent vectors (e3, e5, e7, ...) (e2 then fixed by
d(N) < d(A) <= 2 d(N)? not quite: we just count distinct full vectors).
Writes windows.tsv: digits lev B nhcn ndist r3 r5 r7 r11 r13 w1..w8 (w_k = max |dc_k|) pw2..pw8 (predicted
w_k = sqrt(2 B x_k / (theta_k log 2)), x_k = (1+1/k)^(1/eps)).
usage: python -I lattice.py LO_digits"""
import sys, math
import numpy as np
LO = float(sys.argv[1]) if len(sys.argv) > 1 else 962
lev = np.load('../night4/data/lev96000.npy').astype(np.int32)
npr = int(lev[:, 0].max()) + 64
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
sv = np.ones(lim, bool); sv[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if sv[q]: sv[q*q::q] = False
pr = np.nonzero(sv)[0][:npr]; lp = np.log(pr.astype(float))
Th = np.concatenate([[0.0], np.cumsum(lp)])
K = lev.shape[1]; ell = np.log1p(1.0 / np.arange(1, K + 1))
LA = np.zeros(len(lev)); LD = np.zeros(len(lev))
for s in range(0, len(lev), 500000):
    L = lev[s:s+500000]; LA[s:s+500000] = Th[L].sum(axis=1); LD[s:s+500000] = (L * ell).sum(axis=1)
SP = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
def v(p, m):
    e = 0
    while m % p == 0: m //= p; e += 1
    return e
M = np.array([[v(p, k + 1) - v(p, k) for p in SP] for k in range(1, K + 1)], np.int64)   # K x len(SP)
HI = LA[-1]; lo = LO * math.log(10)
def shcn(eps):
    c = np.searchsorted(pr, (1 + 1 / np.arange(1, K + 1)) ** (1 / eps), side='right')
    return c, Th[c].sum(), (c * ell).sum()
e_hi = ell[0] / math.log(lo / 1.05); e_lo = ell[0] / math.log(HI)
crit = []
for k in range(K):
    a = ell[k] / e_hi; b = ell[k] / e_lo
    for i in np.nonzero((lp >= a) & (lp <= b))[0]: crit.append((ell[k] / lp[i], k))
crit.sort(reverse=True)
theta = ell / math.log(2)
out = open('windows.tsv', 'w')
out.write('digits\tlev\tB\tnhcn\tndist\t' + '\t'.join(f'r{p}' for p in SP[1:6]) + '\t' +
          '\t'.join(f'w{k}' for k in range(1, 9)) + '\t' + '\t'.join(f'pw{k}' for k in range(2, 9)) + '\n')
for e, k in crit:
    cA, la, ld = shcn(e * (1 + 1e-12)); cB, lb, _ = shcn(e * (1 - 1e-12))
    if la < lo or lb > HI: continue
    i0, i1 = np.searchsorted(LA, la - 1e-9), np.searchsorted(LA, lb + 1e-9)
    if i1 - i0 < 2: continue
    ben = e * (LA[i0:i1] - la) - (LD[i0:i1] - ld)
    B = ben.max()
    dc = lev[i0:i1].astype(np.int64) - cA[None, :]
    E = dc @ M
    nd = len(np.unique(E, axis=0))
    rng = E.max(axis=0) - E.min(axis=0)
    w = np.abs(dc).max(axis=0)
    xk = (1 + 1 / np.arange(1, K + 1)) ** (1 / e)
    pw = np.sqrt(2 * max(B, 0) * xk / (theta * math.log(2)))
    out.write(f'{la/math.log(10):.3f}\t{k+1}\t{B:.6g}\t{i1-i0}\t{nd}\t' + '\t'.join(str(int(r)) for r in rng[1:6]) + '\t' +
              '\t'.join(str(int(x)) for x in w[:8]) + '\t' + '\t'.join(f'{x:.2f}' for x in pw[1:8]) + '\n')
out.close()
print('windows written')
