"""Statistics for C3 at level-2 resets vs gap and window counts. Usage: python gapstats.py <gaptest.pkl> [min_digits]"""
import sys, pickle, numpy as np
from scipy.stats import mannwhitneyu, spearmanr
D = pickle.load(open(sys.argv[1], 'rb')); lo = float(sys.argv[2]) if len(sys.argv) > 2 else 962
rows = [r for r in D['rows'] if r['dg'] > lo]
dg = np.array([r['dg'] for r in rows]); gain = np.array([r['gain'] if r['gain'] is not None else -10**9 for r in rows], float)
fail = gain < 0; Lv = np.array([r['L'] for r in rows], float)
print('level-2 resets past %d digits: %d (to %.0f digits) | C3 active fails: %d (%.0f%%)' % (lo, len(rows), D['dg_last'], fail.sum(), 100 * fail.mean()))
bands = [(lo, 5200), (5200, 10000), (10000, 15000), (15000, 22100)]
for a, b in bands:
    s = (dg >= a) & (dg < b)
    if s.any(): print('  band %5d-%5d: resets %3d, fails %2d' % (a, b, s.sum(), fail[s].sum()))
band = np.digitize(dg, [b for a, b in bands[:-1]])
rng = np.random.default_rng(1)
def auc(x, y):  # P(x_fail > x_ok), ties 1/2
    return mannwhitneyu(x, y, alternative='two-sided').statistic / (len(x) * len(y))
def strat_perm(v, nperm=20000):
    obs = auc(v[fail], v[~fail]); cnt = 0
    for _ in range(nperm):
        f = fail.copy()
        for bb in np.unique(band):
            s = band == bb; f[s] = rng.permutation(f[s])
        if f.sum() and (~f).sum():
            cnt += abs(auc(v[f], v[~f]) - .5) >= abs(obs - .5) - 1e-12
    return obs, (cnt + 1) / (nperm + 1)
for name in ('g', 'W29', 'W45', 'lead2'):
    v = np.array([r[name] for r in rows], float)
    if fail.sum() == 0 or (~fail).sum() == 0: break
    mw = mannwhitneyu(v[fail], v[~fail], alternative='two-sided')
    a, ps = strat_perm(v)
    rho = spearmanr(v, gain / Lv).correlation
    print('%-6s median fail %7.2f | ok %7.2f | AUC(fail>ok) %.2f | Mann-Whitney p %.3g | band-stratified perm p %.3g | Spearman with gain/L %+.2f' % (
        name, np.median(v[fail]), np.median(v[~fail]), a, mw.pvalue, ps, rho))
g = np.array([r['g'] for r in rows])
for t in (0.5, 1.0, 1.5, 2.0):
    s = g >= t
    if s.any() and (~s).any(): print('  g >= %.1f: %3d resets, fail rate %.0f%% | g < %.1f: %3d resets, fail rate %.0f%%' % (t, s.sum(), 100 * fail[s].mean(), t, (~s).sum(), 100 * fail[~s].mean()))
