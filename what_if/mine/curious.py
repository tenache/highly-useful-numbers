"""Curious-property sweep over the 107 HUN (every HCN below 10^1990 as background). Each test prints one block."""
import sys, math, bisect, random
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent; sys.path.insert(0, str(HERE.parent)); import common as C
import numpy as np
D = 1990
d = C.load(D); E = d['E'].astype(np.int64); P = [int(p) for p in d['P']]; h = d['h']; hun = d['hun']; rec = d['rec']; lnn = d['lnn']
N = len(h); HI = np.nonzero(hun)[0]; EH = E[HI]; HV = [C.value(e, P) for e in EH]; K = len(HI)
T = lambda e: tuple(int(x) for x in e)
hunset = {T(e) for e in EH}
hcnset_small = {T(E[i]) for i in range(N)}
def fac(e): return '·'.join(f'{P[i]}^{int(a)}' if a > 1 else str(P[i]) for i, a in enumerate(e) if a) or '1'

print('T1  gcd / lcm closure of the HUN')
gfail = [(a, b) for a in range(K) for b in range(a + 1, K) if T(np.minimum(EH[a], EH[b])) not in hunset]
lin = sum(T(np.maximum(EH[a], EH[b])) in hunset for a in range(K) for b in range(a + 1, K))
print(f'    pairs {K*(K-1)//2}; gcd NOT a HUN: {len(gfail)}; lcm a HUN: {lin}')
for a, b in gfail[:8]: print(f'      gcd({HV[a]}, {HV[b]}) = {fac(np.minimum(EH[a], EH[b]))}' if HV[b] < 10**30 else f'      pair {a},{b}')
rng = random.Random(1)
for name, pool in [('all HCN < 10^1000', np.nonzero(lnn < 1000 * math.log(10))[0]), ('h-records', np.nonzero(rec)[0])]:
    pool = list(pool); ok = 0
    for _ in range(20000):
        i, j = rng.sample(pool, 2); ok += T(np.minimum(E[i], E[j])) in hcnset_small
    print(f'    background, {name}: gcd of a random pair is an HCN in {ok/200:.1f}% of 20,000 pairs')

print('T2  which HUN divide the last HUN; checkpoints (HUN that divide every later HUN)')
last = EH[-1]; nd = [HV[k] for k in range(K) if (EH[k] > last).any()]
print(f'    HUN not dividing the last one: {len(nd)} {nd[:10]}')
chk = [HV[k] for k in range(K) if all((EH[k] <= EH[j]).all() for j in range(k + 1, K))]
print(f'    checkpoints ({len(chk)}):', [c if c < 10**12 else f'<{len(str(c))} digits>' for c in chk])

print('T3  how far up the HCN list each HUN is divisible by everything')
for k in [9, 10, 20, 50, 80, K - 1]:
    i = HI[k]; bad = np.nonzero(~np.all(E[:i] <= E[i], axis=1))[0]
    j = bad[0] if len(bad) else i
    print(f'    HUN #{k+1} ({lnn[i]/math.log(10):.0f} digits): divisible by all of the first {j} HCN (up to {lnn[j-1]/math.log(10):.0f} digits)')

print('T4  why a HUN misses an earlier HCN: in how many primes is the missed HCN ahead?')
sizes = {}; which = {}
for i in HI:
    ah = E[:i] > E[i]; miss = ah.any(1)
    for row in ah[miss]:
        s = int(row.sum()); sizes[s] = sizes.get(s, 0) + 1
        key = tuple(P[t] for t in np.nonzero(row)[0][:3]); which[key] = which.get(key, 0) + 1
print('    number of primes ahead -> count:', dict(sorted(sizes.items())))
print('    most common "ahead" prime sets:', sorted(which.items(), key=lambda x: -x[1])[:8])

print('T5  HNN (record holders over all integers) as lcm of HCN: fewest HCN needed')
hnn = [(int(a), int(b), int(c)) for a, b, c in (l.split() for l in open(ROOT / 'reference' / 'first_search_hnn_2000_digits.txt'))]
hnnset = {x[0] for x in hnn}
dist = {}; examples = {}
for n, hh, isc in hnn:
    if n.bit_length() > D * 3.32: continue
    v = []; m = n
    for p in P:
        a = 0
        while m % p == 0: m //= p; a += 1
        v.append(a)
        if m == 1: break
    if m != 1: dist['prime beyond table'] = dist.get('prime beyond table', 0) + 1; continue
    v = np.array(v + [0] * (E.shape[1] - len(v)))
    divs = np.nonzero(np.all(E <= v, axis=1))[0]
    r = int((v > 0).sum()); ends = [t for t in range(r) if t == r - 1 or v[t + 1] != v[t]]
    masks = set()
    for j in divs:
        m_ = 0
        for b, t in enumerate(ends):
            if E[j, t] == v[t]: m_ |= 1 << b
        masks.add(m_)
    full = (1 << len(ends)) - 1; masks = sorted(masks, key=lambda x: -bin(x).count('1')); best = None
    for k in range(1, 5):
        from itertools import combinations
        if any((lambda c: (sum(c) if False else 0) or True)(c) and (np.bitwise_or.reduce(c) == full) for c in combinations(masks[:60], k)):
            best = k; break
    key = best if best else '>4'
    dist[key] = dist.get(key, 0) + 1
    if key not in examples: examples[key] = (len(str(n)), isc)
print('    fewest HCN whose lcm is the HNN -> count:', dict(sorted(dist.items(), key=str)), ' examples (digits, is HCN):', examples)

print('T6  HUN - 1 and HUN + 1: probable primes (Miller-Rabin, 16 bases)')
def isprp(m):
    if m < 2: return False
    for p in P[:60]:
        if m % p == 0: return m == p
    dd, s = m - 1, 0
    while dd % 2 == 0: dd //= 2; s += 1
    for a in P[:16]:
        x = pow(a, dd, m)
        if x in (1, m - 1): continue
        for _ in range(s - 1):
            x = x * x % m
            if x == m - 1: break
        else: return False
    return True
lo = [n for n in HV if isprp(n - 1)]; hi_ = [n for n in HV if isprp(n + 1)]; tw = [n for n in HV if n in lo and n in hi_]
big = lambda L: [x if x < 10**15 else f'<{len(str(x))} digits>' for x in L]
print(f'    n-1 prime: {len(lo)} of {K}: {big(lo)}'); print(f'    n+1 prime: {len(hi_)}: {big(hi_)}'); print(f'    twin primes around: {big(tw)}')

print('T7  Harshad (divisible by the sum of its digits)')
hz = [n for n in HV if n and n % sum(map(int, str(n))) == 0]
print(f'    HUN that are Harshad: {len(hz)} of {K - 1} (excluding 1? no: 1 counts); not Harshad: {big([n for n in HV if n % sum(map(int, str(n)))])}')
sm = [C.value(E[i], P) for i in range(1, N, 37)]
print(f'    background: sampled HCN Harshad share {np.mean([n % sum(map(int, str(n))) == 0 for n in sm]):.3f}')

print('T8  Robin exceptions, sigma(n) >= e^gamma n lnln n, among HUN and HCN up to 10^6')
G = math.exp(0.5772156649015329)
def sig(e): return math.prod((P[i] ** (int(a) + 1) - 1) // (P[i] - 1) for i, a in enumerate(e) if a)
rob = lambda i: sig(E[i]) >= G * C.value(E[i], P) * math.log(math.log(C.value(E[i], P)))
small = [i for i in range(1, N) if lnn[i] < math.log(1e6)]
print('    HUN (2..10^6) that are Robin exceptions:', [C.value(E[i], P) for i in small if hun[i] and rob(i)])
print('    HUN (2..10^6) that are not:', [C.value(E[i], P) for i in small if hun[i] and not rob(i)])
print('    HCN (2..10^6) that are exceptions but not HUN:', [C.value(E[i], P) for i in small if not hun[i] and rob(i)])

print('T9  steps between consecutive HUN')
kinds = {}; trades = []
for k in range(K - 1):
    dif = EH[k + 1] - EH[k]; a = EH[k]; r = int((a > 0).sum())
    if (dif >= 0).all():
        if dif.sum() == 1:
            t = int(np.nonzero(dif)[0][0]); kind = 'x next new prime' if t == r else f'x existing prime {P[t]}'
        else: kind = f'x {int(dif.sum())} factors'
    else:
        kind = 'trade'; trades.append((k + 1, fac(np.maximum(dif, 0)) + ' / ' + fac(np.maximum(-dif, 0))))
    kinds[kind] = kinds.get(kind, 0) + 1
print('    ', dict(sorted(kinds.items(), key=lambda x: -x[1])))
print('     trades (step number: up / down):', trades)
print('T10 h increments between consecutive HUN:', np.diff(h[HI]).tolist())
print('T11 tau(HUN) is itself an HCN:', sum(T(E[0]) is None for _ in []) or '', end='')
def tauv(e): return math.prod(int(a) + 1 for a in e if a)
hcnvals = {C.value(E[i], P) for i in range(N) if lnn[i] < 300 * math.log(10)}
ti = [HV[k] for k in range(K) if tauv(EH[k]) in hcnvals]
print(f' {len(ti)} of {K}; background HCN share: {np.mean([tauv(E[i]) in hcnvals for i in range(0, N, 50)]):.3f}')
print('T12 self-conjugate exponent partitions among HUN:', [HV[k] for k in range(K) if (lambda a: list(a) == [int((a >= j).sum()) for j in range(1, len(a) + 1)])(EH[k][EH[k] > 0])])
print('T13 lcm of the two HUN around each trade: is it an HNN?', [(s, T(np.maximum(EH[s - 1], EH[s])) and (C.value(np.maximum(EH[s - 1], EH[s]), P) in hnnset)) for s, _ in trades])
