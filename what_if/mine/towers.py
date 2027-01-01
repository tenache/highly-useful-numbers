"""What if a HUN is good for nested units? A tower is a chain 1 | a | b | ... | n of HCN, each dividing the next
(like day -> hours -> minutes). Which numbers carry the tallest towers, and what share of the smaller HCN divide them?"""
import sys, math; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); import common as C
import numpy as np
d = C.load(1100); E, h, hun, rec, lnn = d['E'], d['h'], d['hun'], d['rec'], d['lnn']
dig = lnn / math.log(10); M = int((dig < 300).sum()); E = E[:M].astype(np.int16)
L = np.ones(M, int)
for i in range(1, M):
    div = np.all(E[:i] <= E[i], axis=1)
    L[i] = 1 + L[:i][div].max()
Lrec = L > np.maximum.accumulate(np.concatenate([[0], L[:-1]]))
print(f'HCN below 10^300: {M}. Tallest tower ending at n: records of tower height happen at {Lrec.sum()} HCN; '
      f'{(Lrec & hun[:M]).sum()} of them are HUN ({hun[:M].sum()} HUN in range)')
print('HUN are tower-height records:', (Lrec[hun[:M]]).mean().round(3), '| h-records are:', Lrec[rec[:M]].mean().round(3))
cov = h[:M] / np.arange(1, M + 1)
print('share of the smaller HCN (1 included) that divide n, median: all HCN', np.median(cov).round(3),
      '| HUN', np.median(cov[hun[:M]]).round(3))
for i in np.nonzero(hun[:M])[0][[3, 10, 20, 40, 60, 80, 94]]:
    print(f'   HUN with {dig[i]:.0f} digits: tower height {L[i]}, divisible by {h[i]} of the {i+1} HCN up to it ({cov[i]:.0%})')
