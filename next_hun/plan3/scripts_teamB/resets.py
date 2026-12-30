import sys, pickle, collections, numpy as np
sys.path.insert(0, '.')
from common import C, dg, H, records, PR
prof = {o['j']: o for o in pickle.load(open('profile2.pkl', 'rb'))}
R = [j for j in records() if dg[j] > 290]
def gainS(o, S): return sum(v for T, v in o['pats'].items() if set(T) <= set(S)) - o['L']
bytype = collections.defaultdict(list)
for a, b in zip(R[:-1], R[1:]):
    d = (C[b] - C[a]).astype(int)
    if d[0] == 1 and (d[1:] == 0).all(): continue
    key = tuple((k + 1, int(v)) for k, v in enumerate(d) if v != 0)
    ga = prof[a]['best'][0]; gb = prof[b]['best'][0]
    S = prof[a]['best'][2]
    same = gainS(prof[b], S) if all(k in prof[b]['lv'] for k in S) else None
    bytype[key].append((dg[b], ga, gb, same, prof[b]['hun'], prof[a]['hun']))
print('non-pure transitions:', sum(len(v) for v in bytype.values()))
for key, v in sorted(bytype.items(), key=lambda kv: -len(kv[1]))[:12]:
    X = np.array([(x[1], x[2]) for x in v], float)
    drop = X[:, 1] - X[:, 0]
    nh = sum(1 for x in v if x[4] and not x[5])
    print('%-28s n=%3d  gain change median %7.0f min %7.0f | new HUN after non-HUN: %d | min gain after (>962): %s' % (
        key, len(v), np.median(drop), drop.min(), nh, min([x[2] for x in v if x[0] > 962], default=None)))
allv = [x for v in bytype.values() for x in v]
print('HUN created by a non-pure transition from a non-HUN record:', [round(x[0], 1) for x in allv if x[4] and not x[5]])
print('ratio gain_after/gain_before when before>0, quantiles:', np.quantile([x[2] / x[1] for x in allv if x[1] > 0], [0, .05, .25, .5]).round(3))
