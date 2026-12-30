"""Gap worlds (night 4): the real world, gap 60 (primes 272-330 removed), gap 130 (272-400), to 13,500 digits.
Checks Team A's counts for the gap-60 world (HCN to 9,300 digits: 359,928 against 377,355 real; records from
5,000 to 9,300: 1,114 against 1,156), then per 500-digit band: records, records not ruled out (normal certify),
and the share whose best active swap (no small primes) fails.
usage: python -I analyse.py   (from night4/gapworld)
"""
import math
import numpy as np

def primes_without(n, gap):
    lim = 400000
    s = np.ones(lim, bool); s[:2] = False
    for q in range(2, int(lim ** .5) + 1):
        if s[q]:
            s[q * q::q] = False
    p = np.nonzero(s)[0]
    if gap:
        p = p[(p < gap[0]) | (p > gap[1])]
    return p[:n]

worlds = [('none', None), ('272_330', (272, 330)), ('272_400', (272, 400))]
res = {}
for name, gap in worlds:
    lev = np.load(f'lev_{name}.npy').astype(np.int64); h = np.load(f'h_{name}.npy')
    pr = primes_without(int(lev[:, 0].max()) + 8, gap)
    cl = np.concatenate([[0.0], np.cumsum(np.log10(pr))])
    dg = cl[lev].sum(axis=1)
    rec = np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]
    cert = [l.rstrip('\n').split('\t') for l in open(f'cert_{name}.tsv')][1:]
    cex = [l.rstrip('\n').split('\t') for l in open(f'certex_{name}.tsv')][1:]
    d = np.array([float(c[0]) for c in cert]); gain = np.array([int(c[4]) for c in cert])
    act = np.array([int(c[8]) if c[9] != '()' else -10**9 for c in cex])
    print(f'== {name}: HCN to 9,300 digits {int((dg <= 9300).sum()):,}; records 5,000-9,300: {int(((dg[rec] > 5000) & (dg[rec] <= 9300)).sum()):,}; '
          f'records 5,000-13,400 not ruled out: {int((gain < 0).sum())} of {len(gain)}')
    res[name] = (d, act)
print('\nShare of records whose best active swap fails (no small primes), per band:')
print('digits        ' + ''.join(f'{n:>16}' for n, _ in worlds))
for lo in range(5000, 13400, 500):
    row = f'{lo:>5}-{lo + 500:<6}  '
    for n, _ in worlds:
        d, a = res[n]
        m = (d > lo) & (d <= lo + 500)
        row += f'{(a[m] < 0).mean():>9.0%} ({m.sum():>4})' if m.sum() else f'{"-":>16}'
    print(row)
