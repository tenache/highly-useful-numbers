import numpy as np
R = 'C:/nat/highly-useful-numbers/'
Z = np.load(R + 'study/hcn_table.npz'); M = Z['M']
D = np.load('shcn_map.npz'); pre = D['pre']; lg = D['lg']; S_lev = D['S_lev']
# SHCN exponent of prime index i: number of levels k with c_k > i
def shexp(i, lev): return int((lev > i).sum())
Sexp = np.stack([(S_lev > i).sum(1) for i in range(8)], 1)  # SHCN exponents of first 8 primes
dev = M[:, :8].astype(int) - Sexp[pre]
names = [2,3,5,7,11,13,17,19]
print('bucket  ', ' '.join(f'{p:>12}' for p in names[:6]))
for lo, hi in ((100,300),(300,1000),(1000,2000),(2000,3500),(3500,5300)):
    s = (lg>=lo)&(lg<hi)
    fr = [(dev[s, i] != 0).mean() for i in range(6)]
    rng = [f'{dev[s,i].min()}..{dev[s,i].max()}' for i in range(6)]
    print(f'{lo}-{hi}', ' '.join(f'{f:5.2f}[{r:>6}]' for f, r in zip(fr, rng)))
# benefit scale estimate: for each HCN, ben = eps*log(A/N) - log(d(A)/d(N)); take eps at the midpoint of the SHCN's eps range
