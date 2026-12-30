import numpy as np
exec(open('eflook.py').read().split('rec = []')[0])
rec = []; m = -1
for j in range(len(h)):
    if h[j] > m: m = h[j]; rec.append(j)
e1 = np.zeros(K, np.int32); e1[0] = 1
shown = 0
for a, b in zip(rec[:-1], rec[1:]):
    if dg[b] < 962 or not ((C[b] - C[a]) == e1).all(): continue
    r = int(C[a, 0]); ca = C[a]
    g0 = group(r); Ln = g0[(C[g0, 1:] <= ca[1:]).all(1)]
    g1 = group(r + 1); Ln1 = g1[(C[g1, 1:] <= ca[1:]).all(1)]
    E = [d for d in Ln1 if (C[d] - e1).tobytes() not in keys]
    F = [g for g in Ln if (C[g] + e1).tobytes() not in keys]
    if len(E) <= len(F) or shown >= 4: continue
    shown += 1
    print(f'--- step n=#{a} ({dg[a]:.2f} dg) -> n\'=#{b}; |Loss(n)|={len(Ln)} |E|={len(E)} |F|={len(F)}; n core c2..c8 = {ca[1:8].tolist()}')
    for d in E:
        print(f'   E: #{d:7d} dg {dg[d]:.3f}  c-c(n) [1..8] = {(C[d]-ca)[:8].tolist()}   prev HCN #{d-1} diff {(C[d-1]-ca)[:8].tolist()}')
    for g in F:
        print(f'   F: #{g:7d} dg {dg[g]:.3f}  c-c(n) [1..8] = {(C[g]-ca)[:8].tolist()}   next HCN #{g+1} diff {(C[g+1]-ca)[:8].tolist()}')
