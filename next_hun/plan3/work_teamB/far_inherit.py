import sys, pickle, itertools, numpy as np
from multiprocessing import Pool
sys.path.insert(0, '.')
from common import PR, LPR
F = 'far/'
C = None
def init():
    global C; C = np.ascontiguousarray(np.load(F + 'lev9000.npy'))
def prof(j):
    c = C[j].astype(int); r = c[0]; P = r - 1
    D = C[:j + 1].astype(np.int32) - c
    L = int(((D[:, 0] == 0) & (D <= 0).all(1)).sum())
    sel = (D[:, 0] <= -1) & (D <= 1).all(1)
    Dp = D[sel] > 0; npos = Dp.sum(1); pats = {}
    for row in Dp[(npos >= 1) & (npos <= 4)]:
        T = tuple((np.nonzero(row)[0] + 1).tolist()); pats[T] = pats.get(T, 0) + 1
    e = np.array([(c >= i + 1).sum() for i in range(r)])  # exponents
    lv = {k: c[k - 1] for k in range(2, int(e.max()) + 2) if c[k - 1] < P}
    best = None
    for rr in (1, 2, 3, 4):
        for S in itertools.combinations(sorted(lv), rr):
            if LPR[[lv[k] for k in S]].sum() >= LPR[P]: continue
            g = sum(v for T, v in pats.items() if set(T) <= set(S)) - L
            if best is None or g > best[0]: best = (g, S)
    # active family (as active.py)
    ok = (D[:, 4:].max(1) <= 0) & (D[:, 0] <= 0); f = D[ok][:, :4]; old = f[f[:, 0] <= -1]; act = {}
    for a in range(4):
        for b in range(4):
            for cc in range(4):
                if not 1 <= a + b + cc <= 4: continue
                if c[1] + a > r - 1 or c[2] + b > c[1] or c[3] + cc > c[2]: continue
                prim = list(range(c[1], c[1] + a)) + list(range(c[2], c[2] + b)) + list(range(c[3], c[3] + cc))
                if LPR[prim].sum() >= LPR[P]: continue
                act[(a, b, cc)] = int(((old[:, 1] <= a) & (old[:, 2] <= b) & (old[:, 3] <= cc) & ((old[:, 1:] > 0).any(1))).sum()) - L
    return j, L, pats, best, act
if __name__ == '__main__':
    Cl = np.load(F + 'lev9000.npy'); h = np.load(F + 'h9000.npy')
    cum = np.concatenate([[0], np.cumsum(LPR)])
    dg = cum[Cl.astype(int)].sum(1) / np.log(10)
    rec = []; best = -1
    for j in range(len(h)):
        if h[j] > best: best = h[j]; rec.append(j)
    js = [j for j in rec if dg[j] > 5150]
    print('records past 5150 digits:', len(js), 'up to', round(dg[js[-1]], 1))
    with Pool(4, initializer=init) as p: out = p.map(prof, js, chunksize=4)
    pickle.dump((dg, js, out), open('far/far_prof.pkl', 'wb'))
    P = {o[0]: o for o in out}
    def gS(o, S): return sum(v for T, v in o[2].items() if set(T) <= set(S)) - o[1]
    pure = [(a, b) for a, b in zip(js[:-1], js[1:]) if (Cl[b] - Cl[a])[0] == 1 and ((Cl[b] - Cl[a])[1:] == 0).all()]
    print('transitions', len(js) - 1, '| pure steps', len(pure))
    print('min best full gain past 5200:', min(o[3][0] for o in out if dg[o[0]] > 5200))
    m = [gS(P[b], P[a][3][1]) - P[a][3][0] for a, b in pure]
    print('same full swap inherited (non-decreasing):', sum(x >= 0 for x in m), 'of', len(m), '| min margin', min(m))
    ma = []; cross = 0; na = 0
    for a, b in pure:
        A = P[a][4]
        if not A: continue
        S = max(A, key=A.get)
        if A[S] < 0: continue
        na += 1
        if S in P[b][4]: ma.append(P[b][4][S] - A[S]); cross += P[b][4][S] < 0
    print('active-ruled-out pure steps', na, '| same active swap non-decreasing', sum(x >= 0 for x in ma), '| min margin', min(ma), '| crossings below 0', cross)
    ba = {o[0]: max(o[4].values()) if o[4] else -o[1] for o in out}
    s = [j for j in js if dg[j] > 5200]
    print('active fails past 5200:', sum(ba[j] < 0 for j in s), 'of', len(s))
    resets = [(a, b) for a, b in zip(js[:-1], js[1:]) if (lambda d: d[0] == 0 and (d > 0).sum() == 1 and (d < 0).sum() == 0)((Cl[b] - Cl[a]).astype(int))]
    print('resets', len(resets), '| ruled out after (full):', sum(P[b][3][0] >= 0 for a, b in resets), '| by active:', sum(ba[b] >= 0 for a, b in resets))
