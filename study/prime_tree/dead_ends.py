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
MAXK = 9          # proven only for nodes with at most this many 2s (see above)

def add(tab, s):  # every node off the 2-spine that heads a branch holding s, keyed by its exponents below its largest prime
    if s[0] > MAXK: return
    for j in range(1, len(s)):
        key = ','.join(map(str, s[:j]))
        if tab.get(key, 0) < s[j]: tab[key] = s[j]

M = np.load(os.path.join(REPO, 'study', 'hcn_table.npz'))['M']
hcn = {}
for row in M:
    add(hcn, [int(e) for e in row[:np.count_nonzero(row)]])
hnn, hun = {}, {}
for l in open(os.path.join(REPO, 'data', 'run1', 'hnn.txt')):
    f = l.split()
    lev = [int(c) for c in f[5].split(',')] if len(f) > 5 else []   # levels: c_k = number of primes with exponent >= k
    if not lev: continue
    s = [sum(1 for c in lev if c >= i) for i in range(1, lev[0] + 1)]
    add(hnn, s)
    if f[4] == '1': add(hun, s)
out = {'c': hcn, 'n': hnn, 'u': hun, 'maxk': MAXK}
print({k: len(v) for k, v in out.items() if k != 'maxk'})

# Exact check: a node alive for HCN and for HNN but dead for HUN must head a branch holding an HCN,
# so it is a prefix of some HCN with at most MAXK twos.  Try all of them.
combo = []
for key, top in hcn.items():
    for e in range(1, top + 1):
        if hnn.get(key, 0) >= e and hun.get(key, 0) < e: combo.append((key, e))
print('proven branches ruled out only by the combination:', len(combo), combo[:10])
for page in [os.path.join(HERE, f) for f in ('fractal_dead.html', 'fractal_size_dead.html', 'fractal_size_binary.html')]:
  if os.path.exists(page):
    s = open(page, encoding='utf-8').read()
    s = re.sub(r'const DEAD=.*?;//DEAD', 'const DEAD=' + json.dumps(out, separators=(',', ':')) + ';//DEAD', s, flags=re.S)
    open(page, 'w', encoding='utf-8').write(s); print('wrote', page)
