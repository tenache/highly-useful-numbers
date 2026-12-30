"""Round 4 (2): R1b at level-2 resets; no-lead rate at levels 2-5 by size."""
import pickle, numpy as np
from scipy.stats import mannwhitneyu
from gaptest import LPR
S = np.load('far/spec22k.npz'); a_ = S['a']; b_ = S['b']; B = S['B']; L2 = S['L2']; eps = S['eps']; dgS = S['dg']
C = np.load('far/lev22000.npy'); h = np.load('far/h22000.npy')
cum = np.concatenate([[0.], np.cumsum(LPR)]); dg = cum[C.astype(np.int64)].sum(1) / np.log(10)
G = pickle.load(open('far/gap22000.pkl', 'rb'))['rows']
rows = [r for r in G if r['dg'] > 962]
bands = [(962, 5200), (5200, 10000), (10000, 15000), (15000, 22100)]
def interval_of(j):
    i = np.searchsorted(a_, j, side='right') - 1
    return i if 0 <= i < len(a_) and a_[i] <= j <= b_[i] else None
res = []
for r in rows:
    i = interval_of(r['b'])
    if i is None: continue
    j = r['b']; c2a = int(C[a_[i], 1]); c2 = int(C[j, 1]); e = eps[i]
    own = sum(e * LPR[t] - np.log(1.5) for t in range(c2a, c2)) if c2 > c2a else 0.0
    # the interval just before the reset (where an HCN would have had to lead), too
    res.append((r['dg'], L2[i] / B[i], own / B[i], (L2[i - 1] / B[i - 1]) if i > 0 else np.nan, r['gain'] < 0))
R = np.array(res, float)
print('level-2 resets past 962 digits located in an SHCN interval: %d of %d' % (len(R), len(rows)))
allr = L2 / B
for lo, hi in bands:
    s = (R[:, 0] >= lo) & (R[:, 0] < hi); t = (dgS >= lo) & (dgS < hi)
    print('  %5d-%5d: resets %2d | L2max/B at reset interval: median %.2f (min %.2f) | previous interval %.2f | all intervals in band: median %.2f, share with L2 = 0: %.2f | record\'s own L2/B median %.2f' % (
        lo, hi, s.sum(), np.median(R[s, 1]), R[s, 1].min(), np.nanmedian(R[s, 3]), np.median(allr[t]), np.mean(allr[t] == 0), np.median(R[s, 2])))
f = R[:, 4] == 1
print('L2max/B at reset interval: C3 fail median %.2f vs ok %.2f (MW p %.2g); own L2/B fail %.2f vs ok %.2f (p %.2g)' % (
    np.median(R[f, 1]), np.median(R[~f, 1]), mannwhitneyu(R[f, 1], R[~f, 1]).pvalue, np.median(R[f, 2]), np.median(R[~f, 2]), mannwhitneyu(R[f, 2], R[~f, 2]).pvalue))
# no-lead rate at levels 2-5, all records, by size
rec = []; m = -1
for j in range(len(h)):
    if h[j] > m: m = h[j]; rec.append(j)
rec = np.array(rec); pm = np.maximum.accumulate(C[:, :6], axis=0)
prev = np.vstack([np.zeros((1, 6), C.dtype), pm[:-1]])
lead = prev[rec, 1:5] - C[rec, 1:5]        # levels 2..5
nolead = (lead <= 0).all(1); nolead24 = (lead[:, :3] <= 0).all(1); no2 = lead[:, 0] <= 0
d = dg[rec]
print('\nrecords: share with NO lead at levels 2-5 | at 2-4 | at level 2, by size:')
for lo, hi in [(962, 2000), (2000, 3500), (3500, 5200), (5200, 8000), (8000, 11000), (11000, 15000), (15000, 18500), (18500, 22100)]:
    s = (d >= lo) & (d < hi)
    print('  %5d-%5d: records %4d | no lead 2-5: %.3f (%d) | 2-4: %.3f | level 2: %.3f' % (lo, hi, s.sum(), nolead[s].mean(), nolead[s].sum(), nolead24[s].mean(), no2[s].mean()))
big = d > 962
from scipy.stats import spearmanr, linregress
# trend test: logistic-free: Spearman of indicator vs digits
print('trend (Spearman, indicator vs digits, records past 962): no lead 2-5 rho %.3f p %.2g; level 2 rho %.3f p %.2g' % (*spearmanr(d[big], nolead[big]), *spearmanr(d[big], no2[big])))
print('no lead at 2-5 records past 962: digits', np.round(d[big & nolead], 0).astype(int).tolist()[:40])
