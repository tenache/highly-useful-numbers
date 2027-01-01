"""HUN on the 'music of the primes': the zeros of the Riemann zeta function draw the wave psi(x) - x (explicit formula),
psi(x) = x - sum over zeros rho of x^rho / rho - ln(2 pi) - ln(1 - x^-2) / 2. An HCN is built from the primes up to its
largest prime p, so we mark each HUN at x = p on that wave. Zeros computed here with the Riemann-Siegel formula."""
import sys, math; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); import common as C
import numpy as np
TW = 2 * math.pi
def Z(t):
    t = np.asarray(t, float); a = np.sqrt(t / TW); N = np.floor(a).astype(int); p = a - N
    th = t / 2 * np.log(t / TW) - t / 2 - math.pi / 8 + 1 / (48 * t) + 7 / (5760 * t ** 3)
    s = np.zeros_like(t)
    for n in range(1, int(N.max()) + 1):
        m = N >= n; s[m] += np.cos(th[m] - t[m] * math.log(n)) / math.sqrt(n)
    c = np.cos(TW * p); c = np.where(np.abs(c) < 1e-9, 1e-9, c)
    return 2 * s + (-1.0) ** (N - 1) * (t / TW) ** -0.25 * np.cos(TW * (p * p - p - 1 / 16)) / c
T = 1000.0; grid = np.arange(10.0, T, 0.01); z = Z(grid)
idx = np.nonzero(np.sign(z[:-1]) != np.sign(z[1:]))[0]
zeros = []
for i in idx:
    lo, hi = grid[i], grid[i + 1]; flo = z[i]
    for _ in range(40):
        mid = (lo + hi) / 2; fm = Z(np.array([mid]))[0]
        if np.sign(fm) == np.sign(flo): lo, flo = mid, fm
        else: hi = mid
    zeros.append((lo + hi) / 2)
zeros = np.array(zeros)
NT = T / TW * math.log(T / (TW * math.e)) + 7 / 8
print(f'{len(zeros)} zeros up to height {T:.0f} (Riemann-von Mangoldt predicts about {NT:.0f}); first five:', np.round(zeros[:5], 4).tolist())
known = [14.134725, 21.022040, 25.010858, 30.424876, 32.935062]
print('   max error on the first five known zeros:', float(np.max(np.abs(zeros[:5] - known))))
# psi(x) exactly, and from the zeros
X = 2300; Pr = C.primes_upto(X)
lam = np.zeros(X + 1)
for p in Pr:
    q = p
    while q <= X: lam[q] = math.log(p); q *= p
psi = np.cumsum(lam)
xs = np.linspace(2.5, X, 6000)
rho = 0.5 + 1j * zeros
approx = xs - 2 * np.real(np.exp(np.outer(np.log(xs), rho)) / rho).sum(1) - math.log(TW) - 0.5 * np.log(1 - xs ** -2.0)
true = psi[np.floor(xs).astype(int)]
print('   wave from the zeros vs the real psi: median |error| / sqrt(x) =', round(float(np.median(np.abs(approx - true) / np.sqrt(xs))), 3))
d = C.load(1100); E = d['E']; P = C.primes_upto(60000); hun = d['hun']
pr = np.array([P[int((E[i] > 0).sum()) - 1] for i in np.nonzero(hun)[0] if (E[i] > 0).any()])
w = lambda x: (psi[x] - x) / np.sqrt(x)
allp = Pr[Pr > 2]; wa = w(allp); wh = w(pr[pr > 2])
pct = [(wa < v).mean() for v in wh]
print(f'   HUN largest primes ({len(pr)} HUN, {len(set(pr))} distinct primes): median percentile of the wave among all primes up to {X}: {np.median(pct):.2f}')
try:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(11, 4.8))
    ax.plot(xs, (true - xs) / np.sqrt(xs), color='#bbbbbb', lw=0.8, label='ψ(x) − x, from the primes')
    ax.plot(xs, (approx - xs) / np.sqrt(xs), color='#3b7dd8', lw=1.0, label=f'the same wave drawn by {len(zeros)} zeta zeros')
    ax.scatter(pr, w(pr), s=22, color='#d8573b', zorder=5, label='HUN (at their largest prime)')
    ax.axhline(0, color='black', lw=0.5)
    ax.set_xlabel('x'); ax.set_ylabel('(ψ(x) − x) / √x'); ax.set_xscale('log')
    ax.set_title('HUN on the wave that the Riemann zeta zeros draw'); ax.legend(loc='lower left', fontsize=8)
    fig.tight_layout(); fig.savefig(HERE / 'zeros.png', dpi=130); print('plot:', HERE / 'zeros.png')
except Exception as ex: print('no plot:', ex)
