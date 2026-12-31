"""Families far out: all HCN in NW consecutive exact windows from the first prime >= X (as far_box.py), then
the family picture there: families (same levels above 1), runs (consecutive c_1, truncated at the range ends),
births per step, and the single-level test for HCN n of the last NL windows: Loss(n) and, for each level k,
Box_k(n) = runs below r of the families w with w_k = v_k + 1, w <= v elsewhere (only HCN inside the range, so a
lower bound). Writes far_fam_<X>.txt and far_fam_<X>_H.npy.
usage: python -I far_fam.py X NWIN NLAST"""
import sys, os, math, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'night6'))
import numpy as np, far_window as fw
import builtins
tag = sys.argv[1]
_LOG = open(f'far_fam_{tag}.txt', 'w')
def print(*a, **k):
    builtins.print(*a, **k); builtins.print(*a, file=_LOG, flush=True)
X = float(sys.argv[1]); NW = int(sys.argv[2]); NL = int(sys.argv[3])
ps = fw.primes_in(X, X + 60 * NW * math.log(X) + 10000)[:NW + 1]
e0 = math.log(2) / math.log(float(ps[0])); e1 = math.log(2) / math.log(float(ps[-1]))
crit = [(e0, 1)]
KM = 80
for k in range(1, KM + 1):
    lk = math.log1p(1 / k)
    a, b = math.exp(lk / e0), math.exp(lk / e1)
    if b < 2: break
    pp = fw.primes_in(max(a, 2), b) if b > 4e6 else fw.SP[(fw.SP > a) & (fw.SP <= b)]
    for q in pp:
        ec = lk / math.log(float(q))
        if e1 <= ec < e0 * (1 - 1e-15): crit.append((ec, k))
crit.sort(reverse=True)
print(f'X {X:.3g}: {len(crit)} windows ({sum(1 for c in crit if c[1]==1)} level-1)', flush=True)
rel = np.zeros(KM, np.int64); rows = []; wid = []; t = time.time()
for w, (ec, ks) in enumerate(crit):
    r = fw.window(ec, ks, B=0.12 * math.exp(math.log(2) / ec) ** -0.2, full=True)
    J = np.zeros((len(r['j']), KM), np.int64); J[:, :r['j'].shape[1]] = r['j']
    rows.append(rel[None, :] + J); wid.append(np.full(len(J), w))
    rel[ks - 1] += 1
    if w % 100 == 0: print(f'  window {w}  {time.time()-t:.0f}s', flush=True)
H = np.concatenate(rows); W = np.concatenate(wid)
H, ui = np.unique(H, axis=0, return_index=True); W = W[ui]
used = np.nonzero(np.abs(H).max(axis=0) > 0)[0]; KU = used.max() + 1
H = H[:, :KU].astype(np.int32)
np.save(f'far_fam_{tag}_H.npy', H); np.save(f'far_fam_{tag}_W.npy', W)
print(f'{len(H)} distinct HCN, {KU} levels used, {time.time()-t:.0f}s', flush=True)
c1 = H[:, 0].astype(np.int64)
prof = np.ascontiguousarray(H[:, 1:])
vv = prof.view(np.dtype((np.void, prof.dtype.itemsize * prof.shape[1]))).ravel()
_, inv = np.unique(vv, return_inverse=True); inv = inv.ravel(); m = inv.max() + 1
lo = np.full(m, 1 << 40); hi = np.full(m, -(1 << 40)); cnt = np.bincount(inv, minlength=m)
np.minimum.at(lo, inv, c1); np.maximum.at(hi, inv, c1)
solid = hi - lo + 1 == cnt
rmin, rmax = c1.min(), c1.max()
inner = (lo > rmin + 5) & (hi < rmax - 5)
print(f'{m} families; solid runs {solid.mean()*100:.3f}%; families born and dead inside the range: {inner.sum()},'
      f' their run length median {np.median(cnt[inner]) if inner.any() else 0:.0f}, max {cnt[inner].max() if inner.any() else 0}')
mid = np.arange(rmin + (rmax - rmin) // 4, rmax - (rmax - rmin) // 4)
A = np.bincount(c1 - rmin, minlength=rmax - rmin + 1)
births = np.bincount(lo - rmin, minlength=rmax - rmin + 1)
print(f'census A(r) median {np.median(A[mid - rmin]):.0f}; births per step in the middle half {births[mid - rmin].mean():.3f}')
P = np.zeros((m, KU - 1), np.int32); P[inv] = prof
last = np.nonzero(W >= W.max() - NL + 1)[0]
rng = np.random.default_rng(1)
if len(last) > 400: last = np.sort(rng.choice(last, 400, replace=False))
res = []
for i in last:
    r = int(c1[i]); v = prof[i]
    act = (lo <= r) & (hi >= r)
    loss = int((act & (P <= v).all(axis=1)).sum())
    cand = np.nonzero(lo <= r - 1)[0]
    d = P[cand] - v; pos = d > 0
    one = (pos.sum(axis=1) == 1) & ((d * pos).sum(axis=1) == 1)
    w = cand[one]; kk = np.argmax(pos[one], axis=1)
    run = np.minimum(hi[w], r - 1) - lo[w] + 1
    boxk = np.bincount(kk, weights=run, minlength=KU - 1)
    mx = np.zeros(KU - 1); np.maximum.at(mx, kk, run)
    nwin = int(((boxk >= loss) & (boxk > 0)).sum())
    res.append((loss, int(act.sum()), boxk.max(), int(np.argmax(boxk)) + 2, mx.max(), nwin, r - lo[inv[i]]))
R = np.array(res, float)
np.save(f'far_fam_{tag}.npy', R)
q = R[:, 2] / np.maximum(R[:, 0], 1); f = R[:, 4] / np.maximum(R[:, 0], 1)
print(f'last {NL} windows, {len(R)} HCN: Loss median {np.median(R[:,0]):.0f} max {R[:,0].max():.0f}; census A median {np.median(R[:,1]):.0f}')
print(f'  best single level: Box_k/Loss min {q.min():.2f}, 1% {np.quantile(q,.01):.2f}, median {np.median(q):.1f}; share with Box_k < Loss: {np.mean(R[:,2]<R[:,0]):.4f}')
print(f'  one family: max run below r / Loss min {f.min():.2f}, median {np.median(f):.2f}; share >= 1: {np.mean(f>=1):.3f}')
print(f'  levels k that win alone: median {np.median(R[:,5]):.0f}, min {R[:,5].min():.0f}')
lv, ct = np.unique(R[:, 3].astype(int), return_counts=True)
print('  best level (share):', ', '.join(f'{l}:{c/len(R):.2f}' for c, l in sorted(zip(ct, lv))[::-1][:6]))
