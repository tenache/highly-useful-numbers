import numpy as np, itertools
R = 'C:/nat/highly-useful-numbers/'
D = np.load('shcn_map.npz'); delta = D['delta']; pre = D['pre']; lg = D['lg']; S_lev = D['S_lev']; isS = D['isS']
C = np.load(R + 'next_hun/certify/levels.npy').astype(np.int32)
H = np.load(R + 'next_hun/certify/h.npy')
Z = np.load(R + 'study/hcn_table.npz'); M = Z['M']
best = -1; rec = []
for j in range(len(H)):
    if H[j] > best: best = H[j]; rec.append(j)
rec = np.array(rec); rec = rec[lg[rec] > 961]
K = C.shape[1]
Sl = S_lev.astype(np.int32)
def primes(n):
    s = np.ones(n + 1, bool); s[:2] = False
    for i in range(2, int(n ** .5) + 1):
        if s[i]: s[i*i::i] = False
    return np.nonzero(s)[0]
PR = primes(40000); LPR = np.log(PR)
behind = 0; rows = []
for j in rec:
    c = C[j]; n1 = c[0]
    d = delta[j]
    isb = (d[1:] < 0).any()
    behind += isb
    fn = (C[:j+1] <= c).all(1); lost = int((fn & (C[:j+1, 0] == n1)).sum())
    # candidate levels: those k>=2 whose next-in-line prime index c[k-1] < n1-1
    ks = [k for k in range(2, K+1) if c[k-1] < n1 - 1 and (k == 2 or c[k-2] > c[k-1])]
    bestw = 0; bestS = None
    for r in (1, 2, 3):
        for S in itertools.combinations(ks, r):
            if LPR[[c[k-1] for k in S]].sum() >= LPR[n1-1]: continue
            cm = c.copy(); cm[0] -= 1
            for k in S: cm[k-1] += 1
            # SHCN witnesses: SHCN levels <= cm and not <= c
            ok = (Sl <= cm).all(1) & ~(Sl <= c).all(1)
            w = int(ok.sum())
            if w > bestw: bestw, bestS = w, S
    rows.append((lg[j], lost, bestw, isb, bestS, d[:8].tolist()))
print('records >961 digits:', len(rec), 'behind somewhere at level>=2:', behind)
w = np.array([r[2] for r in rows]); L = np.array([r[1] for r in rows]); b = np.array([r[3] for r in rows])
print('SHCN-witness won >= lost:', (w >= L).sum(), '| among behind:', ((w >= L) & b).sum(), '/', b.sum(), '| among not behind:', ((w>=L)&~b).sum(), '/', (~b).sum())
print('SHCN-witness won: median', np.median(w), 'max', w.max(), '| lost median', np.median(L))
for r in rows[:5] + rows[::150]: print(round(r[0],1), 'lost', r[1], 'shcn-won', r[2], 'behind' if r[3] else '', r[4], r[5])
