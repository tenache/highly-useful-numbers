"""R1 play tests 2, 3, 4 on real HCN (night4/data/lev96000.npy, every HCN to 96,000 digits).
For every SHCN step i (critical value eps_i = log(1+1/k)/log p, N_i -> N_{i+1} = N_i * p), all HCN A with
N_i <= A <= N_{i+1} get ben(A) = eps_i log(A/N_i) - log(d(A)/d(N_i)) >= 0; B_i = max ben.
For levels k = 2..5 the next-in-line item is the prime p_k = pr[c_k(N_{i+1})] at level k, price
pi_k = eps_i log p_k - log(1+1/k); a carrier of it has c_k(A) > c_k(N_{i+1}).
Writes steps.tsv: digits lev B price2..price5 ncarry2..ncarry5 nany nhcn
usage: python -I play_real.py LO_digits"""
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
assert np.all(np.diff(LA) > 0)
HI = LA[-1]; lo = LO * math.log(10)
def shcn(eps):
    c = np.searchsorted(pr, (1 + 1 / np.arange(1, K + 1)) ** (1 / eps), side='right')
    return c, Th[c].sum(), (c * ell).sum()
# critical values with N_i in [lo, HI]: eps between eps(HI) and eps(lo); use level-1 prime bounds
e_hi = ell[0] / math.log(lo / 1.05) ; e_lo = ell[0] / math.log(HI)
crit = []
for k in range(K):
    a = ell[k] / e_hi; b = ell[k] / e_lo          # log p range
    for i in np.nonzero((lp >= a) & (lp <= b))[0]: crit.append((ell[k] / lp[i], k))
crit.sort(reverse=True)
out = open('steps.tsv', 'w')
out.write('digits\tlev\tB\tprice2\tprice3\tprice4\tprice5\tn2\tn3\tn4\tn5\tnany\tnhcn\n')
for e, k in crit:
    cA, la, ld = shcn(e * (1 + 1e-12)); cB, lb, _ = shcn(e * (1 - 1e-12))
    if la < lo or lb > HI: continue
    i0, i1 = np.searchsorted(LA, la - 1e-9), np.searchsorted(LA, lb + 1e-9)
    if i1 - i0 < 2: continue
    ben = e * (LA[i0:i1] - la) - (LD[i0:i1] - ld)
    L = lev[i0:i1]
    pz = [e * lp[cB[j]] - ell[j] for j in (1, 2, 3, 4)]
    car = [(L[:, j] > cB[j]) for j in (1, 2, 3, 4)]
    anyc = car[0] | car[1] | car[2] | car[3]
    out.write(f'{la/math.log(10):.3f}\t{k+1}\t{ben.max():.6g}\t' + '\t'.join(f'{v:.6g}' for v in pz) + '\t' +
              '\t'.join(str(int(c.sum())) for c in car) + f'\t{int(anyc.sum())}\t{i1-i0}\n')
out.close()
print('steps written')
