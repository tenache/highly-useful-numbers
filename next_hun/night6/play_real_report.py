"""Summaries of steps.tsv for R1 play tests 2, 3, 4. usage: python -I play_real_report.py"""
import numpy as np
S = np.genfromtxt('steps.tsv', names=True, delimiter='\t')
dg, lv, B = S['digits'], S['lev'].astype(int), S['B']
P = np.vstack([S['price2'], S['price3'], S['price4'], S['price5']]).T
N = np.vstack([S['n2'], S['n3'], S['n4'], S['n5']]).T
r2 = P[:, 0] / B
bands = [(962, 5000), (5000, 20000), (20000, 50000), (50000, 96001)]
print('=== Test 3: does a carrier of q^2 exist, by price/B (share of steps) ===')
bins = [0, .1, .2, .3, .4, .45, .5, .6, .8, 1.0, 9]
print('band            ' + ' '.join(f'{a:.2f}-{b:<4}' for a, b in zip(bins[:-1], bins[1:])))
for a, b in bands:
    m = (dg >= a) & (dg < b)
    row = []
    for u, v in zip(bins[:-1], bins[1:]):
        mm = m & (r2 >= u) & (r2 < v)
        row.append(f'{(N[mm, 0] > 0).mean():5.2f}/{mm.sum():<4d}' if mm.sum() else '   -      ')
    print(f'{a:>6}-{b:<7} ' + ' '.join(row))
# per tooth: teeth = runs between level-2 steps
t2 = np.nonzero(lv == 2)[0]
paidmax, refmin, cross = [], [], 0
for s, e in zip(t2[:-1], t2[1:]):
    seg = slice(s, e)
    paid = r2[seg][N[seg, 0] > 0]; ref = r2[seg][N[seg, 0] == 0]
    if len(paid) and len(ref):
        paidmax.append(paid.max()); refmin.append(ref.min())
        cross += paid.max() > ref.min()
paidmax, refmin = np.array(paidmax), np.array(refmin)
print(f'teeth {len(paidmax)}: highest price/B ever paid per tooth: median {np.median(paidmax):.2f}, range {paidmax.min():.2f}-{paidmax.max():.2f}')
print(f'   lowest price/B refused per tooth: median {np.median(refmin):.2f}, range {refmin.min():.2f}-{refmin.max():.2f}; teeth where a higher price was paid than a lower one refused: {cross}')
print('\n=== Test 2: follow the money (items at levels 2-5) ===')
for a, b in bands:
    m = (dg >= a) & (dg < b)
    no2 = m & (N[:, 0] == 0)
    anyc = N.sum(axis=1) > 0
    best = P.min(axis=1) / B
    print(f'{a:>6}-{b:<7} steps {m.sum():5d}  no q^2 carrier {no2.sum():5d}  of those with a carrier at level 3-5: {(anyc[no2]).mean() if no2.any() else 0:.2f}'
          f'   no carrier at any level 2-5: {(m & ~anyc).sum():4d}   cheapest item/B median {np.median(best[m]):.3f} max {best[m].max():.2f}   q^2/B max {r2[m].max():.2f}')
    if (m & ~anyc).any():
        w = m & ~anyc
        print(f'          steps with nothing carried: cheapest item/B min {best[w].min():.2f} median {np.median(best[w]):.2f}')
print('share of carriers by level (all steps with any carrier): ', ' '.join(f'L{k+2}:{(N[:, k] > 0).mean():.2f}' for k in range(4)))
print('\n=== Test 4: copies in the cloud: change of B from one step to the next ===')
rat = B[1:] / B[:-1]; nxt = lv[1:]
for a, b in bands:
    m = (dg[1:] >= a) & (dg[1:] < b)
    for name, mm in (('after a level-1 step', m & (nxt == 1)), ('after a level>=2 step', m & (nxt >= 2))):
        d = np.abs(np.log(rat[mm]))
        print(f'{a:>6}-{b:<7} {name:22s} n {mm.sum():5d}  |change| median {np.median(d)*100:5.2f}%  90% {np.quantile(d, .9)*100:5.2f}%  max {d.max()*100:6.1f}%')
