import sys, pickle, collections, numpy as np
sys.path.insert(0, '.')
from common import C, dg, PR, records
act = {j: (L, g) for j, L, g in pickle.load(open('active.pkl', 'rb'))}
prof = {o['j']: o for o in pickle.load(open('profile2.pkl', 'rb'))}
R = [j for j in records() if dg[j] > 290]
best_act = {j: max(g.values()) if g else -act[j][0] for j, (L, g) in act.items()}
s = [j for j in R if dg[j] > 960.6]
print('active fails 961-5200:', sum(best_act[j] < 0 for j in s), 'of', len(s), '| 4500-5200:', sum(best_act[j] < 0 for j in s if dg[j] >= 4500), 'of', sum(dg[j] >= 4500 for j in s), '| worst', min(best_act[j] for j in s))
# Q1a: which full best S are inherited on pure steps; added primes
small = {2, 3, 5, 7}; kinds = collections.Counter()
pure = [(a, b) for a, b in zip(R[:-1], R[1:]) if ((C[b] - C[a])[0] == 1) and ((C[b] - C[a])[1:] == 0).all()]
for a, b in pure:
    o = prof[a]; ps = [PR[o['lv'][k][0]] for k in o['best'][2]]
    tag = 'only 2,3,5,7' if set(ps) <= small else ('uses level 2-4 prime' if any(k <= 4 for k in o['best'][2]) else 'other (levels>=5, prime>7)')
    kinds[tag] += 1
print('best full S at pure steps (1177):', dict(kinds))
# Q1b: active inheritance on pure steps
n_ok = n_tot = 0; marg = []; lost_rule = 0; both = 0
for a, b in pure:
    ga = act[a][1]; gb = act[b][1]
    if not ga: continue
    S = max(ga, key=ga.get)
    if ga[S] < 0: continue
    n_tot += 1
    if S in gb:
        marg.append(gb[S] - ga[S]); n_ok += gb[S] >= ga[S]; lost_rule += gb[S] < 0
    else: lost_rule += 1
print('pure steps where n is ruled out by an active swap:', n_tot, '| same active swap non-decreasing:', n_ok, '| min margin', min(marg), '| quantiles', np.quantile(marg, [0, .05, .5]))
print('pure steps from active-ruled-out n to active-not-ruled-out n\':', sum(1 for a, b in pure if best_act[a] >= 0 and best_act[b] < 0))
print('pure steps from active-not-ruled-out to active-ruled-out:', sum(1 for a, b in pure if best_act[a] < 0 and best_act[b] >= 0))
# all active swaps (not only best): inheritance of every S with gain>=0
viol = 0; tot = 0
for a, b in pure:
    for S, g in act[a][1].items():
        if g >= 0 and S in act[b][1]:
            tot += 1; viol += act[b][1][S] < g
print('every active S with gain>=0 at n: decreases at n\':', viol, 'of', tot)
# Q2: resets
resets = [(a, b) for a, b in zip(R[:-1], R[1:]) if (lambda d: len([x for x in d if x]) == 1 and d[0] == 0 and d.max() == 1)((C[b] - C[a]).astype(int))]
print('resets:', len(resets), '| after-reset record ruled out by active swap:', sum(best_act[b] >= 0 for a, b in resets),
      '| past 962:', sum(best_act[b] >= 0 for a, b in resets if dg[b] > 962), 'of', sum(dg[b] > 962 for a, b in resets))
lv = collections.Counter(); lvw = collections.Counter()
for a, b in resets:
    k = int(np.argmax((C[b] - C[a]) > 0)) + 1; key = 'level %d' % k if k <= 4 else 'level>=5'
    lv[key] += 1; lvw[key] += best_act[b] >= 0
print('  by reset level: total', dict(lv), ' won by active', dict(lvw))
pickle.dump(best_act, open('best_act.pkl', 'wb'))
