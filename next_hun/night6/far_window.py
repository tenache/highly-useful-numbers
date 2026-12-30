"""Exact HCN in one SHCN window at any size, from primes near the level thresholds only.

At a critical eps (N = N_i, N' = N_{i+1}), a shape moves each level k by j_k primes; its benefit
  ben = sum_k cost_k(j_k),  cost_k = sum over moved primes p of |eps log p - log(1+1/k)|   (separable),
and d(A)/d(N) = prod_k ((k+1)/k)^(j_k).  DP over levels 2..K keeps, for every reachable (odd part of the ratio,
partial exponent of 2, last move if the next level is coupled), the cheapest shape; level 1 (factor 2 per prime)
then fixes the exponent of 2 so that the ratio lies in (0, log(1+1/k_step)].  HCN in the window = records
(no candidate with larger d is smaller).  Exact once B exceeds every HCN's benefit (checked; B doubles otherwise).
Partition constraints c_k >= c_{k+1} are enforced where they can bind.
usage: python -I far_window.py validate N        (N sample windows against night4/data/lev96000.npy)
       python -I far_window.py at X COUNT        (COUNT consecutive level-1 windows from the first prime >= X)"""
import sys, math, time
import numpy as np

def small_primes(n):
    s = np.ones(n + 1, bool); s[:2] = False
    for q in range(2, int(n ** .5) + 1):
        if s[q]: s[q*q::q] = False
    return np.nonzero(s)[0]
SP = small_primes(5_000_000)
def primes_in(a, b):
    """primes in [a, b] (b < 2.5e13)"""
    a = max(int(a), 2); b = int(b)
    if b <= SP[-1]: return SP[(SP >= a) & (SP <= b)]
    seg = np.ones(b - a + 1, bool)
    for q in SP[SP * SP <= b]:
        st = max(q * q, ((a + q - 1) // q) * q)
        seg[st - a::q] = False
    return np.nonzero(seg)[0] + a

def vp(p, m):
    e = 0
    while m % p == 0: m //= p; e += 1
    return e

def window(eps_c, k_step, B=0.02, cap=30_000_000, verbose=False, full=False):
    eps = eps_c * (1 + 1e-12)
    while True:
        K = 1                                   # every level where even the prime 2 costs <= B
        while eps * math.log(2) - math.log1p(1 / (K + 1)) <= B: K += 1
        ell = np.log1p(1.0 / np.arange(1, K + 1))
        xk = np.exp(ell / eps)
        odd = [p for p in small_primes(K + 1) if p > 2]
        V = np.array([[vp(p, k + 1) - vp(p, k) for p in [2] + odd] for k in range(1, K + 1)], np.int64)
        # level costs
        ups, dns, J = [], [], []
        for k in range(1, K + 1):
            x = xk[k - 1]; lx = math.log(x)
            if x < 4e6:
                above = SP[SP > x][:2_000_000]; below = SP[SP <= x][::-1]
            else:
                jj = math.sqrt(2.5 * B * x / (eps * lx)) + 50
                d = int(jj * lx * 1.6) + 2000
                while True:
                    pp = primes_in(x - d, x + d)
                    above = pp[pp > x]; below = pp[pp <= x][::-1]
                    up = np.cumsum(eps * np.log(above.astype(float)) - ell[k - 1])
                    dn = np.cumsum(ell[k - 1] - eps * np.log(below.astype(float)))
                    if (len(up) and up[-1] > B) and (len(dn) and dn[-1] > B): break
                    d *= 2
            up = np.cumsum(eps * np.log(above.astype(float)) - ell[k - 1])
            dn = np.cumsum(ell[k - 1] - eps * np.log(below.astype(float)))
            up = up[:np.searchsorted(up, B, side='right')]; dn = dn[:np.searchsorted(dn, B, side='right')]
            ups.append(up); dns.append(dn); J.append((len(up), len(dn)))
            if k > 1 and x < 4e6: pass
        # gaps between consecutive levels (c_k - c_{k+1}) where small
        g = []
        for k in range(1, K):
            if xk[k - 1] < 4e6: g.append(int(((SP > xk[k]) & (SP <= xk[k - 1])).sum()))
            else: g.append(10 ** 9)
        bind = [J[k][0] + J[k - 1][1] > g[k - 1] for k in range(1, K)]   # bind[k-1]: levels k, k+1 (1-based)
        # DP
        nodd = len(odd)
        S_odd = np.zeros((1, nodd), np.int32); S_e2 = np.zeros(1, np.int64); S_last = np.zeros(1, np.int64)
        NJ = K if full else 4
        S_cost = np.zeros(1); S_j = np.zeros((1, NJ), np.int8 if full else np.int64)
        peak = 1
        for k in range(2, K + 1):
            up, dn = ups[k - 1], dns[k - 1]
            mv = [(0, 0.0)] + [(j + 1, c) for j, c in enumerate(up)] + [(-(j + 1), c) for j, c in enumerate(dn)]
            if len(mv) == 1 and not bind[k - 2]:
                S_last[:] = 0; continue
            parts = []
            for j, c in mv:
                m = np.ones(len(S_cost), bool)
                if bind[k - 2]: m &= (j - S_last) <= g[k - 2]
                cc = S_cost[m] + c
                keep = cc <= B
                if not keep.any(): continue
                idx = np.nonzero(m)[0][keep]
                o = S_odd[idx] + j * V[k - 1, 1:][None, :]
                e2 = S_e2[idx] + j * V[k - 1, 0]
                la = np.full(len(idx), j if (k < K and bind[k - 1]) else 0, np.int64)
                jc = S_j[idx].copy()
                if full: jc[:, k - 1] = j
                elif k <= 5: jc[:, k - 2] = j
                parts.append((o, e2, la, cc[keep], jc))
            S_odd = np.concatenate([p[0] for p in parts]); S_e2 = np.concatenate([p[1] for p in parts])
            S_last = np.concatenate([p[2] for p in parts]); S_cost = np.concatenate([p[3] for p in parts])
            S_j = np.concatenate([p[4] for p in parts])
            # dedupe on (odd, e2, last) keeping min cost
            keyarr = np.concatenate([S_odd.astype(np.int64), S_e2[:, None], S_last[:, None]], axis=1)
            o = np.lexsort((S_cost,) + tuple(keyarr[:, i] for i in range(keyarr.shape[1] - 1, -1, -1)))
            keyarr = keyarr[o]
            first = np.r_[True, (keyarr[1:] != keyarr[:-1]).any(axis=1)]
            sel = o[first]
            S_odd, S_e2, S_last, S_cost, S_j = S_odd[sel], S_e2[sel], S_last[sel], S_cost[sel], S_j[sel]
            peak = max(peak, len(S_cost))
            if len(S_cost) > cap: raise MemoryError(f'states {len(S_cost)} at level {k}')
        # level 1 closes e2
        logodd = S_odd @ np.log(np.array(odd, float))
        e2f = np.floor(-logodd / math.log(2) + 1e-12).astype(np.int64) + 1
        j1 = e2f - S_e2
        up1, dn1 = ups[0], dns[0]
        c1 = np.full(len(j1), np.inf)
        pos = (j1 > 0) & (j1 <= len(up1)); c1[pos] = up1[j1[pos] - 1]
        neg = (j1 < 0) & (-j1 <= len(dn1)); c1[neg] = dn1[-j1[neg] - 1]
        c1[j1 == 0] = 0.0
        tot = S_cost + c1
        Lr = e2f * math.log(2) + logodd
        ok = (tot <= B) & (Lr <= math.log1p(1 / k_step) + 1e-12)
        odd_ok = S_odd[ok]; tot = tot[ok]; Lr = Lr[ok]; jj = S_j[ok]; j1o = j1[ok]
        # dedupe on odd part
        keyarr = odd_ok.astype(np.int64)
        o = np.lexsort((tot,) + tuple(keyarr[:, i] for i in range(keyarr.shape[1] - 1, -1, -1)))
        first = np.r_[True, (keyarr[o][1:] != keyarr[o][:-1]).any(axis=1)]
        sel = o[first]
        tot, Lr, jj, j1o = tot[sel], Lr[sel], jj[sel], j1o[sel]
        # add N itself
        tot = np.r_[0.0, tot]; Lr = np.r_[0.0, Lr]; jj = np.vstack([np.zeros((1, jj.shape[1]), jj.dtype), jj]); j1o = np.r_[0, j1o]
        if full: jj = jj.astype(np.int32); jj[:, 0] = j1o
        Ls = (tot + Lr) / eps
        o = np.argsort(-Lr, kind='stable')
        Ls_o = Ls[o]
        runmin = np.minimum.accumulate(np.r_[np.inf, Ls_o[:-1]])
        rec = o[Ls_o < runmin - 1e-12 * np.maximum(1, np.abs(Ls_o))]
        Bt = tot[rec].max()
        if Bt < 0.7 * B:
            return dict(K=K, eps=eps_c, x=xk[0], nhcn=len(rec), B=Bt, Bused=B, peak=peak, j=jj[rec], j1=j1o[rec],
                        Lr=Lr[rec], Ls=Ls[rec], ben=tot[rec], J=J, ups=ups, xk=xk)
        B *= 2
        if verbose: print('  B ->', B, flush=True)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'validate':
        NS = int(sys.argv[2])
        lev = np.load('../night4/data/lev96000.npy', mmap_mode='r')
        w = np.genfromtxt('windows.tsv', names=True, delimiter='\t')
        pr = small_primes(3_000_000); lp = np.log(pr.astype(float))
        idx = np.linspace(0, len(w) - 1, NS).astype(int)
        # rebuild crit list the same way as lattice.py to get (eps, k) of each window
        sys.argv = ['lattice.py', '962']
        Kmax = lev.shape[1]; ell = np.log1p(1.0 / np.arange(1, Kmax + 1))
        Th = np.concatenate([[0.0], np.cumsum(lp)])
        lo = 962 * math.log(10)
        top = int(lev[-1, 0]); HI = float(Th[lev[-1]].sum())
        e_hi = ell[0] / math.log(lo / 1.05); e_lo = ell[0] / math.log(HI)
        crit = []
        for k in range(Kmax):
            a = ell[k] / e_hi; b = ell[k] / e_lo
            for i in np.nonzero((lp >= a) & (lp <= b))[0]: crit.append((ell[k] / lp[i], k))
        crit.sort(reverse=True)
        def shcn(eps):
            c = np.searchsorted(pr, (1 + 1 / np.arange(1, Kmax + 1)) ** (1 / eps), side='right')
            return Th[c].sum()
        cm = {}
        for e, k in crit:
            la = shcn(e * (1 + 1e-12))
            cm[round(la / math.log(10), 3)] = (e, k)
        bad = 0
        for i in idx:
            dg = round(float(w['digits'][i]), 3)
            e, k = cm[dg]
            t = time.time(); r = window(e, k + 1, B=2 * float(w['B'][i]) + 1e-4)
            same = (r['nhcn'] == int(w['nhcn'][i])) and abs(r['B'] - float(w['B'][i])) < 1e-6
            bad += not same
            print(f'{dg:10.1f} lev {k+1}  table: {int(w["nhcn"][i]):4d} HCN, B {float(w["B"][i]):.6f}   far_window: {r["nhcn"]:4d}, B {r["B"]:.6f}  '
                  f'{"ok" if same else "MISMATCH"}  states {r["peak"]}  {time.time()-t:.1f}s', flush=True)
        print('mismatches:', bad)
    elif mode == 'at':
        X = float(sys.argv[2]); CNT = int(sys.argv[3])
        p = primes_in(X, X + 20000)
        for q in p[:CNT]:
            t = time.time()
            r = window(math.log(2) / math.log(float(q)), 1, B=0.004, verbose=True)
            jj = r['j']
            print(f'x {q}  digits {float(q)/math.log(10)*1.0:.3e}?  HCN {r["nhcn"]}  B {r["B"]:.3e}  K {r["K"]}  J2 {r["J"][1]}  states {r["peak"]}  '
                  f'{time.time()-t:.0f}s', flush=True)
