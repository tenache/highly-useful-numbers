"""Exhaustive single-swap check of every HCN record in study/hcn_table.npz (all HCN up to ~5,200 digits).

h(n) = how many HCN (in the table) divide n. An HCN that is not an h-record among the HCN can't be a HUN
(a smaller HCN holds at least as many). For each record, try every single swap (take one box off the
largest prime P, add one box to prime q < P, q among the first 15): a swap with gain >= 0 gives a smaller
number holding at least as many HCN, so the record is not a HUN. Records that no single swap kills are listed.
Run: python next_hun/certify/certify.py [cores]"""
import os, sys, time, numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
CP = os.path.join(HERE, 'levels.npy')
C = None
def init():
    global C; C = np.ascontiguousarray(np.load(CP))
def hcount(js):
    return js, [int((C[:j + 1] <= C[j]).all(1).sum()) for j in js]
def swaps(a):
    j, e, hn, K = a; P = len(e) - 1; res = []
    for q in range(min(P, 15)):
        v = e.copy(); v[q] += 1; v[P] -= 1
        w = np.minimum.accumulate(v)
        c = np.array([(w >= k).sum() for k in range(1, K + 1)], np.int16)
        res.append(int((C[:j] <= c).all(1).sum()) - hn)
    return j, res
def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)
if __name__ == '__main__':
    cores = int(sys.argv[1]) if len(sys.argv) > 1 else 21
    Z = np.load(os.path.join(REPO, 'study', 'hcn_table.npz')); M = Z['M']; dg = Z['dg']; N = len(dg)
    K = int(M.max()) + 2
    C0 = np.zeros((N, K), np.int16)
    for k in range(1, K + 1): C0[:, k - 1] = (M >= k).sum(1)
    np.save(CP, C0); log('levels', C0.shape, 'max digits', round(float(dg[-1]), 1))
    hun = sorted(float(l.split()[1]) for l in open(os.path.join(REPO, 'data', 'run1', 'hnn.txt')) if l.split()[4] == '1' and float(l.split()[1]) > 0)
    hunidx = set(int(np.argmin(np.abs(dg - x))) for x in hun)
    with Pool(cores, initializer=init) as pool:
        h = np.zeros(N, np.int64); idx = np.arange(N); done = 0
        for js, out in pool.imap_unordered(hcount, [idx[w::400] for w in range(400)]):
            h[js] = out; done += 1
            if done % 50 == 0: log('h counts', done, '/ 400')
        np.save(os.path.join(HERE, 'h.npy'), h)
        rec = []; best = -1
        for j in range(N):
            if h[j] > best: best = h[j]; rec.append(j)
        log('records', len(rec), '| known HUN that are records:', sum(j in rec for j in hunidx), '/', len(hunidx))
        tasks = [(j, M[j][:np.count_nonzero(M[j])].astype(np.int64), int(h[j]), K) for j in rec if M[j].any()]
        G = {}
        for j, res in pool.imap_unordered(swaps, tasks, chunksize=2):
            G[j] = res
            if len(G) % 500 == 0: log('swaps', len(G), '/', len(tasks))
    rows = []
    for j in sorted(G):
        r = G[j]; b = max(r) if r else None
        rows.append((float(dg[j]), int(h[j]), b, r.index(b) if r else -1, j in hunidx))
    with open(os.path.join(HERE, 'records.tsv'), 'w') as f:
        f.write('digits\th\tbest_single_gain\tbest_q_index\tknown_HUN\n')
        for r in rows: f.write('%.4f\t%d\t%s\t%d\t%d\n' % r)
    alive = [r for r in rows if r[2] is not None and r[2] < 0]
    log('records with every single swap losing:', len(alive))
    log('  known HUN among them:', sum(r[4] for r in alive), '/', len(hunidx))
    log('  NOT known HUN (single swaps not enough), digits:', [round(r[0], 1) for r in alive if not r[4]][:60])
    past = [r for r in rows if r[0] > 960.6]
    log('records past 961 digits:', len(past), '| not killed by a single swap:', [round(r[0], 1) for r in past if r[2] is None or r[2] < 0][:60])
    if past: log('smallest best gain past 961 digits:', min(r[2] for r in past if r[2] is not None), 'at', [round(r[0], 1) for r in past if r[2] == min(x[2] for x in past if x[2] is not None)][:5])
