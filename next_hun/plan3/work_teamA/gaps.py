"""Left-field test: does a large prime gap right after the last squared prime breed HUN / active-swap failures?
g = (q' - q)/ln q, where q = last prime with exponent >= 2 in the record and q' the next prime (next square in line)."""
import numpy as np, pickle
R = 'C:/nat/highly-useful-numbers/'
import active as A
C = np.load(R + 'next_hun/certify/levels.npy').astype(int)
H = np.load(R + 'next_hun/certify/h.npy'); dg = np.load(R + 'study/hcn_table.npz')['dg']
PR = A.PR
best = -1; rec = []
for j in range(len(H)):
    if H[j] > best: best = H[j]; rec.append(j)
hun = sorted(float(l.split()[1]) for l in open(R + 'data/run1/hnn.txt') if l.split()[4] == '1' and float(l.split()[1]) > 0)
hunidx = set(int(np.argmin(np.abs(dg - x))) for x in hun)
def gap(j):
    c2 = C[j, 1]; q = PR[c2 - 1]; qn = PR[c2]
    return (qn - q) / np.log(q)
rec = [j for j in rec if dg[j] > 200]
G = np.array([gap(j) for j in rec]); isH = np.array([j in hunidx for j in rec]); D = dg[rec]
# null: normalized gaps at random level-2 positions in the same range
print('records 200-5200 digits:', len(rec), '| HUN among them:', isH.sum())
print('gap after last square, HUN: median %.2f mean %.2f' % (np.median(G[isH]), G[isH].mean()), '| non-HUN records: median %.2f mean %.2f' % (np.median(G[~isH]), G[~isH].mean()))
# distinct squares for HUN (HUN in a burst share q)
seen = {}
for j, g, h in zip(rec, G, isH):
    if h: seen[C[j,1]] = (round(dg[j],1), int(PR[C[j,1]-1]), int(PR[C[j,1]]), round(g,2))
print('HUN bursts by last square:', list(seen.values()))
# all level-2 positions (squares) in the range, as a null: normalized gaps of consecutive primes in [q_lo, q_hi]
lo, hi = C[rec[0],1], C[rec[-1],1]
allg = np.array([(PR[i] - PR[i-1]) / np.log(PR[i-1]) for i in range(lo, hi+1)])
print('null (all consecutive gaps in that prime range): median %.2f, share >= 1.5: %.2f' % (np.median(allg), (allg >= 1.5).mean()))
print('HUN distinct-square gaps share >= 1.5: %.2f' % np.mean([v[3] >= 1.5 for v in seen.values()]))
# level-2 resets past 961: active fail vs gap
rows = pickle.load(open('inherit_active.pkl', 'rb'))
r2 = rows[rows[:, 1] == 'reset2']
# recompute gap at n' for each reset2 (find n' by digits order: rows store dg[a]; n' = next record)
recall = [j for j in rec]
pos = {round(dg[j], 4): k for k, j in enumerate(recall)}
out = []
for r in r2:
    k = pos[round(r[0], 4)]; jn = recall[k + 1]
    out.append((gap(jn), int(r[4]) < 0))
out = np.array(out)
print('level-2 resets 962-5200: %d | active fails at n\': %d, gap median fail %.2f vs ok %.2f' % (len(out), out[:,1].sum(), np.median(out[out[:,1]==1,0]), np.median(out[out[:,1]==0,0])))
print('sorted (gap, fail):', sorted([(round(a,2), int(b)) for a, b in out]))
