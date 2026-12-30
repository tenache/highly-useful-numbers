"""Candidate injection E -> A: an E element d has levels (r+1, u) with u <= c(n)_{>=2} and (r, u) not HCN.
Try a = (r, u + e_k): swap the twig P' for one more copy of the next prime in line at level k. It is an A
element when u_k = c_k(n) (so a leads n by exactly one, at k) and a is HCN.
Report: how many E elements have at least one such k; with k restricted to estep's best S when known;
and whether a greedy matching (smallest k first) is injective.
usage: python -I inject1.py N lo_digits [estep.tsv ...]
"""
import sys, math
import numpy as np
from collections import defaultdict, Counter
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
        v = l.split('\t'); bestS[round(float(v[0]), 2)] = set(int(x) for x in v[7].split('+'))
rec = np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]
K = lev.shape[1]
e = np.eye(K, dtype=np.int32)
tot = cover = coverS = totS = 0; inj_fail = 0; ks = Counter(); stepsS = 0; stepsS_ok = 0
for a, b in zip(rec[:-1], rec[1:]):
    if dg[a] < LO or not np.array_equal(lev[b], lev[a] + e[0]): continue
    c = lev[a]; r = int(c[0])
    E = [lev[i] for i in by1[r+1] if (lev[i, 1:] <= c[1:]).all() and (lev[i] - e[0]).tobytes() not in hcn]
    if not E: continue
    S = bestS.get(round(float(dg[a]), 2))
    used = set(); usedS = set(); okS = True
    for d in E:
        tot += 1
        base = d - e[0]
        cands = [k for k in range(1, K) if base[k] == c[k] and (base + e[k]).tobytes() in hcn]
        if cands: cover += 1; ks[cands[0] + 1] += 1
        free = [k for k in cands if (base + e[k]).tobytes() not in used]
        if free: used.add((base + e[free[0]]).tobytes())
        elif cands: inj_fail += 1
        if S is not None:
            totS += 1
            cS = [k for k in cands if k + 1 in S and (base + e[k]).tobytes() not in usedS]
            if cS: coverS += 1; usedS.add((base + e[cS[0]]).tobytes())
            else: okS = False
    if S is not None: stepsS += 1; stepsS_ok += okS
print(f'E elements {tot}; with some k giving an A element: {cover}; greedy collisions: {inj_fail}')
print('first k used:', sorted(ks.items())[:20])
print(f'with estep best S: E elements {totS}, matched injectively inside S: {coverS}; steps {stepsS}, fully matched {stepsS_ok}')
