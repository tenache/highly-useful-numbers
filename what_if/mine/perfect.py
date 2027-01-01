"""What if we ask for the strictest usefulness: an HCN divisible by EVERY smaller HCN? And: which HCN are exactly twice
the previous HCN (the only way such a number can happen), and when does 3m/2 guarantee an HCN between m and 2m?"""
import sys, math; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); import common as C
import numpy as np
D = int(sys.argv[1]) if len(sys.argv) > 1 else 1990
d = C.load(D); E = d['E'].astype(int); P = d['P']; h = d['h']; lnn = d['lnn']; N = len(h)
print(f'HCN below 10^{D} divisible by every smaller HCN:', [C.value(E[i], P) for i in np.nonzero(h == np.arange(1, N + 1))[0]])
dbl = [i for i in range(1, N) if E[i, 0] == E[i - 1, 0] + 1 and (E[i, 1:] == E[i - 1, 1:]).all()]
print('HCN equal to twice the previous HCN:', [C.value(E[i], P) for i in dbl])
print('largest ratio of consecutive HCN above 10^4:', round(math.exp(np.diff(lnn)[lnn[1:] > math.log(1e4)].max()), 4))
bad = [i for i in range(N) if E[i, 0] < E[i, 1] + 2]
print('HCN where 3m/2 does not have more divisors (a2 < a3 + 2):', len(bad), '; the largest has', int(lnn[bad[-1]] / math.log(10)) + 1, 'digits')
hun = np.nonzero(d['hun'])[0]; i = hun[-1]
print(f'last HUN: divisible by {h[i]} of the {i + 1} HCN up to it (1 and itself included), missing {i + 1 - h[i]}')
