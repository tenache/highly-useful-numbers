"""The layer test below 10,000 primes, on real and made-up primes: where does it fail, and how far above 1 is it?

For every HCN n with r = omega(n) primes (S_s = all HCN with at most s primes, N(s) = |S_s|, T(s) = lcm S_s):
  d       the smallest offset with T(r - d) < n                       (size half; always d >= 1)
  need    N(r) - N(r - d), the misses the layer test needs
  miss    N(r) - h(n), the members of S_r that do not divide n       (the test excludes n iff miss >= need)
  single  the largest number of members of S_r with c_k above c_k(n), over k (Hail's one-prime-power certificate)
Rows: r, d, need, miss, single, best k, ln n, exponents of 2, 3 and 5, h-record among HCN (0/1), HUN (0/1).
union margin = miss / need, single margin = single / need. A HUN always has union margin < 1.
The HCN list is complete below 10^digits; only n below 10^(2 digits / 3) are analysed, and the script checks that every
layer they use lies well inside the list.
usage: python -I layer_margin.py <system> <digits> [seed]    (writes results/margin_<system>_<seed>_<digits>.json)"""
import sys, math, json, bisect, time
from itertools import accumulate
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hun_any_primes as H


def hcn_list(name, digits, seed, bfac=1.6):
    """Every HCN below 10^digits for the given prime system, as (ln n fixed point, (c_1, c_2, ...)), sorted."""
    H.TMAX = max(H.TMAX, 2.0 * digits * math.log(10) + 5000)
    if name == 'logpoisson': H.TMAX = 1e300
    lam = digits * H.LN10
    while True:
        L, what = H.system(name, seed, 3.0 * digits * math.log(10)); S = [0] + list(accumulate(L))
        if S[-1] > 2 * lam: break
        H.TMAX *= 2
    B = int(bfac * H.shcn_F(L, S, lam)) + 20 * H.SCALE
    front, den = H.frontier(L, S, B)
    st = H.stalks(S, lam, front, den)
    rows = [(0, ())] + [(S[r] + front[i][0], (r,) + front[i][4]) for i, a, b in st for r in range(a, b + 1)]
    rows.sort(key=lambda x: x[0])
    return S, lam, rows, what


def main(name, digits, seed):
    t0 = time.monotonic()
    S, lam, rows, what = hcn_list(name, digits, seed)
    sizes = [x[0] for x in rows]; levels = [x[1] for x in rows]; N = len(rows)
    # h(n), exactly as in hun_any_primes.run()
    masks = H.masks_for(levels)
    h = np.empty(N, dtype=np.int64)
    for i, v in enumerate(levels):
        miss = 0
        for k, col in enumerate(masks):
            miss |= col[v[k] if k < len(v) else 0]
        h[i] = i + 1 - (miss & ((1 << (i + 1)) - 1)).bit_count()
    Kmax = max(len(v) for v in levels)
    lev = np.zeros((N, Kmax), dtype=np.int64)
    for i, v in enumerate(levels): lev[i, :len(v)] = v
    c1 = lev[:, 0]; R = int(c1.max())
    lnf = np.array([s / H.SCALE for s in sizes])
    # completeness: analyse n below 10^(2 digits/3); every HCN with at most r primes must lie far below 10^digits
    lim = 2 * lam // 3
    top = np.zeros(R + 1); np.maximum.at(top, c1, lnf); top = np.maximum.accumulate(top)
    an = np.array([s <= lim for s in sizes]); rmax = int(c1[an].max())
    room = lam / H.SCALE - top[rmax]          # ln of the gap between the largest HCN with <= rmax primes and 10^digits
    # N(s), the lcm T(s) by levels, and ln T(s) exactly in fixed point
    Ns = np.cumsum(np.bincount(c1, minlength=R + 1))
    mx = np.zeros((R + 1, Kmax), dtype=np.int64); np.maximum.at(mx, c1, lev)
    bk = np.maximum.accumulate(mx, axis=0)
    lnT = [sum(S[int(c)] for c in row) for row in bk]
    # for each level k >= 2: count[s][v] = #{m : c_1(m) <= s, c_k(m) > v}
    counts = []
    for k in range(1, Kmax):
        vmax = int(lev[:, k].max())
        hist = np.zeros((R + 1, vmax + 2), dtype=np.int64); np.add.at(hist, (c1, lev[:, k]), 1)
        cum = np.cumsum(hist, axis=0)
        above = np.cumsum(cum[:, ::-1], axis=1)[:, ::-1]          # above[s][v] = #{c_k >= v}
        counts.append(np.concatenate([above[:, 1:], np.zeros((R + 1, 1), dtype=np.int64)], axis=1))  # > v
    idx = np.flatnonzero(an & (c1 > 0)); r = c1[idx]
    sv = np.array([min(int(ri) - 1, bisect.bisect_left(lnT, sizes[i]) - 1) for i, ri in zip(idx, r)])  # largest s < r with T(s) < n
    d = r - sv; need = Ns[r] - Ns[sv]; miss = Ns[r] - h[idx]
    best = np.zeros(len(idx), dtype=np.int64); bestk = np.zeros(len(idx), dtype=np.int64)
    for k in range(1, Kmax):
        c = counts[k - 1][r, lev[idx, k]]
        up = c > best; best[up] = c[up]; bestk[up] = k + 1
    out = list(zip(idx.tolist(), r.tolist(), d.tolist(), need.tolist(), miss.tolist(), best.tolist(), bestk.tolist(), lnf[idx].tolist()))
    A = np.array(out, dtype=float)
    hun, top_h = [], 0                         # h-records among HCN (the HUN are among them)
    for i in range(N):
        if h[i] > top_h: top_h = int(h[i]); hun.append(i)
    # which h-records are HUN: the same lcm filter and rival search as hun_any_primes.run()
    lcm, cur = [], []
    for v in levels:
        if len(v) > len(cur): cur += [0] * (len(v) - len(cur))
        for k, c in enumerate(v):
            if c > cur[k]: cur[k] = c
        lcm.append(sum(S[c] for c in cur))
    is_hun = set()
    for i in hun:
        if h[i] - 1 < i and lcm[h[i] - 1] < sizes[i]: continue
        m = H.rival(masks, S, sizes[i], i, int(h[i]))
        assert m != 'cap', 'unresolved rival search'
        if m is None: is_hun.add(i)
    rec = set(hun)
    ex = [(len(levels[i]), sum(1 for c in levels[i] if c >= 2), sum(1 for c in levels[i] if c >= 3), int(i in rec), int(i in is_hun))
          for i in idx]                          # exponents of 2, 3, 5; h-record; HUN
    res = dict(system=name, seed=seed, digits=digits, what=what, hcn=N, analysed=len(out), rmax=rmax,
               room_ln=round(float(room), 1), seconds=round(time.monotonic() - t0),
               rows=[[o[1], o[2], o[3], o[4], o[5], o[6], round(o[7], 2), *e] for o, e in zip(out, ex)],
               hun=len(is_hun),
               h_records=[[int(c1[i]), int(h[i]), round(float(lnf[i]), 2)] for i in hun])
    (HERE / 'results').mkdir(exist_ok=True)
    f = HERE / 'results' / f'margin_{name}_{seed}_{digits}.json'
    f.write_text(json.dumps(res))
    u = A[:, 4] / A[:, 3]; sg = A[:, 5] / A[:, 3]
    fail = A[u < 1, 1]; sfail = A[sg < 1, 1]
    print(f'{name} {seed}: {N} HCN, analysed {len(out)} (r <= {rmax}, room e^{room:.0f}); layer test fails for {len(fail)} HCN, '
          f'last at r = {int(fail.max()) if len(fail) else 0}; one prime power fails for {len(sfail)}, last at r = '
          f'{int(sfail.max()) if len(sfail) else 0}; {res["seconds"]}s -> {f.name}', flush=True)


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1)
