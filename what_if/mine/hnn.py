"""What about the HNN (divisible by more HCN than any smaller number)? And: the divisor champions AMONG the HNN
(HNN with more divisors than every smaller HNN), instead of requiring 'HCN'. Symmetric: the h-champions among the HCN."""
import sys, math, bisect; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); import common as C
import numpy as np
d = C.load(1990); E = d['E']; hun = d['hun']; rec = d['rec']; lnn = d['lnn']; hh_hcn = d['h']
P = C.primes_upto(60000); vals, hh, isc, X = C.hnn(P); M = len(vals)
dig = np.array([len(str(v)) for v in vals])
lt = (np.log1p(X.astype(float))).sum(1)                       # ln tau
short = lambda v: v if v < 10**18 else f'<{len(str(v))} digits>'
print(f'HNN below 10^2000: {M}; HCN among them (= HUN): {isc.sum()}; per 250 digits:', np.histogram(dig, bins=range(0, 2001, 250))[0].tolist())
# divisor champions among HNN
best = -1; champ = []
for r in range(M):
    if lt[r] > best + 1e-9: best = lt[r]; champ.append(r)
champ = np.array(champ)
print(f'\nA. divisor champions among HNN: {len(champ)}; of them HCN (= HUN): {isc[champ].sum()} (all {isc.sum()} HUN are champions: {set(np.nonzero(isc)[0]) <= set(champ)})')
print('   per 250 digits:', np.histogram(dig[champ], bins=range(0, 2001, 250))[0].tolist(), '; after 961 digits:', int((dig[champ] > 961).sum()))
print('   first 45 terms:', [short(vals[r]) for r in champ[:45]])
print('   the non-HCN champions among the first 45:', [short(vals[r]) for r in champ[:45] if not isc[r]])
# how far the late champions are from being HCN: their tau versus the largest tau of any smaller-or-equal number (an HCN)
hv = lnn; htau = np.log1p(E.astype(float)).sum(1); htau_best = np.maximum.accumulate(htau)
late = [r for r in champ if dig[r] > 961 and dig[r] < 1985]
ratio = [lt[r] - htau_best[bisect.bisect_right(hv, math.log(vals[r])) - 1] for r in late]
print(f'   late champions (961-1985 digits): {len(late)}; ln tau(champion) - ln tau(best HCN below it): median {np.median(ratio):.2f}, max {max(ratio):.2f}')
# B. h-champions among HCN (h-records among HCN)
ri = np.nonzero(rec)[0]
print(f'\nB. h-champions among HCN below 10^1990: {len(ri)}; first 45:', [short(C.value(E[i], P)) for i in ri[:45]])
print('   the non-HUN ones among the first 45:', [short(C.value(E[i], P)) for i in ri[:45] if not hun[i]])
# C. structure of the HNN sequence itself
div_next = np.all(X[:-1] <= X[1:], axis=1)
print(f'\nC. consecutive HNN where the next is a multiple: {div_next.sum()} of {M - 1}')
steps = {}
for r in range(M - 1):
    df = X[r + 1].astype(int) - X[r]
    key = ('x' + str(int(df.sum())) if (df >= 0).all() else 'trade ' + str(int(df[df > 0].sum())) + '/' + str(int(-df[df < 0].sum())))
    steps[key] = steps.get(key, 0) + 1
print('   step kinds:', dict(sorted(steps.items(), key=lambda x: -x[1])[:10]))
chk = [r for r in range(M) if np.all(X[r] <= X[r + 1:], axis=1).all()] if M < 5000 else []
print(f'   HNN dividing every later HNN: {len(chk)}; the largest: {short(vals[chk[-2]]) if len(chk) > 1 else None} (the last one listed is trivially the last HNN)')
print('   h of consecutive HNN: increments 1 in', int((np.diff(hh) == 1).sum()), 'of', M - 1, 'steps')
