"""Level-2 reach: lead(A) = (largest squared prime of A) - y, y = 1.5^(1/eps) the level-2 threshold of A's SHCN.
Compare the max lead per size bin with the linear scale B*y/eps and the quadratic scale sqrt(2*B*y*ln y/eps).
Then, at the 30 level-2 resets past 962 digits: record lead, gap to next prime, reach, and whether q'^2 appeared earlier."""
import numpy as np, pickle
R = 'C:/nat/highly-useful-numbers/'
import active as A
PR = A.PR.astype(float)
D = np.load('shcn_map.npz'); pre = D['pre']; S_step = D['S_step']; lg = D['lg']
C = np.load(R + 'next_hun/certify/levels.npy').astype(int)
H = np.load(R + 'next_hun/certify/h.npy')
ben = np.load('ben.npy')
eps = S_step[pre + 1, 2]                      # lower end of the SHCN's eps range
y = 1.5 ** (1 / eps); x = 2 ** (1 / eps)
q2 = PR[C[:, 1] - 1]
lead = q2 - y
Bfit = 0.228 * x ** -0.294
Rlin = Bfit * y / eps; Rquad = np.sqrt(2 * Bfit * y * np.log(y) / eps)
print('bin | y | max lead | 95% lead | lin B*y/eps | quad sqrt(2B y ln y/eps) | sqrt(y)*ln y | mean gap ln y')
for lo, hi in ((300,1000),(1000,2000),(2000,3500),(3500,5300)):
    s = (lg >= lo) & (lg < hi)
    print(f'{lo}-{hi} | {np.median(y[s]):.0f} | {lead[s].max():.1f} | {np.quantile(lead[s],.95):.1f} | {np.median(Rlin[s]):.1f} | {np.median(Rquad[s]):.1f} | {np.median(np.sqrt(y[s])*np.log(y[s])):.1f} | {np.log(np.median(y[s])):.1f}')
# per-HCN: does lead respect the linear-in-own-benefit bound? cost of squaring primes in (y, q2] = eps*sum(lam - y)/y <= ben
best = -1; rec = []
for j in range(len(H)):
    if H[j] > best: best = H[j]; rec.append(j)
rec = [j for j in rec if lg[j] > 961]
rows = pickle.load(open('inherit_active.pkl', 'rb'))
pos = {round(lg[j], 4): k for k, j in enumerate(rec)}
out = []
for r in rows[rows[:, 1] == 'reset2']:
    k = pos[round(r[0], 4)]; j = rec[k + 1]
    c2 = C[j, 1]; q = PR[c2 - 1]; qn = PR[c2]
    prior = np.nonzero(C[:j, 1] >= c2 + 1)[0]
    first = prior[0] if len(prior) else None
    # reach now: max lead among the 3000 HCN before j
    lo_ = max(0, j - 3000); Rnow = lead[lo_:j].max()
    age_digits = (lg[j] - lg[first]) if first is not None else -1
    out.append((round(lg[j],1), int(q), int(qn - q), round(q - y[j],1), round(Rnow,1), round(Rnow - (q - y[j]),1), first is not None, round(age_digits,1), int(r[4]) < 0))
print('\nlevel-2 resets: digits | q | gap | record lead l=q-y | reach R (max lead, prev 3000 HCN) | R-l | q\'^2 seen before | age (digits) | active fails')
for o in out: print(o)
o = np.array([(a[2], a[5], a[6], a[8]) for a in out], float)
print('fails with q\'^2 unseen:', int(((o[:,2]==0)&(o[:,3]==1)).sum()), '/ unseen', int((o[:,2]==0).sum()), '| fails with q\'^2 seen:', int(((o[:,2]==1)&(o[:,3]==1)).sum()), '/ seen', int((o[:,2]==1).sum()))
print('gap > R - l:', int((o[:,0] > o[:,1]).sum()), '| of those unseen:', int(((o[:,0] > o[:,1]) & (o[:,2]==0)).sum()))
