"""Level-3 classes around an h-record n = (r, v): class of an HCN m = c_3(m) - v_3.
Prediction (exchange lemma, small prime gaps): every recent divisor of n is in class 0 or -1,
and in class -1 it has v_2 - u_2 in {0, 1}. Checked on every 20th h-record past 5,200 digits,
over the window [n e^-X, n] and the lookback [n e^-3000, n e^-X).
usage: python -I lclass.py"""
import math
import numpy as np
lev = np.load('../night4/data/lev96000.npy', mmap_mode='r'); hm = np.load('../night4/data/h96000.npy')
dg = np.load('dig96000.npy'); L = np.asarray(lev).astype(np.int64); lnn = dg * math.log(10)
R = np.load('bexact.npy'); d, G, X, K, M, Dw, Me = R.T
rec = np.nonzero(hm > np.concatenate([[-1], np.maximum.accumulate(hm)[:-1]]))[0]; rec = rec[dg[rec] > 961]
sel = np.nonzero(d > 5200)[0][::20]
labels = ['<=-2', '-1', '0', '>=+1']
def cls(c3, v3): return np.select([c3 <= v3 - 2, c3 == v3 - 1, c3 == v3], [0, 1, 2], 3)
win_div = np.zeros(4); bad_m1 = 0; early = np.zeros((4, 2)); top = 0
for t in sel:
    i = rec[t]; v = L[i]
    a = int(np.searchsorted(lnn, lnn[i] - X[t], 'left')); b = int(np.searchsorted(lnn, lnn[i] - 3000, 'left'))
    W = L[a:i + 1]; dv = (W <= v).all(axis=1); c = cls(W[:, 2], v[2])
    win_div += np.bincount(c[dv], minlength=4)
    bad_m1 += int(((c == 1) & dv & (v[1] - W[:, 1] > 1)).sum())
    E = L[b:a]; de = (E <= v).all(axis=1); ce = cls(E[:, 2], v[2])
    for k in range(4):
        early[k, 0] += (~de & (ce == k)).sum(); early[k, 1] += ((ce == k)).sum()
    top += int((L[b:i, 2] > v[2]).sum() == 0)
print(f'records sampled: {len(sel)}')
print('window divisors by level-3 class:', dict(zip(labels, win_div.astype(int).tolist())))
print('class -1 window divisors with v_2 - u_2 > 1:', bad_m1)
print('lookback HCN by class: misses / all  ', {labels[k]: f'{int(early[k,0])}/{int(early[k,1])}' for k in range(4)})
print(f'records with no HCN above them at level 3 in the last 3000 log units: {top} of {len(sel)}')
