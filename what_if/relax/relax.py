"""What if we relax the definition of HUN?

A HUN is an HCN (more divisors than any smaller number) that is also an HNN (divisible by more HCN than any smaller
number). For each HCN n let  deficit(n) = max over m < n of h(m)  -  h(n).  The max is the h of the last HNN below n,
read from the independent HNN list (reference/first_search_hnn_2000_digits.txt, every HNN below 10^2000).
HUN <=> deficit <= -1. Relaxing: allow deficit <= t ("t-nearly useful"). Also: drop one of the two conditions."""
import sys, math, bisect; from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent)); import common as C
import numpy as np
D = int(sys.argv[1]) if len(sys.argv) > 1 else 1100
d = C.load(D); E, P, h, hun, rec, lnn = d['E'], d['P'], d['h'], d['hun'], d['rec'], d['lnn']
hnn = [(int(a), int(b), int(c)) for a, b, c in (l.split() for l in open(ROOT / 'reference' / 'first_search_hnn_2000_digits.txt'))]
hv = [x[0] for x in hnn]; hh = [x[1] for x in hnn]
vals = [C.value(e, P) for e in E]
deficit = np.empty(len(vals), int)
for i, n in enumerate(vals):
    j = bisect.bisect_left(hv, n) - 1          # last HNN strictly below n
    deficit[i] = (hh[j] if j >= 0 else 0) - h[i]
assert ((deficit <= -1) == hun).all(), 'deficit test disagrees with the HUN flags'
dig = lnn / math.log(10)
print('check: deficit <= -1 reproduces the 107 HUN exactly')
print('\n1. Drop "HCN" (keep HNN): HNN below 10^2000:', len(hnn), '; per 250 digits:',
      np.histogram([len(str(v)) for v in hv], bins=range(0, 2001, 250))[0].tolist())
print('   Drop "HNN" among all integers, keep the record among HCN only: h-records among HCN below 10^D:', int(rec.sum()),
      '; per 100 digits:', np.histogram(dig[rec], bins=range(0, D + 1, 100))[0].tolist())
print('\n2. t-nearly useful HCN: deficit <= t (t = -1 is HUN). count below 10^D | last one (digits) | count in the last 500 digits')
for t in [-1, 0, 1, 2, 3, 5, 10, 20, 50, 100]:
    s = deficit <= t
    print(f'   t={t:4d}: {s.sum():6d} | {dig[s].max():7.1f} | {(s & (dig > D - 500)).sum():6d}')
print('\n3. The smallest deficit reached by any HCN, per 100 digits:',
      [int(deficit[(dig >= a) & (dig < a + 100)].min()) for a in range(0, D, 100)])
print('   median deficit per 100 digits:', [int(np.median(deficit[(dig >= a) & (dig < a + 100)])) for a in range(0, D, 100)])
print(f'   max h(m) among all integers below 10^{D} vs best HCN:', hh[bisect.bisect_left(hv, 10 ** D) - 1], int(h.max()))
np.save(HERE / f'deficit_{D}.npy', deficit)
