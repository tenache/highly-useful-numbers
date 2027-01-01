"""What if we look at how one HUN leads to the next: does each divide the next, and what is the ratio?"""
import sys, math; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); import common as C
import numpy as np
d = C.load(1100); E, P, hun = d['E'], d['P'], d['hun']
idx = np.nonzero(hun)[0]
def fac(e): return '·'.join(f'{int(p)}^{int(a)}' if a > 1 else str(int(p)) for p, a in zip(P, e) if a) or '1'
chain_breaks = 0; kinds = {}
for a, b in zip(idx[:-1], idx[1:]):
    diff = E[b].astype(int) - E[a].astype(int)
    if (diff < 0).any(): chain_breaks += 1; kind = 'not a multiple'
    else:
        nz = diff[diff > 0]; kind = f'{len(nz)} prime(s), total exponent {int(nz.sum())}'
    kinds[kind] = kinds.get(kind, 0) + 1
print('HUN:', len(idx), '| consecutive pairs where the next is NOT a multiple:', chain_breaks)
for k, v in sorted(kinds.items(), key=lambda x: -x[1]): print(f'  {v:3d}  {k}')
print('\nratios next/previous (when a multiple), first 40 and last 10:')
out = []
for a, b in zip(idx[:-1], idx[1:]):
    diff = E[b].astype(int) - E[a].astype(int)
    out.append(fac(np.maximum(diff, 0)) + ('' if (diff >= 0).all() else '  / ' + fac(np.maximum(-diff, 0))))
print('  ' + ', '.join(out[:40])); print('  ...', ', '.join(out[-10:]))
# how many HUN are "prime-step" (next = previous * one prime)?
ps = sum(1 for a, b in zip(idx[:-1], idx[1:]) if ((E[b].astype(int) - E[a]) >= 0).all() and (E[b].astype(int) - E[a]).sum() == 1)
print('\nsteps that multiply by exactly one prime:', ps, 'of', len(idx) - 1)
