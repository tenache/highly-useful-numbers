"""Show the lost families and the shell families of one h-record, as offsets from v, with their runs.
usage: python -I show_fam.py <digits of an h-record> [S levels comma-separated]"""
import sys, math
import numpy as np
lev = np.load('../night4/data/lev96000.npy')
inv = np.load('prof_inv.npy'); lh = np.load('prof_lohi.npy'); dig = np.load('dig96000.npy')
lo, hi, cnt, first = lh.T
rep = np.full(len(lo), -1); rep[inv[::-1]] = np.arange(len(inv))[::-1]
Pm = lev[rep, 1:].astype(np.int32)
h = np.load('../night4/data/h96000.npy')
rec = np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]
i = int(rec[np.argmin(np.abs(dig[rec] - float(sys.argv[1])))])  # nearest h-record
c = lev[i].astype(np.int32); r = int(c[0]); v = c[1:]
S = [int(t) for t in sys.argv[2].split(',')] if len(sys.argv) > 2 else [2]
print(f'HCN at {dig[i]:.2f} digits, r = {r}, v = {v[:12].tolist()}..., S = {S}; own family run [{lo[inv[i]]}, {hi[inv[i]]}]')
act = (lo <= r) & (hi >= r)
le_v = (Pm <= v).all(axis=1)
up = v.copy()
for k in S: up[k - 2] += 1
W = (Pm <= up).all(axis=1) & ~le_v
def fmt(u):
    d = Pm[u] - v; nz = np.nonzero(d)[0]
    return ' '.join(f'{j+2}:{d[j]:+d}' for j in nz) or '='
loss = np.nonzero(act & le_v)[0]
print(f'lost families: {len(loss)} (of {act.sum()} active); ages r - a(u): median {np.median(r - lo[loss]):.0f}')
for u in loss[np.argsort(lo[loss])][:12]:
    print(f'   run [{lo[u]-r:+5d}, {hi[u]-r:+5d}]  {fmt(u)}')
sh = np.nonzero(W)[0]
part = np.clip(np.minimum(hi[sh], r - 1) - lo[sh] + 1, 0, None)
print(f'shell families: {len(sh)}, with run below r: {(part>0).sum()}, Box = {part.sum()}')
for j in np.argsort(-part)[:15]:
    u = sh[j]; print(f'   run [{lo[u]-r:+5d}, {hi[u]-r:+5d}]  below r {part[j]:4d}   {fmt(u)}')
