"""Round 4 (a): cross-check Team A's per-step B against the exact table; refit gamma with several estimators."""
import glob, re, math, numpy as np
S = np.load('far/spec22k.npz'); eps = S['eps']; B = S['B']; L2 = S['L2']; dg = S['dg']; x = 2 ** (1 / eps)
AG = r'C:/Users/thibbard/AppData/Local/Temp/claude/s/477360607333/scratchpad/plan/agentA/agg'
files = sorted(glob.glob(AG + '/a*.agg'), key=lambda p: int(re.findall(r'a(\d+)\.agg', p)[0]))
# 1. cross-validation on overlapping steps
order = np.argsort(eps); se_ = eps[order]
mt = 0; dB = []; dL = []
sizes = []
for f in files:
    D = int(re.findall(r'a(\d+)\.agg', f)[0]); A = np.loadtxt(f, ndmin=2)
    if A.size == 0: continue
    A = A[A[:, 5] > 0]; sizes.append((D, A))
    for row in A:
        i = np.searchsorted(se_, row[2]); 
        for t in (i - 1, i):
            if 0 <= t < len(se_) and abs(se_[t] - row[2]) < 1e-12 * row[2] + 1e-15:
                j = order[t]; mt += 1; dB.append(row[6] / B[j] - 1); dL.append(row[8] - L2[j])
print('cross-check: %d of Team A steps fall in my range and match by eps; max |B_A/B_B - 1| = %.2g; max |L2_A - L2_B| = %.2g' % (mt, np.max(np.abs(dB)) if dB else -1, np.max(np.abs(dL)) if dL else -1))
def ols(lx, ly):
    X = np.vstack([np.ones_like(lx), lx]).T; b, *_ = np.linalg.lstsq(X, ly, rcond=None); r = ly - X @ b
    se = math.sqrt(r @ r / (len(r) - 2) / np.sum((lx - lx.mean()) ** 2)); dw = np.sum(np.diff(r) ** 2) / (r @ r)
    rho = np.corrcoef(r[:-1], r[1:])[0, 1]
    return -b[1], se, dw, rho, r
def fitll(lx, ly):   # log B = c - g log x + beta log log x
    X = np.vstack([np.ones_like(lx), lx, np.log(lx)]).T; b, *_ = np.linalg.lstsq(X, ly, rcond=None); r = ly - X @ b
    cov = (r @ r / (len(r) - 3)) * np.linalg.inv(X.T @ X)
    return -b[1], math.sqrt(cov[1, 1]), b[2], math.sqrt(cov[2, 2])
# 2. Team A's 42 sizes, refit
stat = {'min': np.min, 'q10': lambda v: np.quantile(v, .1), 'median': np.median, 'q90': lambda v: np.quantile(v, .9), 'max': np.max}
lxA = np.log([np.median(2 ** (1 / A[:, 2])) for D, A in sizes])
print('\nTeam A data, %d sizes, %d to %d digits:' % (len(sizes), sizes[0][0], sizes[-1][0]))
for nm, f in stat.items():
    ly = np.log([f(A[:, 6]) for D, A in sizes]); g, se, dw, rho, r = ols(lxA, ly)
    neff = len(ly) * (1 - rho) / (1 + rho) if rho > 0 else len(ly)
    g2, se2, beta, seb = fitll(lxA, ly)
    gp, _, _, _, _ = ols(lxA, ly - np.log(lxA)); gm, _, _, _, _ = ols(lxA, ly + np.log(lxA))
    print('  %-6s gamma %.3f +- %.3f (OLS) | resid lag-1 corr %.2f, DW %.2f -> SE x%.1f = %.3f | with (log x)^beta free: gamma %.3f +- %.3f, beta %.2f +- %.2f | beta fixed +1: %.3f, -1: %.3f' % (
        nm, g, se, rho, dw, math.sqrt(len(ly) / max(neff, 2)), se * math.sqrt(len(ly) / max(neff, 2)), g2, se2, beta, seb, gp, gm))
# 3. my exact per-interval data 1,000-22,000 digits: same estimators on log-spaced 120-digit windows, and per-interval
print('\nExact table, %d intervals, 1,000-22,000 digits (x %.0f-%.0f):' % (len(B), x.min(), x.max()))
cent = np.exp(np.linspace(np.log(1000), np.log(21800), 22))
win = [np.flatnonzero((dg >= c) & (dg < c + 120)) for c in cent]
lxw = np.log([np.median(x[w_]) for w_ in win])
for nm, f in stat.items():
    ly = np.log([f(B[w_]) for w_ in win]); g, se, dw, rho, r = ols(lxw, ly)
    print('  windows %-6s gamma %.3f +- %.3f (22 windows, lag-1 corr %.2f)' % (nm, g, se, rho))
g, se, dw, rho, r = ols(np.log(x), np.log(B)); print('  per-interval OLS (all %d): gamma %.3f +- %.3f, lag-1 resid corr %.2f' % (len(B), g, se, rho))
# Team A on the same range only
sub = [(D, A) for D, A in sizes if D <= 22000]
ly = np.log([np.median(A[:, 6]) for D, A in sub]); g, se, *_ = ols(np.log([np.median(2 ** (1 / A[:, 2])) for D, A in sub]), ly)
print('  Team A sizes <= 22,000 digits only (%d sizes): median gamma %.3f +- %.3f' % (len(sub), g, se))
# 4. how low does B go? ratio of min to median in windows
print('\nmin/median B per window: %s' % np.round([B[w_].min() / np.median(B[w_]) for w_ in win], 2).tolist())
print('Team A sizes min/median: %s' % np.round([A[:, 6].min() / np.median(A[:, 6]) for D, A in sizes], 2).tolist())
