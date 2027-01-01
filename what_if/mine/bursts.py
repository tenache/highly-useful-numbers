"""What is a burst, exactly? Gaps between consecutive HUN, measured in 'ladder steps': one step of a ladder multiplies
by the next prime p, and p is about ln n, so a gap of g = ln(next/previous) is g / ln ln(previous) steps."""
import sys, math; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); import common as C
import numpy as np
d = C.load(1990); E = d['E'].astype(int); P = [int(p) for p in C.primes_upto(60000)]; hun = d['hun']; lnn = d['lnn']
HI = np.nonzero(hun)[0]; L = lnn[HI]; dig = L / math.log(10)
g = np.diff(L); u = g[1:] / np.log(L[1:-1])          # skip 1 -> 2 (ln ln 1 undefined)
u = np.concatenate([[g[0] / math.log(2)], u])
print('gap in ladder steps, sorted (largest 20):', np.round(np.sort(u)[::-1][:20], 1).tolist())
print('gap in ladder steps, by position:'); print('  ', ' '.join(f'{x:.1f}' for x in u))
for cut in [3, 5, 10, 30]:
    br = np.concatenate([[0], np.nonzero(u > cut)[0] + 1, [len(HI)]])
    runs = [(int(br[i]), int(br[i + 1]) - 1) for i in range(len(br) - 1)]
    print(f'cut {cut:>2} steps: {len(runs)} bursts; sizes {[b - a + 1 for a, b in runs]}; digit ranges {[(round(dig[a]), round(dig[b])) for a, b in runs][-6:]}')
# chains: maximal runs where each HUN divides the next
ch = np.all(E[HI[:-1]] <= E[HI[1:]], axis=1)
print('divisibility breaks (next not a multiple) at positions:', (np.nonzero(~ch)[0] + 1).tolist())
# the last burst relative to L = lcm of all HCN it fully contains
last = HI[-1]; j = int(np.nonzero(~np.all(E[:last] <= E[last], axis=1))[0][0])
Lc = np.maximum.accumulate(E[:j], axis=0)[-1]
print(f'\nlast burst vs L = lcm of the first {j} HCN (all HCN below {lnn[j]/math.log(10):.0f} digits):')
for i in HI[dig > 800]:
    df = E[i] - Lc
    up = '·'.join(str(P[t]) if df[t] == 1 else f'{P[t]}^{df[t]}' for t in np.nonzero(df > 0)[0])
    dn = '·'.join(str(P[t]) if df[t] == -1 else f'{P[t]}^{-df[t]}' for t in np.nonzero(df < 0)[0])
    print(f'  {lnn[i]/math.log(10):6.1f} digits: L' + (f' × {up}' if up else '') + (f' / {dn}' if dn else ''))
