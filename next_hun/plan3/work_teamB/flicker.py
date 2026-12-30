import sys, pickle, itertools, collections, numpy as np
sys.path.insert(0, '.')
from common import C, dg, records, PR, LPR
prof = {o['j']: o for o in pickle.load(open('profile2.pkl', 'rb'))}
R = [j for j in records() if dg[j] > 290]
def gains(o, rmax=4):
    P = o['P']; ks = sorted(o['lv']); G = {}
    for r in range(1, rmax + 1):
        for S in itertools.combinations(ks, r):
            if LPR[[o['lv'][k][0] for k in S]].sum() >= LPR[P]: continue
            G[S] = sum(v for T, v in o['pats'].items() if set(T) <= set(S)) - o['L']
    return G
res = collections.defaultdict(list)
for a, b in zip(R[:-1], R[1:]):
    d = (C[b] - C[a]).astype(int)
    nz = [(k + 1, int(v)) for k, v in enumerate(d) if v != 0]
    if (len(nz) == 1 and nz[0] == (1, 1)) or (len(nz) == 1 and nz[0][1] == 1): continue
    changed = {k for k, v in nz if k >= 2}
    Ga = gains(prof[a]); Gb = gains(prof[b])
    # same S avoiding changed levels: best inherited
    cand = [(Ga[S], Gb.get(S)) for S in Ga if not (set(S) & changed) and S in Gb]
    if not cand: res[tuple(nz)].append((dg[b], None, None, prof[b]['best'][0])); continue
    ga, gb = max(cand)
    res[tuple(nz)].append((dg[b], ga, gb, prof[b]['best'][0]))
tot = 0; bad = 0
for key, v in sorted(res.items(), key=lambda kv: -len(kv[1])):
    w = [x for x in v if x[1] is not None]
    dmin = min([x[2] - x[1] for x in w], default=None)
    neg = sum(1 for x in w if x[1] >= 0 and x[2] < 0)
    tot += len(v); bad += neg
    print('%-36s n=%3d  inherited-S change min %s | lost ruling-out %d | after-gain min %d' % (key, len(v), dmin, neg, min(x[3] for x in v)))
print('total other transitions', tot, '| where inherited swap stops ruling out:', bad)
