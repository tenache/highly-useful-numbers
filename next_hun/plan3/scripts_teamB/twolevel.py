import sys, pickle, itertools, collections, numpy as np
sys.path.insert(0, '.')
from common import *
out = pickle.load(open('profile2.pkl', 'rb'))
def best_singles(o, rmax, only=None):
    P = o['P']; ks = [k for k in o['lv'] if only is None or only(o, k)]; b = None
    for r in range(1, rmax + 1):
        for S in itertools.combinations(ks, r):
            if LPR[[o['lv'][k][0] for k in S]].sum() >= LPR[P]: continue
            w = sum(o['lv'][k][2] for k in S)
            if b is None or w > b[0]: b = (w, S)
    return b or (0, ())
def kind(o, k):
    q = PR[o['lv'][k][0]]
    return 'L2' if k == 2 else ('L3' if k == 3 else ('top%d' % q if q <= 7 else 'mid'))
rows = []
for o in out:
    if o['dg'] < 290: continue
    b1 = best_singles(o, 1); b2 = best_singles(o, 2); b3 = best_singles(o, 3)
    rows.append((o['dg'], o['hun'], o['L'], b1, b2, b3, o['best'][0]))
for lo, hi in ((290, 962), (962, 5201)):
    s = [r for r in rows if lo <= r[0] < hi and not r[1]]
    print('%d-%d non-HUN records %d: singles-only |S|<=1 ok %d, |S|<=2 ok %d, |S|<=3 ok %d' % (lo, hi, len(s),
          sum(r[3][0] >= r[2] for r in s), sum(r[4][0] >= r[2] for r in s), sum(r[5][0] >= r[2] for r in s)))
    h = [r for r in rows if lo <= r[0] < hi and r[1]]
    print('   HUN %d: any with singles |S|<=3 >= L ? %d' % (len(h), sum(r[5][0] >= r[2] for r in h)))
fail = [r for r in rows if r[0] >= 962 and r[4][0] < r[2]]
print('962+ records where |S|<=2 singles fail:', len(fail))
for r in fail[:12]:
    o = [x for x in out if x['dg'] == r[0]][0]
    print('  %.1f L=%d best2=%d %s  best3=%d  full=%d' % (r[0], r[2], r[4][0], [kind(o, k) + ':%d' % o['lv'][k][2] for k in r[4][1]], r[5][0], r[6]))
# which kinds make up the best pair
cnt = collections.Counter()
for o in out:
    if o['dg'] < 962: continue
    b = best_singles(o, 2); cnt[tuple(sorted(kind(o, k) for k in b[1]))] += 1
print('kinds of best |S|<=2 (962+):', cnt.most_common(10))
