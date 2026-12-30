import sys, pickle, numpy as np
sys.path.insert(0, '.')
from multiprocessing import Pool
from common import *
T = [l.split('\t') for l in open(CERT+'/terms.tsv').read().split('\n')[1:] if l]
td = {int(np.argmin(np.abs(dg-float(r[0])))): r for r in T}
def run(j):
    r = td[j]; e = exps(j); S = tuple(PR.index(p) for p in eval(r[5]))
    lost, won, cm = lost_won(j, S)
    raised = (np.nonzero((cm - C[j])[1:] > 0)[0] + 2).tolist()
    # set of HCN level vectors before j (as bytes) -> index
    lo = max(0, lost.min() - 200000)
    keyset = {C[i].tobytes(): i for i in range(lo, j + 1)}
    wonset = set(won.tolist())
    hit_any = 0; hit_won = 0; hit_dom = 0
    for i in lost:
        ok_w = False; ok_any = False
        for k in raised:
            v = C[i].copy(); v[0] -= 1; v[k-1] += 1
            t = keyset.get(v.tobytes())
            if t is not None:
                ok_any = True
                if t in wonset: ok_w = True
        hit_any += ok_any; hit_won += ok_w
    # also: translation by full Delta
    dlt = (cm - C[j]); full = 0
    for i in lost:
        t = keyset.get((C[i] + dlt).tobytes())
        if t is not None and t in wonset: full += 1
    return j, len(lost), len(won), hit_any, hit_won, full
if __name__ == '__main__':
    R = sorted(td)
    with Pool(6) as p: out = p.map(run, R, chunksize=4)
    out = np.array(out)
    print('records', len(out))
    print('total lost', out[:,1].sum(), ' lost with some e_k-translate an HCN:', out[:,3].sum(), ' ... that is won:', out[:,4].sum(), ' full-Delta translate won:', out[:,5].sum())
    print('records where every lost h has a won e_k-translate:', (out[:,4] == out[:,1]).sum())
