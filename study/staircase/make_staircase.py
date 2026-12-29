"""Build staircase.html: every highly composite number (up to 1,000 digits) drawn as its staircase.
Data: study/hcn_table.npz (exponent vectors) and data/run1/hnn.txt (which are highly useful).
Run from anywhere: python make_staircase.py"""
import os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
Z = np.load(os.path.join(REPO, 'study', 'hcn_table.npz'))
M, dg = Z['M'].astype(int), Z['dg']
n = int(np.searchsorted(dg, 1000)); M, dg = M[:n], dg[:n]
K = int(M.max()); assert K <= 18
AL = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghij"          # symbol = 2*level + (0: +1, 1: -1)
prev = np.zeros(K, int); rows = []
for r in M:
    c = np.array([(r >= k).sum() for k in range(1, K + 1)])
    d = c - prev; prev = c
    rows.append(''.join(AL[2 * k + (0 if v > 0 else 1)] * abs(v) for k, v in enumerate(d) if v))
enc = ','.join(rows)
hun = [float(l.split()[1]) for l in open(os.path.join(REPO, 'data', 'run1', 'hnn.txt')) if l.split()[4] == '1']
hunidx = [0]                                                     # index 0 is the number 1
for h in hun:
    if h == 0: continue
    j = int(np.argmin(np.abs(dg - h)))                           # hnn.txt keeps 5-6 decimals: match the nearest
    if abs(dg[j] - h) < 1e-4: hunidx.append(j + 1)
hunidx = sorted(set(hunidx))
html = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
html = html.replace('%%ENC%%', enc).replace('%%HUN%%', ','.join(map(str, hunidx)))
out = os.path.join(HERE, 'staircase.html')
open(out, 'w', encoding='utf-8').write(html)
print(out, len(html) // 1024, 'KB,', n + 1, 'highly composite numbers,', len(hunidx), 'highly useful')
