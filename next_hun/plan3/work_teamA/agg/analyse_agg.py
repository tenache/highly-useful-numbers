"""Round 4: per-step aggregates from rustA `spectrum ... .agg`.
Columns: i dg eps p_step a_step n bmax bmed l2max reach nsq nah q_next gap_q  lev1..lev8 small(2,3,5,7)  (spend of the max-benefit HCN)
"""
import sys, glob, re, math
import numpy as np

TH = math.log(1.5) / math.log(2)
files = sorted(glob.glob(sys.argv[1] + '/a*.agg'), key=lambda p: int(re.findall(r'a(\d+)\.agg', p)[0]))
rows = []
for f in files:
    D = int(re.findall(r'a(\d+)\.agg', f)[0])
    A = np.loadtxt(f, ndmin=2)
    if A.size == 0:
        continue
    A = A[A[:, 5] > 0]
    eps = A[:, 2]; x = 2 ** (1 / eps); y = 1.5 ** (1 / eps)
    B = A[:, 6]; L2 = A[:, 8]; reach = A[:, 9]; small = A[:, 22]; lev2 = A[:, 15]
    rows.append(dict(D=D, x=np.median(x), y=np.median(y), n=len(A), Bmed=np.median(B), Bmax=B.max(), Bq90=np.quantile(B, .9),
                     l2share=np.median(L2 / B), l2max_over_Bmax=L2.max() / B.max(), reach_med=np.median(reach), reach_max=reach.max(),
                     small_share=np.median(small / B), lev2_share=np.median(lev2 / B), hcn=np.median(A[:, 5]),
                     frac_l2_half=np.mean(L2 >= 0.5 * B)))
print(f"{'D':>7} {'x':>8} {'steps':>5} {'HCN/step':>8} {'B med':>9} {'B max':>9} {'L2/B med':>8} {'L2>=B/2':>7} {'small@max':>9} {'lev2@max':>8} {'reach med':>9} {'reach/sqrt(y)ln y':>8}")
for r in rows:
    print(f"{r['D']:>7} {r['x']:>8.0f} {r['n']:>5} {r['hcn']:>8.0f} {r['Bmed']:>9.3e} {r['Bmax']:>9.3e} {r['l2share']:>8.2f} {r['frac_l2_half']:>7.2f} {r['small_share']:>9.2f} {r['lev2_share']:>8.2f} {r['reach_med']:>9.1f} {r['reach_med']/(math.sqrt(r['y'])*math.log(r['y'])):>8.3f}")
if len(rows) >= 5:
    lx = np.log([r['x'] for r in rows]); ly = np.log([r['y'] for r in rows])
    def fit(key, lo=0, against=lx):
        v = np.log([r[key] for r in rows])
        s, c = np.polyfit(against[lo:], v[lo:], 1)
        res = v[lo:] - (s * against[lo:] + c)
        # standard error of the slope
        se = math.sqrt(np.sum(res ** 2) / max(1, len(res) - 2) / np.sum((against[lo:] - against[lo:].mean()) ** 2))
        return -s, se, math.exp(c)
    for lo in (0, len(rows) // 3, len(rows) // 2):
        D0 = rows[lo]['D']
        for key in ('Bmed', 'Bq90', 'Bmax'):
            g, se, c = fit(key, lo)
            print(f'from D={D0}: gamma({key}) = {g:.3f} +- {se:.3f}   (B ~ {c:.3g} x^-{g:.3f})')
        g, se, c = fit('hcn', lo)
        print(f'from D={D0}: HCN per step ~ x^{-g:.3f} +- {se:.3f}')
        g, se, c = fit('reach_med', lo, ly)
        print(f'from D={D0}: median level-2 reach ~ y^{-g:.3f} +- {se:.3f}  (run scale predicts (1-gamma/theta)/2; RH gap scale 0.5)')
    np.save(sys.argv[1] + '/rows.npy', rows, allow_pickle=True)
