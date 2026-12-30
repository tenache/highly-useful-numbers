"""D2 far beyond the tables: all HCN in a run of consecutive SHCN windows starting at the first prime >= X
(every level's critical value in the range, so the windows tile the range exactly), then for the HCN n of the
last windows: Loss(n) = #HCN d with c_1(d) = c_1(n), c(d) <= c(n); Box2(n) = #HCN d with c_1(d) < c_1(n),
c_2(d) = c_2(n) + 1, c_k(d) <= c_k(n) for k >= 3 (the squares swap m = n q_2 / P); Box2s(n) also allows +1 at the
top levels whose next item is a prime < 50 (small primes, partition-respecting), product of added primes < P.
Box counts only HCN inside the run (a lower bound).
usage: python -I far_box.py X NWIN NLAST"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, far_window as fw
import builtins
_LOG = open(f'far_box_{sys.argv[1]}.txt', 'w')
def print(*a, **k):
    builtins.print(*a, **k); builtins.print(*a, file=_LOG, flush=True)
X = float(sys.argv[1]); NW = int(sys.argv[2]); NL = int(sys.argv[3])
ps = fw.primes_in(X, X + 60 * NW * math.log(X) + 10000)[:NW + 1]
e0 = math.log(2) / math.log(float(ps[0])); e1 = math.log(2) / math.log(float(ps[-1]))
crit = [(e0, 1)]
KM = 80
for k in range(1, KM + 1):
    lk = math.log1p(1 / k)
    a, b = math.exp(lk / e0), math.exp(lk / e1)        # x_k range
    if b < 2: break
    pp = fw.primes_in(max(a, 2), b) if b > 4e6 else fw.SP[(fw.SP > a) & (fw.SP <= b)]
    for q in pp:
        ec = lk / math.log(float(q))
        if e1 <= ec < e0 * (1 - 1e-15): crit.append((ec, k))
crit.sort(reverse=True)
print(f'{len(crit)} windows ({sum(1 for c in crit if c[1]==1)} level-1)', flush=True)
rel = np.zeros(KM, np.int64)
rows = []; wid = []
t = time.time()
for w, (ec, ks) in enumerate(crit):
    r = fw.window(ec, ks, B=0.12 * math.exp(math.log(2) / ec) ** -0.2, full=True)
    J = np.zeros((len(r['j']), KM), np.int64); J[:, :r['j'].shape[1]] = r['j']
    rows.append(rel[None, :] + J); wid.append(np.full(len(J), w))
    rel[ks - 1] += 1
    if w % 50 == 0: print(f'  window {w}  {time.time()-t:.0f}s  HCN so far {sum(len(x) for x in rows)}', flush=True)
H = np.concatenate(rows); W = np.concatenate(wid)
H, ui = np.unique(H, axis=0, return_index=True); W = W[ui]
o = np.lexsort(tuple(H[:, i] for i in range(KM - 1, -1, -1))); H = H[o]; W = W[o]
print(f'{len(H)} distinct HCN in {len(crit)} windows', flush=True)
# next items per level for n: next prime at level k is the (c_k(n)+1)-th prime; for top levels we need actual primes
# reconstruct absolute counts of the reference N_0 at levels with small x_k (x_k < 4e6) to know q_k for small primes
eps0 = e0 * (1 + 1e-12)
xk0 = np.exp(np.log1p(1 / np.arange(1, KM + 1)) / eps0)
abs0 = np.array([int((fw.SP <= x).sum()) if x < 4e6 else -1 for x in xk0])
last = np.nonzero(W >= W.max() - NL + 1)[0]
rng = np.random.default_rng(1)
if len(last) > 400: last = np.sort(rng.choice(last, 400, replace=False))
used = np.nonzero(np.abs(H).max(axis=0) > 0)[0]; KU = used.max() + 1
H = H[:, :KU].astype(np.int32)
res = []
for i in last:
    n = H[i]
    P = None
    lossm = (H[:, 0] == n[0]) & (H <= n).all(axis=1)
    loss = int(lossm.sum())
    early = H[:, 0] < n[0]
    box2 = int((early & (H[:, 1] == n[1] + 1) & (H[:, 2:] <= n[None, 2:]).all(axis=1)).sum())
    # admissible small-prime levels: q_2 * prod q_k < P (P ~ x, the top prime of n)
    Pn = float(fw.primes_in(math.exp(math.log(2) / e0) - 1, math.exp(math.log(2) / e1) + 1)[0])   # ~ top prime
    q2 = float(fw.SP[abs0[1] + n[1]]) if abs0[1] >= 0 else None
    cand = []
    for k in range(3, KU + 1):
        if abs0[k - 1] < 0: continue
        ck = abs0[k - 1] + n[k - 1]; ckm1 = abs0[k - 2] + n[k - 2]
        if ck + 1 > ckm1: continue
        cand.append((int(fw.SP[ck]), k))
    cand.sort(); prod = q2; T = []
    for q, k in cand:
        if prod * q < Pn: prod *= q; T.append(k)
    capk = n.copy(); capk[1] += 1
    for k in T: capk[k - 1] += 1
    m2 = early & (H[:, 1:] <= capk[None, 1:]).all(axis=1) & (H[:, 1:] > n[None, 1:]).any(axis=1)
    res.append((loss, box2, int(m2.sum()), len(T)))
r = np.array(res)
np.save(f'far_box_{sys.argv[1]}.npy', r)
print(f'X {X:.3g}: last {NL} windows, {len(r)} HCN n.  Loss: median {np.median(r[:,0]):.0f}, max {r[:,0].max()}')
for j, nm in ((1, 'squares swap (q_2 only)'), (2, 'q_2 + small primes')):
    g = r[:, j] - r[:, 0]
    print(f'  {nm:26s}: Box median {np.median(r[:,j]):.0f}, min {r[:,j].min()};  Box - Loss min {g.min()}, share < 0: {np.mean(g<0):.3f};  min Box/Loss {np.min(r[:,j]/np.maximum(r[:,0],1)):.2f}')
print('  small-prime levels used: median', np.median(r[:, 3]))
