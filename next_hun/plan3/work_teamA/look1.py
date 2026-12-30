import numpy as np
R = 'C:/nat/highly-useful-numbers/'
D = np.load('shcn_map.npz'); delta = D['delta']; pre = D['pre']; isS = D['isS']; lg = D['lg']
H = np.load(R + 'next_hun/certify/h.npy')
best = -1; rec = []
for j in range(len(H)):
    if H[j] > best: best = H[j]; rec.append(j)
rec = np.array(rec); isrec = np.zeros(len(H), bool); isrec[rec] = True
hun = sorted(float(l.split()[1]) for l in open(R + 'data/run1/hnn.txt') if l.split()[4] == '1' and float(l.split()[1]) > 0)
hunidx = set(int(np.argmin(np.abs(lg - x))) for x in hun)
print('records', len(rec), 'SHCN', isS.sum(), 'SHCN that are records', (isS & isrec).sum())
for lo, hi in ((0,100),(100,300),(300,1000),(1000,2000),(2000,3500),(3500,5300)):
    s = (lg >= lo) & (lg < hi)
    print(f'{lo}-{hi}: HCN {s.sum()} SHCN {(s&isS).sum()} records {(s&isrec).sum()} SHCN-records {(s&isS&isrec).sum()} HUN {sum(1 for j in hunidx if lo<=lg[j]<hi)} HUN-SHCN {sum(1 for j in hunidx if lo<=lg[j]<hi and isS[j])}')
# delta stats
for lo, hi in ((300,1000),(1000,2000),(2000,3500),(3500,5300)):
    s = (lg >= lo) & (lg < hi)
    d = delta[s]
    print(lo, hi, 'max delta per level', d.max(0)[:12], 'min', d.min(0)[:12])
# HUN deltas
for j in sorted(hunidx):
    if lg[j] > 200: print(round(lg[j],1), 'SHCN' if isS[j] else '', delta[j][:14])
