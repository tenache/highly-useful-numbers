"""What if we place HUN on Robin's criterion, the bridge between divisors and the Riemann hypothesis?

Robin (1984): RH <=> sigma(n) < e^gamma n ln ln n for every n > 5040. The numbers that come closest are the
colossally abundant (CA) numbers, and under RH their gap e^gamma - sigma(n)/(n ln ln n) shrinks like 1/sqrt(ln n).
So the normalized gap  g(n) = (e^gamma - sigma(n)/(n ln ln n)) * sqrt(ln n)  says how "RH-extremal" n is.
We compute g for every HCN below 10^1100, mark the HUN, the superior HCN (SHCN) and the CA numbers."""
import sys, math; from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); import common as C
import numpy as np
d = C.load(1100); E, P, hun, rec, lnn = d['E'], d['P'].astype(float), d['hun'], d['rec'], d['lnn']
G = math.exp(0.5772156649015329)
lp = np.log(P)
# ln sigma(n)/n = sum ln((1 - p^-(a+1)) / (1 - 1/p))
A = E.astype(float)
ls = (np.log1p(-np.exp(-(A + 1) * lp)) - np.log1p(-1 / P)).sum(1)
ok = lnn > math.log(5041)
R = np.exp(ls) / np.log(np.maximum(lnn, 1.1))
g = (G - R) * np.sqrt(np.maximum(lnn, 1))

def chain(crit):
    """All numbers of a family given by critical epsilons crit[(i, k)] (prime index i has exponent >= k iff eps <= crit)."""
    items = sorted(crit.items(), key=lambda x: -x[1]); e = np.zeros(E.shape[1], int); out = set(); tot = 0.0
    for (i, k), _ in items:
        e[i] = max(e[i], k); tot = float(e @ lp)
        if tot > lnn.max(): break
        out.add(tuple(e))
    return out
K = 60
shcn = chain({(i, k): math.log(1 + 1 / k) / lp[i] for i in range(E.shape[1]) for k in range(1, K)})
ca = chain({(i, k): math.log((P[i] ** (k + 1) - 1) / (P[i] ** (k + 1) - P[i])) / lp[i] for i in range(E.shape[1]) for k in range(1, K)})
rows = [tuple(int(x) for x in e) for e in E]
def pad(t): return tuple(t) + (0,) * (E.shape[1] - len(t))
is_s = np.array([r in shcn for r in rows]); is_c = np.array([r in ca for r in rows])
print(f'HCN below 10^1100: {len(rows)}; SHCN among them {is_s.sum()}, CA among them {is_c.sum()} (of {len(ca)} CA numbers in range)')
hi = np.nonzero(hun)[0]
print(f'HUN that are SHCN: {(is_s & hun).sum()} of {hun.sum()};  HUN that are CA: {(is_c & hun).sum()}')
print(f'HCN that are SHCN: {is_s.mean():.3%};  h-records (557) that are SHCN: {(is_s & rec).sum()}')
m = ok
for name, sel in [('all HCN', m), ('SHCN', m & is_s), ('CA (that are HCN)', m & is_c), ('h-records', m & rec), ('HUN', m & hun)]:
    v = g[sel]; print(f'  normalized Robin gap, {name:18s}: n={sel.sum():6d}  median {np.median(v):.3f}  min {v.min():.3f}  max {v.max():.3f}')
# rank of each HUN among HCN of nearby size (window of 200 HCN): 0 = closest to the Robin bound
ranks = []
for i in hi:
    if not ok[i]: continue
    lo, up = max(0, i - 100), min(len(g), i + 101); w = g[lo:up]
    ranks.append((w < g[i]).mean())
print(f'  HUN percentile of the gap among the 200 nearest HCN (0 = closest to the bound): median {np.median(ranks):.2f}, '
      f'share in the closest 10%: {np.mean(np.array(ranks) < 0.1):.2f}')
# Robin's inequality itself: the largest HCN ratio sigma/(n lnln n) beyond 5040, and does any HUN violate it (it can't: RH is a theorem)
print('  max sigma/(n ln ln n) over HCN > 5040:', f'{R[ok].max():.5f}', '< e^gamma =', f'{G:.5f}')
try:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    x = lnn / math.log(10)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.scatter(x[m], g[m], s=1, c='#bbbbbb', label='HCN')
    ax.scatter(x[m & is_c], g[m & is_c], s=6, c='#3b7dd8', label='colossally abundant')
    ax.scatter(x[m & hun], g[m & hun], s=14, c='#d8573b', label='HUN')
    ax.set_xlabel('digits'); ax.set_ylabel('(e^γ − σ(n)/(n ln ln n))·√ln n'); ax.set_xscale('log')
    ax.set_title('How close each HCN comes to Robin\'s bound (lower = closer)'); ax.legend()
    fig.tight_layout(); fig.savefig(HERE / 'robin.png', dpi=130)
    print('plot:', HERE / 'robin.png')
except Exception as ex: print('no plot:', ex)
