"""Round 5: is the pure-step counting |E| <= |A_S| + |F| true for EVERY S that rules n out, or only for some?
On every pure step between consecutive h-records past 962 digits (Team B's exact data to 22,000 digits):
for each S among single levels {k} and pairs {j,k}, 2 <= j < k <= 7 (admissible at these sizes: product of
boundary primes << P), compute Delta_S(n) = |Box(n,S)| - |Loss(n)| and |A_S(n)|, and test
   Delta_S(n) >= 0  and  |E| > |A_S| + |F|      (S rules n out but is not inherited by n').
"""
import itertools, numpy as np
exec(open('eflook.py').read().split('rec = []')[0])
rec = []; m = -1
for j in range(len(h)):
    if h[j] > m: m = h[j]; rec.append(j)
e1 = np.zeros(K, np.int32); e1[0] = 1
runmax = np.maximum.accumulate(C, axis=0)
Ss = [(k,) for k in range(2, 8)] + list(itertools.combinations(range(2, 8), 2))
viol = []; nsteps = 0; grow = 0; inherit_any = 0; summary = []
for a, b in zip(rec[:-1], rec[1:]):
    if dg[b] < 962 or not ((C[b] - C[a]) == e1).all(): continue
    nsteps += 1
    r = int(C[a, 0]); ca = C[a]
    g0 = group(r); Ln = g0[(C[g0, 1:] <= ca[1:]).all(1)]
    g1 = group(r + 1); Ln1 = g1[(C[g1, 1:] <= ca[1:]).all(1)]
    E = sum(1 for d in Ln1 if (C[d] - e1).tobytes() not in keys)
    F = sum(1 for g in Ln if (C[g] + e1).tobytes() not in keys)
    if E <= F:
        continue                      # L does not grow: every S is inherited (Theorem A)
    grow += 1
    # rows that can lead n at some level 2..7: from the first row exceeding c_k(n) at some k
    f = min(int(np.searchsorted(runmax[:, k - 1], ca[k - 1] + 1)) for k in range(2, 8))
    D = C[f:a] - ca
    L = len(Ln)
    okS = []
    for S in Ss:
        mask_rest = np.ones(len(D), bool)
        for k in range(2, K + 1):
            if k in S: mask_rest &= D[:, k - 1] <= 1
            else: mask_rest &= D[:, k - 1] <= 0
        hit = np.zeros(len(D), bool)
        for k in S: hit |= D[:, k - 1] == 1
        box = int((mask_rest & hit & (D[:, 0] < 0)).sum())
        A = int((mask_rest & hit & (D[:, 0] == 0)).sum())
        delta = box - L
        if delta >= 0:
            okS.append((S, delta, A))
            if E > A + F:
                viol.append((float(dg[b]), S, delta, A, E, F))
    if any(E <= A + F for _, _, A in okS): inherit_any += 1
    summary.append((float(dg[b]), E - F, len(okS), sum(1 for _, _, A in okS if E <= A + F)))
print(f'pure steps past 962 digits: {nsteps}; L grows (|E| > |F|) at {grow}')
print(f'at those, some ruling-out S (|S|<=2, levels 2-7) is inherited: {inherit_any}')
print(f'(S, step) pairs where S rules n out but is NOT inherited: {len(viol)}')
for v in viol[:15]:
    print('   digits %.1f  S=%s  Delta_S(n)=%d  |A_S|=%d  |E|=%d  |F|=%d' % v)
S_ = np.array([s[1:] for s in summary])
if len(S_):
    print('per growing step: ruling-out S count median', np.median(S_[:, 1]), '| inherited among them median', np.median(S_[:, 2]),
          '| steps where none of these S is inherited:', int((S_[:, 2] == 0).sum()), '| steps with no ruling-out S of this family:', int((S_[:, 1] == 0).sum()))
