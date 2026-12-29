"""Which branches of the prime tree can still hold a highly composite (HCN),
highly nested (HNN) or highly useful (HUN) number.

A node m (primes taken in non-decreasing order) heads the branch of all n whose
smallest prime factors, counted with multiplicity, are exactly m's.  So n is in
the branch iff n has m's exponents on every prime below P = P(m) and at least
m's exponent on P.  The branch is alive for a set S iff some s in S does that.

For each set we store, per key = (exponents on the primes below P), the largest
exponent of P seen; only keys whose value is <= LIMIT are kept.  The page looks
the node up: key missing -> dead, P's exponent above the stored max -> dead.

Why the lists are enough (for a node that has left the 2-spine, a2(m) = k):
  * HCN: any HCN N with largest prime Q has a2 >= floor(log2 Q) (swap one Q for
    2^floor(log2 Q): smaller, and d would not drop otherwise).  So an HCN with
    a2 = k has Q < 2^(k+1) and all exponents <= k, hence fewer than
    k*theta(2^(k+1))/ln 10 digits: under 4,100 digits for k <= 9, inside the
    table (all HCN to 5,200 digits).
  * HNN: an HNN with a2 = k has h <= #HCN with a2 <= k (<= 194,763 for k <= 9),
    while every HNN past the list (complete to 45,798 digits) has h > 2,326,004.
  * HUN are HCN, so the HCN bound covers them.
For k >= 10 the answer is "none found in the lists", not a proof.  On the
2-spine (m = 2^e) HCN and HNN are alive for every e; HUN only up to the largest
a2 among the 107 known ones (all HUN up to 45,798 digits).
"""
import json, os, re, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
LIMIT = 10**12
pr = []
x = 2
while len(pr) < 1500:
    if all(x % p for p in pr if p * p <= x): pr.append(x)
    x += 1

def add(tab, s):
    v = 1
    for j, e in enumerate(s):
        key = ','.join(map(str, s[:j]))
        if tab.get(key, 0) < e: tab[key] = e
        v *= pr[j] ** e
        if v > LIMIT: break

M = np.load(os.path.join(REPO, 'study', 'hcn_table.npz'))['M']
hcn = {}
for row in M:
    nz = row[:np.count_nonzero(row)]
    add(hcn, [int(e) for e in nz])
hnn, hun = {}, {}
for l in open(os.path.join(REPO, 'data', 'run1', 'hnn.txt')):
    f = l.split()
    lev = [int(c) for c in f[5].split(',')] if len(f) > 5 else []   # levels: c_k = number of primes with exponent >= k
    if not lev: continue
    s = [sum(1 for c in lev if c >= i) for i in range(1, lev[0] + 1)]
    add(hnn, s)
    if f[4] == '1': add(hun, s)
out = {'c': hcn, 'n': hnn, 'u': hun, 'limit': LIMIT}
print({k: len(v) for k, v in out.items() if k != 'limit'}, 'max a2: HCN', hcn[''], 'HNN', hnn[''], 'HUN', hun[''])

# ---- check every node up to 1e9: which sets keep it alive ----
def alive(tab, ex):          # ex = exponents of m on pr[0..j]
    if not ex: return True
    j = len(ex) - 1
    key = ','.join(map(str, ex[:j]))
    v = 1
    for i in range(j): v *= pr[i] ** ex[i]
    if v > LIMIT: return None
    return key in tab and tab[key] >= ex[j]
combo, stats = [], {}
def walk(ex, val):           # nodes with a staircase-free prefix: enumerate all m <= 1e9 by exponent vectors
    for j in range(len(ex) - 1, len(ex) + 1) if ex else [0]:
        nex = ex[:] if j < len(ex) else ex + [0]
        if j >= len(pr): return
        nex[j] += 1; nv = val * pr[j]
        if nv > LIMIT: continue
        a = tuple(alive(t, nex) for t in (hcn, hnn, hun))
        stats[a] = stats.get(a, 0) + 1
        if a == (True, True, False): combo.append((nv, nex))
        if a[0] or a[1]: walk(nex, nv)   # dead for both: its whole branch is dead, no need to go on
walk([], 1)
print('nodes up to 1e12 (only branches alive for HCN or HNN are opened):', stats)
combo.sort()
print(len(combo), 'alive for HCN and for HNN, dead for HUN; smallest:')
for v, e in combo[:15]: print(' ', v, '=', ' * '.join(f'{pr[i]}^{x}' if x > 1 else str(pr[i]) for i, x in enumerate(e) if x))
page = os.path.join(HERE, 'fractal_dead.html')
if os.path.exists(page):
    s = open(page, encoding='utf-8').read()
    s = re.sub(r'const DEAD=.*?;//DEAD', 'const DEAD=' + json.dumps(out, separators=(',', ':')) + ';//DEAD', s, flags=re.S)
    open(page, 'w', encoding='utf-8').write(s); print('wrote', page)
