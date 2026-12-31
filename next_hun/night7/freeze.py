"""When do the small primes freeze? In exact windows (night6/far_window.py) at sizes x = 2^(1/eps) from 1e6 up,
the share of HCN whose exponent of 2, 3, 5, 7 differs from the SHCN's (a_p(eps)), and the window's HCN count.
Windows are spread over one full cycle of the exponent of 2 (level-1 primes q from X to 1.62 X, evenly in log q),
so the shares average over where a window sits in that cycle.
usage: python -I freeze.py NWIN X1 X2 ..."""
import sys, os, math, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'night6'))
import numpy as np, far_window as fw
NW = int(sys.argv[1])
for tag in sys.argv[2:]:
  X = float(tag); t = time.time(); acc = []; nh = []; bmax = 0.0
  for f in np.exp(np.linspace(0, (math.log(2)) ** 2, NW, endpoint=False)):
    q = int(fw.primes_in(X * f, X * f + 5000 * math.log(X))[0])
    ec = math.log(2) / math.log(q)                     # level-1 critical value of the prime q
    r = fw.window(ec, 1, B=0.12 * X ** -0.2, full=True)
    J = np.asarray(r['j']).astype(np.int64); K = r['K']; xk = np.asarray(r['xk'])
    pik = np.array([int((fw.SP <= x).sum()) if x < fw.SP[-1] else 10**9 for x in xk])   # pi(x_k), large ones capped
    row = []
    for i, p in enumerate((2, 3, 5, 7, 11, 13), start=1):
        a = int((pik >= i).sum())                      # exponent of p in the SHCN
        v = ((pik[None, :K] + J[:, :K]) >= i).sum(axis=1)
        row.append(np.mean(v != a))
    acc.append(row); nh.append(len(J)); bmax = max(bmax, float(np.max(r['ben'])))
  A = np.array(acc)
  print(f'x {X:.0e}: {NW} windows, HCN per window median {int(np.median(nh))}, largest benefit {bmax:.2e} ({time.time()-t:.0f}s);'
        ' share of HCN deviating at 2, 3, 5, 7, 11, 13: ' + ', '.join(f'{v*100:.0f}%' for v in A.mean(axis=0))
        + f'; windows with any deviation at 2: {np.mean(A[:,0] > 0)*100:.0f}%', flush=True)
