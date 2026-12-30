"""R1b jump test on synthetic prime gaps after 997 (night 4; Team A ran it after 271, plan3/work_teamA/gap).
For each step with y in the gap (271 < y < q'), the first prime past y is q' (beyond the gap): its cost is eps*ln(q'/y).
hit = some HCN of the step squares q' (reach >= q' - y). Compare hit rate against cost/B with the control run."""
import glob, math, sys
import numpy as np

bins = [0, .1, .2, .3, .4, .6, .8, 1.0, 1.5, 3, 100]
for f in sorted(glob.glob(sys.argv[1] + '/g_*.agg')):
    A = np.loadtxt(f, ndmin=2)
    eps = A[:, 2]; y = 1.5 ** (1 / eps); B = A[:, 6]; reach = A[:, 9]; q = A[:, 12]; gapq = A[:, 13]
    c = eps * np.log(q / y) / B
    hit = reach >= (q - y) - 1e-9
    name = f.split('g_')[-1][:-4]
    if name == 'none':
        m = (y > 985) & (y < 1100)
    else:
        lo, hi = (int(t) for t in name.split('_'))
        m = (y > lo - 1) & (y < q) & (gapq > 20)
    print(f'== {name}: steps in scope {m.sum()}, gap sizes {sorted(set(gapq[m].astype(int)))[:6]}')
    for a, b in zip(bins[:-1], bins[1:]):
        k = m & (c >= a) & (c < b)
        if k.sum():
            print(f'   cost/B [{a:.1f},{b:.1f}): {k.sum():4d} steps, q\'^2 carried by some HCN: {hit[k].mean():.2f}')
    if name != 'none':
        k = np.where(m & hit)[0]
        if len(k):
            j = k[0]
            print(f'   first step with an HCN carrying q\'^2: y = {y[j]:.1f}, q\' = {q[j]:.0f}, cost/B = {c[j]:.2f}, B = {B[j]:.2e}')
        else:
            print('   no HCN carries q\'^2 while y is in the gap')
