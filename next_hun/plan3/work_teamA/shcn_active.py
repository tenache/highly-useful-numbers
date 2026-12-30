import numpy as np, sys
sys.argv = ['x']
import active as A
from multiprocessing import Pool
R = A.R
if __name__ == '__main__':
    Z = np.load(R + 'study/hcn_table.npz'); M = Z['M']; dg = Z['dg']
    D = np.load('shcn_map.npz'); isS = D['isS']
    js = [j for j in np.nonzero(isS)[0] if dg[j] > 100]
    tasks = [(j, M[j][:np.count_nonzero(M[j])].astype(np.int64)) for j in js]
    with Pool(6, initializer=A.init) as p: out = sorted(p.imap_unordered(A.run, tasks, chunksize=4))
    Dg = np.array([dg[j] for j, _ in out])
    gl = np.array([r['low'][0] if r['low'] else -10**9 for _, r in out]); gt = np.array([r['top'][0] if r['top'] else -10**9 for _, r in out])
    for lo, hi in ((100,1000),(1000,2500),(2500,4000),(4000,5300)):
        s = (Dg>=lo)&(Dg<hi)
        print(f'SHCN {lo}-{hi}: {s.sum()} | levels2-4 only: fails {(gl[s]<0).sum()} min {gl[s].min()} median {int(np.median(gl[s]))} | top only: fails {(gt[s]<0).sum()} min {gt[s].min()}')
