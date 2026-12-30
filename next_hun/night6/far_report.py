"""Fits on far_run.tsv (exact windows) joined with the table windows (windows.tsv, 962-96,000 digits) and night 4's
1-2M digit sweeps: budget B and HCN per window against x (the largest prime), and the price of the next square."""
import math, numpy as np
rows = []
for l in open('far_run.tsv').read().splitlines()[1:]:
    v = l.split('\t')
    if len(v) < 8: continue
    rows.append((float(v[0]), int(v[2]), float(v[3]), float(v[4]), int(v[5]), int(v[6])))
r = np.array(sorted(set(rows)))
x, n, B, p2, c2, ca = r.T
w = np.genfromtxt('windows.tsv', names=True, delimiter='\t'); wx = w['digits'] * math.log(10)
def fit(xx, yy):
    s, c = np.polyfit(np.log(xx), np.log(yy), 1); return s, math.exp(c)
print(f'exact far windows: {len(r)}, x from {x.min():.3g} to {x.max():.3g} (digits {x.min()/math.log(10):.2e} to {x.max()/math.log(10):.2e})')
for lo, hi in ((1e7, 1e9 + 1), (1e9, 1e11 + 1), (1e7, 1e11 + 1)):
    m = (x >= lo) & (x < hi)
    sB, cB = fit(x[m], B[m]); sn, cn = fit(x[m], n[m])
    print(f'  x {lo:.0e}-{hi:.0e}: B ~ {cB:.3f} x^{sB:.3f}   HCN/window ~ {cn:.2f} x^{sn:.3f}   ({m.sum()} windows)')
m = wx > 5200 * math.log(10)
sB, cB = fit(wx[m], w['B'][m]); sn, cn = fit(wx[m], w['nhcn'][m])
print(f'  tables 5,200-96,000 digits: B ~ x^{sB:.3f}, HCN/window ~ x^{sn:.3f}')
allx = np.r_[wx[m], x]; allB = np.r_[w['B'][m], B]; alln = np.r_[w['nhcn'][m], n]
sB, cB = fit(allx, allB); sn, cn = fit(allx, alln)
print(f'  everything 5,200 digits - 1e11: B ~ {cB:.3f} x^{sB:.3f}, HCN/window ~ {cn:.2f} x^{sn:.3f}')
print(f'  next square: price/B max {np.max(p2/B):.2e} (ditch needs > 1); share of window HCN carrying it: min {np.min(c2/n):.2f}, median {np.median(c2/n):.2f}')
# R1a margin: Dudek worst gap at y = x^0.585 costs W = eps*ln(1 + D/y), D = (4/pi) sqrt(y) ln y
y = x ** (math.log(1.5) / math.log(2)); eps = math.log(2) / np.log(x)
D = 4 / math.pi * np.sqrt(y) * np.log(y); Wd = eps * np.log1p(D / y)
print(f'  Dudek worst-case ditch cost / B: max {np.max(Wd/B):.3f} (C3 safe if < 1), at x {x[np.argmax(Wd/B)]:.3g}')
