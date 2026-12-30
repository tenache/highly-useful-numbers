import sys, pickle, itertools, numpy as np
sys.path.insert(0, '.')
from common import C, dg, records, PR, LPR
out = pickle.load(open('profile2.pkl', 'rb'))
def robust(o, rmax=4):
    P = o['P']; ks = sorted(o['lv']); G = []
    for r in range(1, rmax + 1):
        for S in itertools.combinations(ks, r):
            if LPR[[o['lv'][k][0] for k in S]].sum() >= LPR[P]: continue
            G.append((set(S), sum(v for T, v in o['pats'].items() if set(T) <= set(S)) - o['L']))
    return min((max([g for S, g in G if k not in S] + [-o['L']]), k) for k in ks)
rows = []
for o in out:
    if o['dg'] < 290 or o['hun']: continue
    w = robust(o); rows.append((o['dg'], o['best'][0], w[0], w[1], PR[o['lv'][w[1]][0]]))
X = np.array(rows, float)
for lo, hi in ((290, 962), (962, 2500), (2500, 4500), (4500, 5201)):
    s = (X[:, 0] >= lo) & (X[:, 0] < hi)
    print('%d-%d: non-HUN records %d | robust gain>=0: %d | min robust gain %d' % (lo, hi, s.sum(), (X[s, 2] >= 0).sum(), X[s, 2].min()))
bad = X[(X[:, 0] >= 962) & (X[:, 2] < 0)]
print('962+ non-robust records:', len(bad))
for r in bad[:20]: print('  %.1f best %d  without level %d (q=%d): %d' % (r[0], r[1], r[3], r[4], r[2]))
pickle.dump(rows, open('robust.pkl', 'wb'))
