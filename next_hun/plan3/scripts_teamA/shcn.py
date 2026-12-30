"""Build SHCN chain, map every HCN to its preceding SHCN and its level deviation delta."""
import numpy as np, math, sys
R = 'C:/nat/highly-useful-numbers/'
Z = np.load(R + 'study/hcn_table.npz'); M = Z['M']; dg = Z['dg']
C = np.load(R + 'next_hun/certify/levels.npy').astype(np.int32)
H = np.load(R + 'next_hun/certify/h.npy')
NP = M.shape[1]
# primes
def primes(n):
    s = np.ones(n + 1, bool); s[:2] = False
    for i in range(2, int(n ** .5) + 1):
        if s[i]: s[i*i::i] = False
    return np.nonzero(s)[0]
PR = primes(40000)[:NP + 50]
LP = np.log10(PR.astype(float))
# exact log10 of each HCN from exponents
lg = (M[:, :NP].astype(float) * LP[:NP]).sum(1)
print('max |lg-dg|', np.abs(lg - dg).max())
K = C.shape[1]
# critical eps: eps_{p,k} = log(1+1/k)/log p, for prime index i, level k
ev = []
for i, p in enumerate(PR[:NP + 20]):
    for k in range(1, K + 2):
        e = math.log(1 + 1 / k) / math.log(p)
        ev.append((e, i, k))
ev.sort(reverse=True)
# walk: SHCN level vectors and log10 sizes
lev = np.zeros(K + 1, np.int32)  # lev[k-1] = c_k
size = 0.0
S_lev = [lev[:K].copy()]; S_size = [0.0]; S_step = [(-1, 0, 0.0)]
for e, i, k in ev:
    # step multiplies by p_i, raising its exponent to k: requires c_k == i (next in line)
    assert lev[k - 1] == i, (e, i, k, lev[:5])
    lev[k - 1] += 1; size += LP[i]
    if size > dg[-1] + 5: break
    S_lev.append(lev[:K].copy()); S_size.append(size); S_step.append((i, k, e))
S_lev = np.array(S_lev); S_size = np.array(S_size)
print('SHCN count', len(S_size), 'max digits', S_size[-1])
# preceding SHCN for each HCN
pre = np.searchsorted(S_size, lg + 1e-9, side='right') - 1
delta = C - S_lev[pre]
isS = np.abs(lg - S_size[pre]) < 1e-7
print('HCN that are SHCN:', isS.sum())
np.savez('shcn_map.npz', S_lev=S_lev, S_size=S_size, S_step=np.array(S_step), pre=pre, delta=delta, isS=isS, lg=lg)
