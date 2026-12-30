import numpy as np
R = 'C:/nat/highly-useful-numbers/'
D = np.load('shcn_map.npz'); delta = D['delta']; pre = D['pre']; isS = D['isS']; lg = D['lg']; S_step = D['S_step']
H = np.load(R + 'next_hun/certify/h.npy')
runmax = np.maximum.accumulate(H)
Sidx = np.nonzero(isS)[0]
rows = []
for j in Sidx:
    if lg[j] < 100: continue
    prev_best = runmax[j-1]
    # the earlier HCN holding the record
    jb = int(np.argmax(H[:j]))
    i = pre[j]; p, k, e = S_step[i]
    rows.append((lg[j], H[j], prev_best - H[j], j - jb, lg[j]-lg[jb], int(k), H[j]-H[j-1]))
rows = np.array(rows)
print('SHCN >100 digits:', len(rows))
print('deficit to previous HCN record: min', rows[:,2].min(), 'median', np.median(rows[:,2]), 'max', rows[:,2].max())
print('HCN-index distance to record holder: median', np.median(rows[:,3]), 'max', rows[:,3].max())
print('digits back: median', np.median(rows[:,4]), 'max', rows[:,4].max())
print('by step level:', {int(k): int((rows[:,5]==k).sum()) for k in np.unique(rows[:,5])})
for k in np.unique(rows[:,5]):
    s = rows[:,5]==k
    print(' level', int(k), 'min deficit', rows[s,2].min(), 'median', np.median(rows[s,2]))
# also h(N_i) - h(previous HCN)
print('h(N)-h(prev HCN): min', rows[:,6].min(), 'median', np.median(rows[:,6]))
# smallest deficits
o = np.argsort(rows[:,2])[:15]
for r in rows[o]: print([round(x,1) for x in r])
