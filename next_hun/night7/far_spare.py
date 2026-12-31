"""Spare budget far out: for every HCN of the last NW exact windows from the first prime >= X (windows as in
far_fam.py, by night6/far_window.py), its benefit Cv against the window's SHCN and the cheapest usable
single-level trade (raise level k >= 2 by one, lower every other level >= 2 to the SHCN where the HCN is ahead,
and for k >= 3 reset the squares too; level 1 kept), as in mechanism.py's 'room'. These are ordinary HCN,
not h-records (h is not known this far out). Writes far_spare_<X>.npy.
usage: python -I far_spare.py X NW  (NW windows spread evenly over far_fam.py's 901)"""
import sys, os, math, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'night6'))
import numpy as np, far_window as fw
X = float(sys.argv[1]); NW = int(sys.argv[2])
NALL = 901                                            # far_fam.py's window count, so the windows match its last ones
ps = fw.primes_in(X, X + 60 * NALL * math.log(X) + 10000)[:NALL + 1]
e0 = math.log(2) / math.log(float(ps[0])); e1 = math.log(2) / math.log(float(ps[-1]))
crit = [(e0, 1)]
for k in range(1, 81):
    lk = math.log1p(1 / k)
    a, b = math.exp(lk / e0), math.exp(lk / e1)
    if b < 2: break
    pp = fw.primes_in(max(a, 2), b) if b > 4e6 else fw.SP[(fw.SP > a) & (fw.SP <= b)]
    for q in pp:
        ec = lk / math.log(float(q))
        if e1 <= ec < e0 * (1 - 1e-15): crit.append((ec, k))
crit.sort(reverse=True)
out = []; t = time.time()
pick = np.unique(np.linspace(0, len(crit) - 1, NW).round().astype(int))
for ec, ks in (crit[i] for i in pick):
    r = fw.window(ec, ks, B=0.12 * math.exp(math.log(2) / ec) ** -0.2, full=True)
    eps = ec * (1 + 1e-12); K = r['K']; xk = r['xk']; ell = np.log1p(1.0 / np.arange(1, K + 1))
    J = np.asarray(r['j']).astype(np.int64); ben = np.asarray(r['ben'])
    D = 40
    def near(x):
        if x < 4e6:
            return fw.SP[fw.SP > x][:D + 2], fw.SP[fw.SP <= x][::-1][:D + 2]
        d = int(60 * D * math.log(x)) + 2000
        pp = fw.primes_in(x - d, x + d); return pp[pp > x][:D + 2], pp[pp <= x][::-1][:D + 2]
    UP, DN = [], []
    for k in range(K):
        a, b = near(xk[k])
        UP.append(np.r_[0, np.cumsum(eps * np.log(a.astype(float)) - ell[k])])
        DN.append(np.r_[0, np.cumsum(ell[k] - eps * np.log(b.astype(float)))])
    def cost(k, d):
        return UP[k][d] if d >= 0 else DN[k][-d]
    gap = [int(((fw.SP > xk[k + 1]) & (fw.SP <= xk[k])).sum()) if xk[k] < 4e6 else 10 ** 9 for k in range(K - 1)]
    for row, b in zip(J, ben):
        dv = row[:K]
        cv = np.array([cost(k, int(dv[k])) for k in range(K)])
        cmin = np.array([cost(k, min(int(dv[k]), 0)) for k in range(K)])
        best = np.inf; kb = -1
        for k in range(1, K):                         # level k+1 >= 2
            if dv[k] + 1 > D: continue
            if gap[k - 1] + dv[k - 1] - dv[k] <= 0: continue   # c_{k} > c_{k+1} needed (exponents decrease)
            low = cmin[1:].sum() - cmin[k] - (cmin[1] if k >= 2 else 0)
            tr = cv[0] + cost(k, int(dv[k]) + 1) + low
            if tr < best: best, kb = tr, k + 1
        out.append((math.log(2) / eps, eps, b, cv.sum(), best, kb, ks))
    print(f'window eps {ec:.6g} level {ks}: {len(J)} HCN  {time.time()-t:.0f}s', flush=True)
R = np.array(out, float)
np.save(f'far_spare_{sys.argv[1]}.npy', R)
lx, eps, ben, Cv, best = R[:, :5].T
sb = Cv - best
print(f'{len(R)} HCN; check |ben - Cv| max {np.abs(ben - Cv).max():.2e}; log10 x {lx.mean()/math.log(10):.2f}')
q = lambda a: '  '.join(f'{v:9.3g}' for v in np.nanquantile(a, [.01, .1, .5, .9]))
u = np.exp(-0.302 * lx)
print(' Cv / eps^2                ', q(Cv / eps**2))
print(' best trade cost / Cv      ', q(best / np.where(Cv > 0, Cv, np.nan)))
print(' spare (best) / eps^2      ', q(sb / eps**2))
print(' spare (best) / x^-0.302   ', q(sb / u))
print(f' spare > 0: {np.mean(sb > 0)*100:.1f}%   (Cv = 0, the SHCN itself: {np.mean(Cv < 1e-12)*100:.1f}%)')
