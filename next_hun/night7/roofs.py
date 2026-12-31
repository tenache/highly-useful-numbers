"""Strict roofs. An HCN n is a strict roof if no earlier HCN exceeds it at any level k >= 2 (only level 1, the
number of distinct primes, may be exceeded). U2(n) = number of primes where n is below the ceiling at levels >= 2
(same union-of-intervals count as ceiling.py, without level 1). Prints where strict roofs (U2 = 0) and near-roofs
occur, among all HCN and among h-records, and the lcm margin there.
usage: python -I roofs.py"""
import numpy as np
lev = np.load('../night4/data/lev96000.npy', mmap_mode='r'); hm = np.load('../night4/data/h96000.npy')
dg = np.load('dig96000.npy'); mg = np.load('lcm_margin.npy'); N = len(hm)
U2 = np.empty(N, np.int32); C = np.zeros(lev.shape[1] - 1, np.int32)
for a in range(0, N, 200000):
    c = np.asarray(lev[a:a + 200000, 1:]).astype(np.int32)
    Cr = np.maximum.accumulate(np.vstack([C[None], c]), axis=0)[1:]; C = Cr[-1]
    U2[a:a + 200000] = (Cr - c).sum(axis=1) - np.clip(Cr[:, 1:] - c[:, :-1], 0, None).sum(axis=1)
np.save('roof_U2.npy', U2)
rec = hm > np.concatenate([[-1], np.maximum.accumulate(hm)[:-1]])
hun = np.zeros(N, bool); hun[np.load('ceiling_hun_idx.npy')] = True
for t in range(0, 5):
    j = np.nonzero(U2 <= t)[0]
    jr = np.nonzero((U2 <= t) & rec)[0]
    print(f'U2 <= {t}: {len(j)} HCN, last at log10 {dg[j[-1]]:.0f}; h-records {len(jr)}, last at {dg[jr[-1]]:.0f}')
print('HUN: U2 values', np.bincount(U2[hun]))
r0 = np.nonzero(U2 == 0)[0]; r0 = r0[dg[r0] > 961]
print(f'strict roofs past 961 digits: {len(r0)}; lcm margin there: max {mg[r0].max():.1f} (a margin > 0 would kill)'
      if len(r0) else 'no strict roofs past 961 digits')
for lo, hi in ((961, 5200), (5200, 22000), (22000, 50000), (50000, 96001)):
    m = (dg >= lo) & (dg < hi)
    print(f' log10 {lo}-{hi}: U2 min {U2[m].min()}, median {np.median(U2[m]):.0f}; at h-records min {U2[m & rec].min()}, median {np.median(U2[m & rec]):.0f}')
