"""Summary of spare.npy. usage: python -I spare_report.py"""
import numpy as np
R = np.load('spare.npy')
dg, r, eps, Cv, best, win, admw, lvl = R.T
lx = np.log(2) / eps                       # log x, x = 2^(1/eps)
u302 = np.exp(-0.302 * lx)                 # proved scale (R1a, under RH)
Bfit = 0.23 * np.exp(-0.29 * lx)           # fitted largest benefit of an HCN
sb, sw = Cv - best, Cv - win
q = lambda a: '  '.join(f'{v:9.3g}' for v in np.nanquantile(a, [.01, .1, .5, .9]))
bands = ((5200, 22000), (22000, 50000), (50000, 96001))
print(f'{len(R)} h-records past 5,200 digits; quantiles 1% 10% 50% 90%')
for a, b in bands:
    m = (dg >= a) & (dg < b)
    print(f'\n{a}-{b} digits, {m.sum()} records, log10 x {np.median(lx[m])/np.log(10):.0f}')
    print(' record benefit Cv / Bfit         ', q(Cv[m] / Bfit[m]))
    print(' best trade cost / Cv             ', q(best[m] / Cv[m]))
    print(' spare (best) / Cv                ', q(sb[m] / Cv[m]))
    print(' spare (best) / eps^2             ', q(sb[m] / eps[m]**2))
    print(' spare (best) / x^-0.302          ', q(sb[m] / u302[m]))
    print(' best trade cost / x^-0.302       ', q(best[m] / u302[m]))
    print(f' winning level usable: {np.mean(admw[m]>0)*100:.1f}%; win spare>0: {np.mean(sw[m]>0)*100:.1f}%; best spare>0: {np.mean(sb[m]>0)*100:.1f}%')
    print(' spare (win) / Cv                 ', q(sw[m] / Cv[m]))
ok = sb > 0
g = np.polyfit(lx[ok], np.log(sb[ok]), 1); h = np.polyfit(lx, np.log(Cv), 1); t = np.polyfit(lx[ok], np.log(best[ok]), 1)
print(f'\npower-law fits in x: Cv ~ x^{h[0]:.3f}, best trade cost ~ x^{t[0]:.3f}, spare (best) ~ x^{g[0]:.3f}')
lo10 = np.polyfit(lx[ok], np.log(np.quantile(sb[ok]/Cv[ok], .1) * Cv[ok]), 1)
