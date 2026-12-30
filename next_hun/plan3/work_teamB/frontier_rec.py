"""Frontier records: c_k(n) >= c_k(h) for every earlier HCN h and every level k >= 2. Every level swap wins nothing there."""
import numpy as np
C = np.load('far/lev22000.npy'); h = np.load('far/h22000.npy')
from gaptest import LPR
cum = np.concatenate([[0.], np.cumsum(LPR)]); dg = cum[C.astype(np.int64)].sum(1) / np.log(10)
rec = []; m = -1
for j in range(len(h)):
    if h[j] > m: m = h[j]; rec.append(j)
rec = np.array(rec)
pm = np.maximum.accumulate(C, axis=0)
prev = np.vstack([np.zeros((1, C.shape[1]), C.dtype), pm[:-1]])
lead = (prev[rec, 1:] - C[rec, 1:])            # lead at levels 2..K for each record
front = (lead <= 0).all(1)
hun = set()
for line in open(r'C:/nat/highly-useful-numbers/data/run1/hnn.txt'):
    pass
# HUN = HCN records that are also h-records over all integers; use certify records.tsv flag
import csv
known = [float(r[0]) for r in csv.reader(open(r'C:/nat/highly-useful-numbers/next_hun/certify/records.tsv'), delimiter='\t') if r and r[0][0].isdigit() and r[-1].strip() in ('1', 'True', 'yes', 'HUN')]
print('records', len(rec), '| frontier records', front.sum())
fd = dg[rec[front]]
print('frontier records by digits:', np.round(fd, 1).tolist()[:60], '...' if len(fd) > 60 else '')
print('frontier past 961.5 digits:', np.round(fd[fd > 961.5], 1).tolist())
print('known HUN digits (records.tsv flag):', len(known), np.round(known, 1).tolist()[:120])
kd = np.array(known)
fr_set = set(np.round(fd, 3)); 
print('HUN that are frontier:', sum(any(abs(x - y) < 1e-3 for y in fd) for x in kd), 'of', len(kd))
print('frontier that are HUN:', sum(any(abs(x - y) < 1e-3 for y in kd) for x in fd[fd < 5200]), 'of', (fd < 5200).sum(), '(below 5200)')
# which level carries the smallest lead past 962 digits: the lowest level with lead > 0
big = dg[rec] > 961.5
lowest = np.array([np.argmax(l > 0) + 2 if (l > 0).any() else 0 for l in lead[big]])
u, c = np.unique(lowest, return_counts=True); print('lowest leading level at records past 962:', dict(zip(u.tolist(), c.tolist())))
nlead = (lead[big] > 0).sum(1); print('number of leading levels: min %d, median %d' % (nlead.min(), np.median(nlead)))
