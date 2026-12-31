"""The comb: at each level-1 count r, how many profiles are active (A(r) = HCN with c_1 = r), how many are
born and die per step, and how long they live. Also: how the run of u + e_k sits relative to the run of u.
usage: python -I comb.py"""
import numpy as np
lev = np.load('../night4/data/lev96000.npy')
inv = np.load('prof_inv.npy'); lh = np.load('prof_lohi.npy'); dig = np.load('dig96000.npy')
lo, hi, cnt, first = lh.T
c1 = lev[:, 0].astype(np.int64)
R = int(c1.max()) + 2
A = np.bincount(c1, minlength=R)
births = np.bincount(lo, minlength=R); deaths = np.bincount(hi, minlength=R)
# digits at which c_1 = r is first reached
dig_r = np.full(R, np.nan)
order = np.argsort(c1, kind='stable')
firsti = np.full(R, -1); firsti[c1[::-1]] = np.arange(len(c1))[::-1]
dig_r[firsti >= 0] = dig[firsti[firsti >= 0]]
print('  r range        digits         A(r) mean  births/step  deaths/step  mean run of profiles born here')
for a, b in ((100, 300), (300, 1000), (1000, 3000), (3000, 6000), (6000, 10000), (10000, 15000), (15000, 19000)):
    s = slice(a, b)
    bl = (lo >= a) & (lo < b)
    print(f'  {a:>5}-{b:<6} {dig_r[a]:8.0f}-{dig_r[b-1]:<8.0f} {A[s].mean():8.1f}   {births[s].mean():8.3f}    {deaths[s].mean():8.3f}     {cnt[bl].mean():8.1f}   A/L = {A[s].mean()/max(cnt[bl].mean(),1):.3f}')
# u and u + e_k: profiles that differ by +1 at exactly one level k
prof = np.ascontiguousarray(lev[:, 1:])
rep = np.full(len(lo), -1); rep[inv[::-1]] = np.arange(len(inv))[::-1]
P = prof[rep].astype(np.int32)          # one row per profile
key = {P[i].tobytes(): i for i in range(len(P))}
for k in (2, 3, 4, 5, 6):
    j = k - 2
    sh_a, sh_b = [], []
    for i in range(len(P)):
        q = P[i].copy(); q[j] += 1
        t = key.get(q.tobytes())
        if t is not None and lo[i] > 2000:
            sh_a.append(lo[t] - lo[i]); sh_b.append(hi[t] - hi[i])
    sh_a = np.array(sh_a); sh_b = np.array(sh_b)
    if len(sh_a):
        print(f'level {k}: {len(sh_a)} pairs (u, u+e_{k}), start shift median {np.median(sh_a):.0f} (10% {np.quantile(sh_a,.1):.0f}, 90% {np.quantile(sh_a,.9):.0f}), end shift median {np.median(sh_b):.0f} (10% {np.quantile(sh_b,.1):.0f}, 90% {np.quantile(sh_b,.9):.0f})')
np.save('A_r.npy', A)
