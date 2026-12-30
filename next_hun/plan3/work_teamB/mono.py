import sys, pickle, numpy as np
sys.path.insert(0, '.')
from common import C, dg, H, records
prof = {o['j']: o for o in pickle.load(open('profile2.pkl', 'rb'))}
R = [j for j in records() if dg[j] > 290]
pure = []; Lup = 0; bestdown = 0; bestdown_ex = []; kdown = 0; ktot = 0
for a, b in zip(R[:-1], R[1:]):
    d = (C[b] - C[a]).astype(int)
    if not (d[0] == 1 and (d[1:] == 0).all()): continue
    pa, pb = prof[a], prof[b]
    dL = pb['L'] - pa['L']; Lup += dL > 0
    if pb['best'][0] < pa['best'][0]:
        bestdown += 1; bestdown_ex.append((round(dg[b], 1), pa['best'][0], pb['best'][0], dL))
    for k in pb['lv']:
        if k in pa['lv']:
            ktot += 1; kdown += (pb['lv'][k][2] - pb['L']) < (pa['lv'][k][2] - pa['L'])
    pure.append(dL)
pure = np.array(pure)
print('pure steps', len(pure), '| L increases in', Lup, '| max increase', pure.max(), '| hist of increases', np.unique(pure[pure > 0], return_counts=True))
print('best gain decreases along pure step:', bestdown, ' examples', bestdown_ex[:10])
print('single-level gain N_k-L decreases:', kdown, 'of', ktot)
# starts of stretches: records whose predecessor transition is not pure
starts = [b for a, b in zip(R[:-1], R[1:]) if not (((C[b]-C[a])[0] == 1) and ((C[b]-C[a])[1:] == 0).all())]
print('stretch starts:', len(starts), '| HUN among all records >290:', sum(prof[j]['hun'] for j in R), '| HUN that are stretch starts:', sum(prof[j]['hun'] for j in starts))
# is every HUN either a stretch start or preceded (pure) by a HUN?
prev = {b: a for a, b in zip(R[:-1], R[1:])}
bad = [round(dg[j], 1) for j in R if prof[j]['hun'] and j not in starts and j in prev and not prof[prev[j]]['hun']]
print('HUN preceded by a pure step from a non-HUN record:', bad)
