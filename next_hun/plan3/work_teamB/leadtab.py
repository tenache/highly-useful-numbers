"""Crosstab C3 failure at level-2 resets against leads at levels 2-4 (lead_k = max over earlier HCN of c_k(h) - c_k(n'))."""
import sys, pickle, numpy as np
from scipy.stats import fisher_exact, mannwhitneyu
D = pickle.load(open(sys.argv[2], 'rb')); C = np.load(sys.argv[1], mmap_mode='r'); lo = float(sys.argv[3])
rows = [r for r in D['rows'] if r['dg'] > lo]
fail = np.array([r['gain'] is None or r['gain'] < 0 for r in rows])
pm = np.maximum.accumulate(np.asarray(C[:, :4]), axis=0)
lead = np.array([[int(pm[r['b'] - 1, k]) - int(C[r['b'], k]) for k in (1, 2, 3)] for r in rows])
g = np.array([r['g'] for r in rows]); gain = np.array([r['gain'] if r['gain'] is not None else -999 for r in rows])
def tab(name, s):
    t = [[int((fail & s).sum()), int((~fail & s).sum())], [int((fail & ~s).sum()), int((~fail & ~s).sum())]]
    print('%-34s fail %2d/%2d (%3.0f%%) | else fail %2d/%2d (%3.0f%%) | Fisher p %.2g' % (name, t[0][0], s.sum(), 100 * t[0][0] / max(1, s.sum()), t[1][0], (~s).sum(), 100 * t[1][0] / max(1, (~s).sum()), fisher_exact(t)[1]))
print('resets past %g digits: %d, C3 fails %d' % (lo, len(rows), fail.sum()))
tab('lead2 <= 0 (frontier at level 2)', lead[:, 0] <= 0)
tab('all leads 2-4 <= 0', (lead <= 0).all(1))
tab('lead2<=0 and some lead3/4 > 0', (lead[:, 0] <= 0) & (lead[:, 1:] > 0).any(1))
tab('g >= 2', g >= 2)
tab('g >= 2 among lead2 <= 0', (g >= 2)[lead[:, 0] <= 0] if False else (g >= 2) & (lead[:, 0] <= 0))
s = lead[:, 0] <= 0
print('within lead2<=0: g median fail %.2f ok %.2f, MW p %.2g (n=%d)' % (np.median(g[s & fail]), np.median(g[s & ~fail]), mannwhitneyu(g[s & fail], g[s & ~fail]).pvalue, s.sum()))
s2 = lead[:, 0] > 0
if (s2 & fail).sum(): print('within lead2>0: g median fail %.2f ok %.2f, MW p %.2g (n=%d)' % (np.median(g[s2 & fail]), np.median(g[s2 & ~fail]), mannwhitneyu(g[s2 & fail], g[s2 & ~fail]).pvalue, s2.sum()))
print('fails with lead2>0:', [(round(r['dg']), int(l[0]), int(l[1]), int(l[2]), r['gain'], round(r['g'], 2)) for r, l, f in zip(rows, lead, fail) if f and l[0] > 0])
print('worst fails:', sorted([(r['gain'], round(r['dg']), tuple(int(x) for x in l)) for r, l, f in zip(rows, lead, fail) if f])[:8])
print('ok with all leads <= 0:', [(round(r['dg']), r['gain'], r['swap']) for r, l, f in zip(rows, lead, fail) if not f and (l <= 0).all()])
