"""C3 made explicit with Dudek's gap bound (PALOMAR-2026-11-01-000028, Thm 2, under RH):
for every real t >= 2 there is a prime in [t - D(t), t], D(t) = (4/pi) sqrt(t) log t.
So the next prime q after the squaring threshold y satisfies q <= y + D(q) ~ y + D(y).
Cost of squaring q at an SHCN step: eps * ln(q/y). Worst case allowed by Dudek: W = eps * ln(1 + D(y)/y).
Compare W with the largest benefit B of the step (.agg col 6). C3's reach part is safe when W is a small
fraction of B (data: q is squared 99% of the time when its cost <= 0.1 B, 89% at 0.1-0.2 B).
Columns of .agg: i dg eps p_step a_step n bmax bmed l2max reach nsq nah q_next gap_q ..."""
import sys, glob, re, math
import numpy as np
TH = math.log(1.5) / math.log(2)
D = lambda t: 4 / math.pi * math.sqrt(t) * math.log(t)
rows = []
for d in sys.argv[1:]:
    for f in glob.glob(d + '/a*.agg'):
        A = np.loadtxt(f, ndmin=2)
        if A.size == 0: continue
        A = A[A[:, 5] > 0]
        for r in A:
            eps, B = r[2], r[6]
            x = 2 ** (1 / eps); y = 1.5 ** (1 / eps)
            W = eps * math.log1p(D(y) / y)
            act = eps * math.log(r[12] / y) if r[12] > y else float('nan')   # actual cost of the real next prime
            rows.append((r[1], x, y, B, W, act))
R = np.array(sorted(rows))
dg, x, y, B, W, act = R.T
print(f'{len(R)} steps, {dg.min():.0f} to {dg.max():.0f} digits')
lx = np.log(x)
for lo, lab in ((0, 'all'), (np.searchsorted(dg, 34000), 'from 34k digits')):
    s, c = np.polyfit(lx[lo:], np.log(B[lo:]), 1)
    print(f'fit B ~ {math.exp(c):.3g} x^{s:.3f} ({lab})')
    # W(x) closed form along the SHCN path, and the fitted B: find where W <= k*B
    for k in (1.0, 0.2, 0.1):
        for L in np.linspace(5, 400, 40000):
            xx = math.exp(L); e = math.log(2) / L; yy = xx ** TH
            if e * math.log1p(D(yy) / yy) <= k * math.exp(c) * xx ** s:
                print(f'   W <= {k} B from x = e^{L:.1f} = 10^{L/math.log(10):.1f}, i.e. HCN of about 10^{L/math.log(10)-0.36+math.log10(xx):.1f} digits'); break
        else: print(f'   W <= {k} B: not before x = e^400')
print('\nby band:  digits   median W/B   max W/B   median actual cost/B   max actual/B')
for a, b in ((962, 5000), (5000, 34000), (34000, 300000), (300000, 2.1e6)):
    m = (dg >= a) & (dg < b)
    if m.any():
        print(f'  {a:>8.0f}-{b:<8.0f} {np.median(W[m]/B[m]):10.2f} {np.max(W[m]/B[m]):9.2f} {np.nanmedian(act[m]/B[m]):14.3f} {np.nanmax(act[m]/B[m]):14.3f}')
