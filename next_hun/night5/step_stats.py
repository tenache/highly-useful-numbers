"""Per pure step n -> n' (consecutive h-records): dL = |Loss(n')|-|Loss(n)| = |E|-|F|, and candidate payers:
I_r  = HCN strictly between n and n' with c_1 = r (same largest prime as n),
A_all = HCN with c_1 = r, levels>=2 <= c(n)+1 with at least one +1 (A_S for S = every level),
A_S  = for the best S that estep chose (when an estep file covers the step).
usage: python -I step_stats.py N lo_digits [estep.tsv ...]
"""
import sys, math, glob
import numpy as np
from collections import defaultdict
N, LO = int(sys.argv[1]), float(sys.argv[2])
lev = np.load(f'../night4/data/lev{N}.npy').astype(np.int32)
h = np.load(f'../night4/data/h{N}.npy')
npr = int(lev[:, 0].max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]: s[q*q::q] = False
pr = np.nonzero(s)[0][:npr]
cl = np.concatenate([[0.0], np.cumsum(np.log10(pr))])
dg = cl[lev].sum(axis=1)
hcn = set(r.tobytes() for r in lev)
by1 = defaultdict(list)
for i, r1 in enumerate(lev[:, 0]): by1[int(r1)].append(i)
bestS = {}
for f in sys.argv[3:]:
    for l in list(open(f))[1:]:
        v = l.split('\t'); bestS[round(float(v[0]), 2)] = (v[7], int(v[9]))
rec = np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]
e1 = np.zeros(lev.shape[1], np.int32); e1[0] = 1
rows = []
for a, b in zip(rec[:-1], rec[1:]):
    if dg[a] < LO or not np.array_equal(lev[b], lev[a] + e1): continue
    c = lev[a]; r = int(c[0])
    L2 = [i for i in by1[r+1] if (lev[i, 1:] <= c[1:]).all()]
    L1 = [i for i in by1[r] if (lev[i, 1:] <= c[1:]).all()]
    E = sum((lev[i] - e1).tobytes() not in hcn for i in L2)
    F = sum((lev[i] + e1).tobytes() not in hcn for i in L1)
    Ir = sum(1 for i in range(a+1, b) if lev[i, 0] == r)
    cand = by1[r]
    Aall = 0; AS = None
    S = bestS.get(round(float(dg[a]), 2))
    Sset = set(int(x) for x in S[0].split('+')) if S else None
    cnt = 0
    for i in cand:
        d = lev[i, 1:] - c[1:]
        if (d <= 1).all() and (d == 1).any():
            Aall += 1
            if Sset is not None:
                lv = set(k + 2 for k in np.nonzero(d == 1)[0])
                if lv <= Sset: cnt += 1
    if Sset is not None: AS = cnt
    rows.append((float(dg[a]), r, len(L2) - len(L1), E, F, Ir, Aall, AS, S[1] if S else None))
rows = np.array([[x if x is not None else -1 for x in r] for r in rows], float)
print('steps', len(rows))
g = rows[rows[:, 2] > 0]
print('steps where Loss grows (dL>0):', len(g))
print('  dL <= I_r (HCN between n and n\' with the same largest prime):', int((g[:, 2] <= g[:, 5]).sum()))
print('  dL <= A_all:', int((g[:, 2] <= g[:, 6]).sum()), '  min A_all - dL:', int((g[:, 6] - g[:, 2]).min()))
h_ = g[g[:, 7] >= 0]
if len(h_):
    print('  with estep best S:', len(h_), ' my A_S == estep A_S:', int((h_[:, 7] == h_[:, 8]).sum()), ' dL <= A_S:', int((h_[:, 2] <= h_[:, 7]).sum()))
print('  min I_r - dL:', int((g[:, 5] - g[:, 2]).min()), ' max dL:', int(g[:, 2].max()))
print('all steps: I_r == 0 on', int((rows[:, 5] == 0).sum()), '; dL > 0 with I_r == 0:', int(((rows[:, 2] > 0) & (rows[:, 5] == 0)).sum()))
np.savetxt(f'step_stats_{N}.tsv', rows, fmt='%.4f', delimiter='\t', header='digits\tr\tdL\tE\tF\tI_r\tA_all\tA_S_mine\tA_S_estep', comments='')
