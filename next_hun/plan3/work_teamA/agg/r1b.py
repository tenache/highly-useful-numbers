"""R1b test: per step, cost of squaring the next prime q beyond y (eps*ln(q/y)) relative to B_i,
and whether some HCN of the step squares q (reach >= q - y). Also level-2 spend vs B exponents."""
import sys, glob, re, math
import numpy as np
A = []
for f in glob.glob(sys.argv[1] + '/a*.agg'):
    a = np.loadtxt(f, ndmin=2)
    if a.size: A.append(a)
A = np.vstack(A)
eps = A[:, 2]; y = 1.5 ** (1 / eps); x = 2 ** (1 / eps)
B = A[:, 6]; L2 = A[:, 8]; reach = A[:, 9]; q = A[:, 12]
cost = eps * np.log(q / y)          # cost of squaring the first prime past y
r = cost / B
hit = reach >= (q - y) - 1e-9
bins = [0, .1, .2, .3, .4, .5, .6, .8, 1.0, 1.5, 100]
print('cost(next square)/B   steps   share with an HCN squaring it')
for lo, hi in zip(bins[:-1], bins[1:]):
    m = (r >= lo) & (r < hi)
    if m.sum():
        print(f'[{lo:.1f},{hi:.1f})   {m.sum():6d}   {hit[m].mean():.2f}')
# second prime past y: need the prime list; approximate by cost to reach (reach) : distribution of eps*ln((y+reach)/y)/B
c_reach = eps * np.log((y + reach) / y) / B
print('largest single-prime cost reached, eps*ln((y+reach)/y)/B: quantiles 10/50/90%:', np.quantile(c_reach, [.1, .5, .9]).round(3))
lx = np.log(x)
s = np.polyfit(lx, np.log(np.maximum(L2, 1e-12)), 1)[0]; s2 = np.polyfit(lx, np.log(B), 1)[0]
print(f'per-step fits over all steps: B ~ x^{s2:.3f}, max level-2 spend ~ x^{s:.3f}  (steps: {len(A)})')
