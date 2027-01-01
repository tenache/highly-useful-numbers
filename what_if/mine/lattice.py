"""What if HUN, HCN and HNN form a lattice-like structure under gcd and lcm?
Every HCN, HUN and HNN has nonincreasing exponents, so it is described by its levels c_k = #{primes with exponent >= k};
gcd and lcm of two such numbers are the componentwise min and max of the levels (exact, no big integers needed)."""
import sys, math; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); import common as C
import numpy as np
d = C.load(1990); E = d['E'].astype(np.int64); hun = d['hun']; rec = d['rec']; lnn = d['lnn']; N = len(E)
P = C.primes_upto(60000); vals, hh, isc, X = C.hnn(P)
K = int(max(E.max(), X.max()))
def levels(M): return np.stack([(M >= k).sum(1) for k in range(1, K + 1)], 1).astype(np.int32)
L = levels(E); LX = levels(X)
S = np.concatenate([[0.0], np.cumsum(np.log(P.astype(float)))])      # S[c] = ln(product of the first c primes)
size = lambda lv: S[lv].sum(-1)                                          # ln n from levels
key = lambda v: v.tobytes()
hcn = {key(r) for r in L}; hnn = {key(r) for r in LX}
LIM = 1990 * math.log(10); LIMX = 2000 * math.log(10)
def pairs(idx, name):
    Lx = L[idx]; n = len(idx); tot = g_hcn = g_hun = l_hun = l_hnn = l_in = 0
    hunk = {key(r) for r in L[hun]}
    bad_l = []
    for a in range(n - 1):
        g = np.minimum(Lx[a], Lx[a + 1:]); l = np.maximum(Lx[a], Lx[a + 1:]); ls = size(l); tot += n - a - 1
        g_hcn += sum(key(r) in hcn for r in g); g_hun += sum(key(r) in hunk for r in g)
        ok = ls < min(LIM, LIMX) - 5; l_in += ok.sum()
        for r, o in zip(l, ok):
            if o:
                kk = key(r); l_hun += kk in hunk; inx = kk in hnn; l_hnn += inx
                if not inx and len(bad_l) < 3: bad_l.append(round(size(r) / math.log(10)))
    print(f'  {name}: {n} numbers, {tot} pairs')
    print(f'     gcd is an HCN: {g_hcn} ({g_hcn/tot:.2%});  gcd is a HUN: {g_hun} ({g_hun/tot:.2%})')
    print(f'     lcm (when below 10^1990, {l_in} pairs): an HNN {l_hnn} ({l_hnn/max(l_in,1):.2%}), a HUN {l_hun} ({l_hun/max(l_in,1):.2%}); '
          f'examples of lcm not HNN (digits): {bad_l}')
print('gcd / lcm closure')
pairs(np.nonzero(hun)[0], 'HUN')
pairs(np.nonzero(rec)[0], 'h-records among HCN')
rng = np.random.default_rng(1); sub = np.sort(rng.choice(np.nonzero(lnn < 1000 * math.log(10))[0], 820, replace=False))
pairs(sub, 'random HCN below 10^1000 (same count)')
print('self-conjugate exponent diagrams (the exponent list equals its own conjugate):')
sc = [i for i in range(N) if (lambda e: len(e) == 0 or list(e) == [int((e >= j).sum()) for j in range(1, len(e) + 1)])(E[i][E[i] > 0])]
print('   HCN:', [(C.value(E[i], P), 'HUN' if hun[i] else '') for i in sc])
scx = [r for r in range(len(vals)) if (lambda e: list(e) == [int((e >= j).sum()) for j in range(1, len(e) + 1)])(X[r][X[r] > 0])]
print('   HNN:', [(vals[r] if vals[r] < 10**20 else f'<{len(str(vals[r]))} digits>', 'HCN' if isc[r] else '') for r in scx])
