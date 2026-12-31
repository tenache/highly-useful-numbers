"""The lcm competitor far out (AGENTS.md, agent B; section 12). Uses far_fam.py's exact windows: every HCN of 901
consecutive windows from the first prime >= X, as level counts relative to the first window's SHCN
(far_fam_<X>_H.npy). For a sample of HCN n in windows 300-900:
  X(n)  = log10 ceiling - log10 n, ceiling = lcm of all HCN of the range up to n (running max of the levels);
  M(n) >= number of HCN m < n in the range that do not divide n (a lower bound on the HCN n misses);
  then the h(n)-th HCN is at most the HCN M places before n, and the test is
  log10 L_{h(n)} <= log10 HCN_{idx(n)-M} + X(HCN_{idx(n)-M}) < log10 n.
A margin > 0 means some smaller number has at least as many HCN divisors: n is not a HUN.
Caveat: HCN before the range are not seen (ceiling and M are lower bounds; the first windows are burn-in).
usage: python -I far_lcm.py X NSAMPLE [random|closest]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'night6'))
import numpy as np, far_window as fw
tag = sys.argv[1]; X = float(tag); NS = int(sys.argv[2])
H = np.load(f'far_fam_{tag}_H.npy').astype(np.int64); W = np.load(f'far_fam_{tag}_W.npy')
KU = H.shape[1]
NALL = 901
ps = fw.primes_in(X, X + 60 * NALL * math.log(X) + 10000)[:NALL + 1]
e0 = math.log(2) / math.log(float(ps[0]))
lo_, hi_ = H.min(axis=0), H.max(axis=0)
tabs = []
for k in range(KU):                                  # S_k(d): log10 of the d primes above x_k (d > 0), minus below (d < 0)
    x = math.exp(math.log1p(1 / (k + 1)) / e0)
    need = int(max(abs(lo_[k]), abs(hi_[k]))) + 3
    d = int(need * math.log(max(x, 3)) * 3) + 1000
    pp = fw.primes_in(max(x - d, 2), x + d) if x > 4e6 else fw.SP[(fw.SP >= max(x - d, 2)) & (fw.SP <= x + d)]
    ab = pp[pp > x][:need]; be = pp[pp <= x][::-1][:need]
    up = np.r_[0, np.cumsum(np.log10(ab.astype(float)))]; dn = np.r_[0, -np.cumsum(np.log10(be.astype(float)))]
    tabs.append((up, dn))
def logrel(A):
    out = np.zeros(len(A))
    for k in range(KU):
        up, dn = tabs[k]; a = A[:, k]
        out += np.where(a >= 0, up[np.clip(a, 0, len(up) - 1)], dn[np.clip(-a, 0, len(dn) - 1)])
    return out
L = logrel(H)
o = np.argsort(L, kind='stable'); H, W, L = H[o], W[o], L[o]
C = np.maximum.accumulate(H, axis=0)
Xw = logrel(C) - L
N = len(L)
last = np.nonzero(W >= 300)[0]                      # every window after a burn-in of 300
rng = np.random.default_rng(1)
Cm = C
Ub = (Cm - H).sum(axis=1) - np.clip(Cm[:, 1:] - H[:, :-1], 0, None).sum(axis=1)   # primes below the ceiling
MODE = sys.argv[3] if len(sys.argv) > 3 else 'random'
if MODE == 'closest':                                # the HCN closest to the ceiling: where h-records sit near 96,000 digits
    samp = np.sort(last[np.argsort(Ub[last], kind='stable')[:NS]])
else:
    samp = np.sort(rng.choice(last, min(NS, len(last)), replace=False))
res = []
for i in samp:
    lo_i = np.searchsorted(L, L[i] - 6 * max(Xw[i], 1.0))          # look back six ceiling widths
    m = H[lo_i:i]
    miss = int((~(m <= H[i]).all(axis=1)).sum())
    j = i - miss
    res.append((L[i], Xw[i], miss, i - lo_i, i - int(np.searchsorted(L, L[i] - Xw[i])), L[i] - (L[j] + Xw[j])))
R = np.array(res)
np.save(f'far_lcm_{tag}.npy', R)
print(f'below-ceiling primes in the sample: min {Ub[samp].min()}, median {np.median(Ub[samp]):.0f} (all: median {np.median(Ub[last]):.0f})')
print(f'X {X:.0e} ({MODE}): {N} HCN in the range, burn-in {(L[last[0]] - L[0]):.0f} log10 units before the sample; sample {len(R)}')
print(f' ceiling width X(n), log10: median {np.median(R[:,1]):.1f}, 90% {np.quantile(R[:,1],.9):.1f}, max {R[:,1].max():.1f}')
print(f' misses counted (6 widths back): median {np.median(R[:,2]):.0f}, min {R[:,2].min():.0f}')
print(f' margin log10 n - log10 L_h (lower bound): min {R[:,5].min():.1f}, 1% {np.quantile(R[:,5],.01):.1f}, median {np.median(R[:,5]):.1f}; killed: {np.mean(R[:,5] > 0)*100:.1f}%')
