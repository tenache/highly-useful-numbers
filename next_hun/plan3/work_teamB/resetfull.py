"""At each level-2 reset n' (from gap pkl): best swap with ONE next-in-line prime at each of <= 3 levels (any k >= 2), size rule.
won(S) = #earlier HCN with c_1 <= r-1, c_k <= c_k(n') + [k in S], exceeding exactly on a nonempty subset of S."""
import sys, pickle, itertools, numpy as np
from collections import Counter
from gaptest import LPR
C = np.load(sys.argv[1], mmap_mode='r'); D0 = pickle.load(open(sys.argv[2], 'rb')); lo = float(sys.argv[3])
out = []
for r_ in D0['rows']:
    if r_['dg'] <= lo: continue
    b = r_['b']; c = np.asarray(C[b]).astype(np.int64); r = int(c[0]); K = len(c)
    D = np.asarray(C[:b]).astype(np.int32) - c
    sel = (D[:, 0] <= -1) & (D[:, 1:] <= 1).all(1)
    pats = Counter(tuple(np.flatnonzero(row == 1) + 2) for row in D[sel][:, 1:])
    pats.pop((), None)
    lev = [k for k in range(2, K + 1) if c[k - 1] < (c[k - 2] if k > 2 else r - 1)]   # q_k = p_{c_k+1} has exponent k-1, and is not P
    best = (-10**9, None)
    for s in range(1, 4):
        for S in itertools.combinations(lev, s):
            if sum(LPR[c[k - 1]] for k in S) >= LPR[r - 1]: continue
            won = sum(v for p, v in pats.items() if set(p) <= set(S))
            if won - r_['L'] > best[0]: best = (won - r_['L'], S)
    out.append((r_['dg'], r_['gain'], best[0], best[1], r_['L']))
fails = [o for o in out if o[1] is None or o[1] < 0]
print('resets', len(out), '| C3 fails', len(fails), '| ruled out by <=3 single levels: all %d of %d' % (sum(o[2] >= 0 for o in out), len(out)) if all(o[2] >= 0 for o in out) else '| NOT all: %d of %d' % (sum(o[2] >= 0 for o in out), len(out)))
print('at C3 fails (digits, active gain, best single-level gain, levels, L):')
for o in fails: print('  %7.1f %5d %6d %s L=%d' % (o[0], o[1], o[2], o[3], o[4]))
print('min best single-level gain over all resets:', min(o[2] for o in out))
pickle.dump(out, open(sys.argv[4], 'wb'))
