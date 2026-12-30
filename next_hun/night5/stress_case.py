"""Rebuild one stress-test world (seed, sigma) and explain its failing pairs: prices, E and A_S elements as level
changes, which boundary windows were stretched most, and whether everything relevant is inside the price limit.
usage: python -I stress_case.py N digits seed sigma B
"""
import sys, os, math
os.environ['HUN_SIGMA'] = sys.argv[4]
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], '0', sys.argv[5], '1', sys.argv[3]]
import numpy as np
import price_stress as ps
from collections import Counter
import itertools
seed = int(sys.argv[6])
pr, c = ps.setup()
# re-run the world, keeping internals
rng = np.random.default_rng(seed); p = pr.copy(); K = len(c); r = int(c[0]); top = int((c > 0).sum()) + 3
wins = [(max(1, r - 450), r + 450)] + [(max(1, int(c[k]) - 30), int(c[k]) + 30) for k in range(1, top) if c[k] > 0]
for lo, hi in sorted(set(wins)):
    g0 = np.diff(p[lo:hi + 1]); g = g0.copy(); rng.shuffle(g)
    if ps.SIG > 0: w = g * rng.lognormal(0, ps.SIG, len(g)); g = w * (g.sum() / w.sum())
    p[lo + 1:hi + 1] = p[lo] + np.cumsum(g)
s_, nH, out = ps.run((seed, pr, c))
bad = [o for o in out if o[0] > o[2]]
print(f'seed {seed}: model HCN {nH}, pairs {len(out)}, failing {bad}')
