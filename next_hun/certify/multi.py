"""Second pass: records that no single swap kills (from records.tsv) get multi-box swaps:
take one box off the largest prime P, add one box to each of 1-4 distinct primes q (among the first 30)
with product < P (so the new number is smaller): the first 15 primes and the primes that raise a level. Gain >= 0 kills the record. Known HUN are included as a
check: a kill of a known HUN would mean a bug. Run after certify.py: python next_hun/certify/multi.py [cores]"""
import os, sys, time, itertools, numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
C = None
def init():
    global C; C = np.ascontiguousarray(np.load(os.path.join(HERE, 'levels.npy')))
PR = [2]
while len(PR) < 4000:
    k = PR[-1] + 1
    while any(k % p == 0 for p in PR if p * p <= k): k += 1
    PR.append(k)
def run(a):
    j, e, hn, K = a; P = len(e) - 1; lp = np.log(PR[P]); best = (-10**9, None)
    # candidates: the first 15 primes, plus the prime that raises each level k >= 2 by one
    # (the first prime whose exponent is k-1, i.e. index c_k), as the level swap of the conjecture does
    lev = [int((e >= k).sum()) for k in range(1, int(e.max()) + 2)]
    qs = sorted(set(range(min(P, 15))) | {lev[k - 1] for k in range(2, len(lev) + 1) if lev[k - 1] < P})
    for r in (1, 2, 3, 4):
        for S in itertools.combinations(qs, r):
            if sum(np.log(PR[q]) for q in S) >= lp: continue
            v = e.copy(); v[P] -= 1
            for q in S: v[q] += 1
            w = np.minimum.accumulate(v); c = np.array([(w >= k).sum() for k in range(1, K + 1)], np.int16)
            g = int((C[:j] <= c).all(1).sum()) - hn
            if g > best[0]: best = (g, tuple(PR[q] for q in S))
            if g >= 0: return j, best
    return j, best
if __name__ == '__main__':
    cores = int(sys.argv[1]) if len(sys.argv) > 1 else 21
    Z = np.load(os.path.join(REPO, 'study', 'hcn_table.npz')); M = Z['M']; dg = Z['dg']
    h = np.load(os.path.join(HERE, 'h.npy')); K = np.load(os.path.join(HERE, 'levels.npy')).shape[1]
    rows = [l.split('\t') for l in open(os.path.join(HERE, 'records.tsv')).read().split('\n')[1:] if l]
    want = [(float(r[0]), r[4] == '1') for r in rows if r[2] != 'None' and int(r[2]) < 0 and float(r[0]) > 10]
    tasks = []
    for d, isHUN in want:
        j = int(np.argmin(np.abs(dg - d))); tasks.append((j, M[j][:np.count_nonzero(M[j])].astype(np.int64), int(h[j]), K))
    hun = {int(np.argmin(np.abs(dg - d))) for d, x in want if x}
    print(time.strftime('%H:%M:%S'), len(tasks), 'records to test,', len(hun), 'of them known HUN', flush=True)
    out = {}
    with Pool(cores, initializer=init) as pool:
        for j, b in pool.imap_unordered(run, tasks): out[j] = b
    with open(os.path.join(HERE, 'multi.tsv'), 'w') as f:
        f.write('digits\tknown_HUN\tbest_gain\tadded_primes\n')
        for j in sorted(out): f.write('%.4f\t%d\t%d\t%s\n' % (dg[j], j in hun, out[j][0], out[j][1]))
    bad = [round(float(dg[j]), 1) for j in out if j in hun and out[j][0] >= 0]
    left = [round(float(dg[j]), 1) for j in out if j not in hun and out[j][0] < 0]
    print(time.strftime('%H:%M:%S'), 'known HUN killed (would be a bug):', bad, flush=True)
    print('non-HUN records still alive after 1-4 box swaps:', left)
    print('past 961 digits still alive:', [x for x in left if x > 960.6])
