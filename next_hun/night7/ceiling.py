"""Agent A's ceiling test (AGENTS.md). For every HCN n up to 96,000 digits, U(n) = number of primes where n's
exponent is below the ceiling (the largest exponent of that prime among HCN up to n, i.e. the lcm of all HCN
so far). In levels: the union of the intervals (c_j(n), C_j(n)], C_j = running max of c_j. Compare HUN with
typical HCN and with h-records, by size. usage: python -I ceiling.py"""
import numpy as np
lev = np.load('../night4/data/lev96000.npy', mmap_mode='r'); hm = np.load('../night4/data/h96000.npy')
dg = np.load('dig96000.npy'); N = len(hm)
U = np.empty(N, np.int32); C = np.zeros(lev.shape[1], np.int32)
for a in range(0, N, 200000):
    c = np.asarray(lev[a:a + 200000]).astype(np.int32)
    Cr = np.maximum.accumulate(np.vstack([C[None], c]), axis=0)[1:]; C = Cr[-1]
    ln = (Cr - c).sum(axis=1)
    ov = np.clip(Cr[:, 1:] - c[:, :-1], 0, None).sum(axis=1)
    U[a:a + 200000] = ln - ov
np.save('ceiling_U.npy', U)
rows = [l.split() for l in open('../../data/run1/hnn.txt').read().splitlines()]
hun = {(int(r[0]), int(r[2])) for r in rows if r[4] == '1'}
isH = np.array([(int(d), int(h)) in hun for d, h in zip(dg, hm)]) if False else None
key = dg.astype(np.int64) * 10**7 + hm
hk = np.array(sorted(d * 10**7 + h for d, h in hun))
isH = np.isin(key, hk)
rec = hm > np.concatenate([[-1], np.maximum.accumulate(hm)[:-1]])
print(f'{N} HCN; HUN found {isH.sum()} of {len(hun)}; h-records {rec.sum()}')
bands = [(1, 52), (52, 102), (102, 224), (224, 299), (299, 866), (866, 962), (962, 5200), (5200, 22000), (22000, 50000), (50000, 96001)]
print('digits          HCN     U median (10%..90%)   HUN: n, U median, min   h-records: n, U median, min')
for a, b in bands:
    m = (dg >= a) & (dg < b)
    if not m.any(): continue
    u = U[m]; uh = U[m & isH]; ur = U[m & rec]
    s = f'{a:>6}-{b:<6} {m.sum():8d}   {np.median(u):5.0f} ({np.quantile(u,.1):.0f}..{np.quantile(u,.9):.0f})'
    s += f'   {len(uh):4d} {np.median(uh) if len(uh) else float("nan"):5.0f} {uh.min() if len(uh) else -1:4d}'
    s += f'   {len(ur):6d} {np.median(ur):5.0f} {ur.min():4d}'
    print(s)
