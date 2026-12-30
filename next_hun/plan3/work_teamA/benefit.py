import numpy as np
D = np.load('shcn_map.npz'); pre = D['pre']; lg = D['lg']; S_size = D['S_size']; S_step = D['S_step']; delta = D['delta']
K = delta.shape[1]
w = np.log(1 + 1 / np.arange(1, K + 1))
lrat = delta @ w                       # log d(A)/d(N), exact: d(n) = prod_k (1+1/k)^{c_k}
lA = (lg - S_size[pre]) * np.log(10)
e_hi = np.where(pre > 0, S_step[pre, 2], 1.0); e_lo = S_step[pre + 1, 2]
ben = np.minimum(e_hi * lA - lrat, e_lo * lA - lrat)
X = 2 ** (1 / e_lo)
sel = lg > 50
print('min ben:', ben[sel].min())
for lo, hi in ((50,100),(100,300),(300,1000),(1000,2000),(2000,3500),(3500,5300)):
    s = (lg>=lo)&(lg<hi)
    x = np.median(X[s]); a2 = np.log(x)/np.log(2)**2
    print(f'{lo}-{hi}: x~{x:.0f} ben max {ben[s].max():.2e} 99% {np.quantile(ben[s],.99):.2e} median {np.median(ben[s]):.2e} | 1/a2^2 {1/a2**2:.2e} 2*Bmax*a2^2 {2*ben[s].max()*a2**2:.1f}')
u = np.unique(pre[sel]); mb = np.zeros(len(u)); xx = np.zeros(len(u))
order = np.argsort(pre); ps = pre[order]; bs = ben[order]
starts = np.searchsorted(ps, u); ends = np.searchsorted(ps, u, side='right')
for t,(a,b) in enumerate(zip(starts, ends)): mb[t] = bs[a:b].max()
xx = 2 ** (1 / S_step[u + 1, 2])
ok = (xx > 500) & (mb > 0)
c = np.polyfit(np.log(xx[ok]), np.log(mb[ok]), 1); print('max ben per SHCN interval ~ x^%.3f (fit over x>500)' % c[0])
env = np.array([mb[ok][i:].max() for i in range(ok.sum())])
c2 = np.polyfit(np.log(xx[ok]), np.log(env), 1); print('upper envelope ~ x^%.3f' % c2[0], 'C=', np.exp(c2[1]))
np.save('ben.npy', ben)
# extrapolate: x where 2*C*x^g * a2^2 = 0.1
for xt in (1e5, 1e6, 1e7, 1e8, 1e10):
    a2 = np.log(xt)/np.log(2)**2; B = np.exp(c2[1]) * xt ** c2[0]
    print(f'x={xt:.0e} (~{xt/np.log(10):.1e} digits): B~{B:.1e}, 2*B*a2^2={2*B*a2**2:.2f}')
