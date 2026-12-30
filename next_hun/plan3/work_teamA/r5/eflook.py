"""Round 5: structure of E(n') at pure record steps (Team B's Theorem A), on Team B's exact data to 22,000 digits.
For each pure step n -> n' = nP' between consecutive h-records with E nonempty:
  - where E's elements sit (HCN index vs index of n, n'),
  - each d in E: witness y* = least HCN with tau >= tau(d)/2 (= tau(d/P')): check y* < d/P', c_1(y*) >= r+1,
  - whether d -> y* is injective, and whether y* < n,
  - sizes |E|, |F|, |Loss(n)|, and lead_1(n) = #earlier HCN with c_1 > r.
"""
import sys, numpy as np
B = r'C:/Users/thibbard/AppData/Local/Temp/claude/s/477360607333/scratchpad/plan/agentB/far/'
C = np.load(B + 'lev22000.npy').astype(np.int32); h = np.load(B + 'h22000.npy'); K = C.shape[1]


def sieve(n):
    s = np.ones(n + 1, bool); s[:2] = False
    for i in range(2, int(n ** .5) + 1):
        if s[i]: s[i * i::i] = False
    return np.flatnonzero(s)


PR = sieve(400000); LPR = np.log(PR.astype(float))
cum = np.concatenate([[0.], np.cumsum(LPR)])
lns = cum[C].sum(1); dg = lns / np.log(10)
logtau = C.astype(float) @ np.log((np.arange(1, K + 1) + 1) / np.arange(1, K + 1))
keys = {C[i].tobytes(): i for i in range(len(C))}
order = np.argsort(C[:, 0], kind='stable'); c1s = C[order, 0]


def group(r):
    lo, hi = np.searchsorted(c1s, r), np.searchsorted(c1s, r, side='right'); return order[lo:hi]


rec = []; m = -1
for j in range(len(h)):
    if h[j] > m: m = h[j]; rec.append(j)
e1 = np.zeros(K, np.int32); e1[0] = 1
# running max of c_1 (for level-1 leads)
runmax1 = np.maximum.accumulate(C[:, 0])
out = []
nsteps = 0
for a, b in zip(rec[:-1], rec[1:]):
    if dg[b] < 962 or not ((C[b] - C[a]) == e1).all(): continue
    nsteps += 1
    r = int(C[a, 0]); ca = C[a]
    g0 = group(r); Ln = g0[(C[g0, 1:] <= ca[1:]).all(1)]
    g1 = group(r + 1); Ln1 = g1[(C[g1, 1:] <= ca[1:]).all(1)]
    E = [d for d in Ln1 if (C[d] - e1).tobytes() not in keys]
    F = [g for g in Ln if (C[g] + e1).tobytes() not in keys]
    lead1 = int((C[:a, 0] > r).sum())
    if not E:
        out.append((dg[b], 0, len(F), len(Ln), lead1, 0, 0, 0, 0)); continue
    wit = []
    for d in E:
        j = int(np.argmax(logtau >= logtau[d] - np.log(2) - 1e-12))   # least HCN with tau >= tau(d)/2
        assert lns[j] < lns[d] - LPR[r] + 1e-9, 'witness not below d/P'
        assert C[j, 0] >= r + 1, 'witness lacks P'
        wit.append(j)
    pos = [('<n' if d < a else ('n..n\'' if d <= b else '>n\'')) for d in E]
    out.append((dg[b], len(E), len(F), len(Ln), lead1, len(set(wit)), sum(w < a for w in wit), sum(p == '<n' for p in pos), sum(p == "n..n'" for p in pos)))
O = np.array(out)
print('pure steps past 962 digits:', nsteps, ' with E nonempty:', int((O[:, 1] > 0).sum()))
Ene = O[O[:, 1] > 0]
print('E nonempty and lead_1(n) = 0 (impossible by Lemma E0):', int((Ene[:, 4] == 0).sum()))
print('witness map injective on E:', int((Ene[:, 5] == Ene[:, 1]).sum()), 'of', len(Ene), '| witnesses below n: all?', bool((Ene[:, 6] == Ene[:, 1]).all()))
print('E elements below n:', int(Ene[:, 7].sum()), ' between n and n\':', int(Ene[:, 8].sum()), ' total', int(Ene[:, 1].sum()))
print('|E| > |F| in', int((Ene[:, 1] > Ene[:, 2]).sum()), 'steps; |E| <= lead_1 count in', int((Ene[:, 1] <= Ene[:, 4]).sum()))
print('steps with lead_1>0:', int((O[:, 4] > 0).sum()), ' of which E nonempty', int(((O[:, 4] > 0) & (O[:, 1] > 0)).sum()))
np.save(r'C:/Users/thibbard/AppData/Local/Temp/claude/s/477360607333/scratchpad/plan/agentA/r5/eflook.npy', O)
