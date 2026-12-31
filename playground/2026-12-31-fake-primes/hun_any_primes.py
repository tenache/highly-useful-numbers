"""HCN and HUN for any increasing list of "primes" (real numbers > 1).

The method is the exact stalk method of avance_2027/GENERATE.md and avance_2027/small.py,
rewritten for logarithms: every size is a sum of logs of the given primes, stored as an exact
integer in fixed point (scale 2^96), so all size comparisons are exact for the given logs.
Every HCN is R_r * F (R_r the product of the first r primes, F a record for g = prod (e+2)/2),
the stalks come from shifted comparisons, h(n) counts the HCN dividing n (1 and n included),
and a HUN is an HCN that sets an h record and has no smaller rival with as many HCN divisors.

usage: python -I hun_any_primes.py <system> <digits> [seed] [bound factor, default 1.6]
systems: real, random, smooth, gaps07, gaps10, dense, sparse, holes2x, logpoisson, log100, logsq, pow50, pow25, cramer, jitter
"""
import sys, math, random, time, json, bisect
from decimal import Decimal, getcontext
from itertools import accumulate
from pathlib import Path
import numpy as np

getcontext().prec = 50
SCALE = 1 << 96
LN10 = int((Decimal(10).ln() * SCALE).to_integral_value())
SMALL = [2, 3, 5, 7, 11, 13]          # every system starts with the real first six primes
TMAX = 40000.0                        # largest "prime" generated; run() raises it to fit the digits

def fix_int(n):                       # ln of an integer, in fixed point
    return int((Decimal(n).ln() * SCALE).to_integral_value())

def fix_float(v, rng):                # a made-up prime given by its ln (a float), with generic low bits
    return (int(v * (1 << 52)) << 44) | rng.getrandbits(44)

def real_primes(limit):
    ok = bytearray(b'\x01') * (limit + 1); ok[0:2] = b'\x00\x00'
    for p in range(2, math.isqrt(limit) + 1):
        if ok[p]: ok[p*p::p] = bytes((limit - p*p)//p + 1)
    return [p for p in range(limit + 1) if ok[p]]

def grow(rng, ustep, need):
    """After 13, add primes e^u with u -> u + ustep(u) until the sum of the u passes need."""
    L = [fix_int(p) for p in SMALL]; u = math.log(13.0); tot = sum(math.log(p) for p in SMALL)
    while tot < need:
        u = ustep(u); tot += u
        L.append(fix_float(u, rng))
    return L

def system(name, seed, need=0.0):
    """Return (logs in fixed point, description). Logs strictly increasing."""
    rng = random.Random(seed)
    ex = lambda: rng.expovariate(1.0)
    if name == 'cramer':              # odd integers m > 13 kept with probability 2/ln m (gaps >= 2, like real primes)
        L = [fix_int(p) for p in SMALL]; tot = sum(math.log(p) for p in SMALL); m = 15
        while tot < need:
            if rng.random() < 2 / math.log(m):
                u = math.log(m); tot += u
                L.append(fix_float(u, rng))
            m += 2
        return L, f'random odd integers after 13, each kept with probability 2/ln m, seed {seed}'
    if name == 'jitter':              # after 13, gaps ln t times a uniform factor in [0.5, 1.5]
        L = [fix_int(p) for p in SMALL]; t = 13.0; tot = sum(math.log(p) for p in SMALL)
        while tot < need:
            t += math.log(t) * rng.uniform(0.5, 1.5)
            u = math.log(t); tot += u
            L.append(fix_float(u, rng))
        return L, f'jittered primes after 13 (gaps ln t times uniform [0.5, 1.5]), seed {seed}'
    if name in ('log100', 'logsq', 'pow50', 'pow25'):
        if name == 'log100':          # pi(t) ~ 100 ln t: consecutive ratios about 1.01, never tending to 1
            return grow(rng, lambda u: u + ex() / 100, need), f'sparse random primes, pi(t) ~ 100 ln t, seed {seed}'
        if name == 'logsq':           # pi(t) ~ 10 (ln t)^2: ratios tend to 1, slowly
            return grow(rng, lambda u: u + ex() / (20 * u), need), f'sparse random primes, pi(t) ~ 10 (ln t)^2, seed {seed}'
        a = 0.5 if name == 'pow50' else 0.25    # pi(t) ~ t^a: gaps exponential with mean t^(1-a)/a
        return grow(rng, lambda u: math.log(math.exp(u) + ex() * math.exp((1 - a) * u) / a), need), \
            f'sparse random primes, pi(t) ~ t^{a:g}, seed {seed}'
    if name == 'real':
        return [fix_int(p) for p in real_primes(int(TMAX))], 'the real primes'
    if name in ('random', 'dense', 'sparse'):   # Cramer-style: after 13, gaps exponential with mean c ln t
        c = {'random': 1.0, 'dense': 0.5, 'sparse': 2.0}[name]
        L = [fix_int(p) for p in SMALL]; t = 13.0; tot = sum(math.log(p) for p in SMALL)
        while tot < need:
            t += rng.expovariate(1.0) * c * math.log(t)
            u = math.log(t); tot += u
            L.append(fix_float(u, rng))
        return L, f'random primes after 13 (gaps exponential, mean {c:g} ln t), seed {seed}'
    if name == 'logpoisson':          # very sparse: after 13, ln t grows by exponential steps of mean 0.1
        L = [fix_int(p) for p in SMALL]; u = math.log(13.0)
        while u < math.log(TMAX):
            u += rng.expovariate(10.0)
            L.append(fix_float(u, rng))
        return L, f'very sparse random primes after 13 (ln t grows by steps of mean 0.1), seed {seed}'
    if name == 'holes2x':             # real primes with no prime in [X, 2X) for X = 100, 400, 1600, ...
        ps = real_primes(int(TMAX)); holes = []; X = 100
        while X < TMAX:
            holes.append((X, 2 * X)); X *= 4
        keep = [p for p in ps if not any(a <= p < b for a, b in holes)]
        return [fix_int(p) for p in keep], 'real primes with no prime in [X, 2X) for X = 100, 400, 1600, ... (breaks Bertrand)'
    if name == 'smooth':              # perfectly regular: after 13, every gap is exactly ln t
        L = [fix_int(p) for p in SMALL]; t = 13.0
        while t < TMAX:
            t += math.log(t + math.log(t) / 2)
            L.append(fix_float(math.log(t), rng))
        return L, 'smooth primes after 13 (every gap exactly about ln t)'
    if name in ('gaps07', 'gaps10'):  # real primes with big holes at 100, 200, 400, ...
        ps = real_primes(int(TMAX)); X = 100.0; holes = []
        while X < TMAX:
            holes.append((X, X + (X ** 0.7 if name == 'gaps07' else 0.1 * X))); X *= 2
        keep = [p for p in ps if not any(a <= p <= b for a, b in holes)]
        what = 'X^0.7' if name == 'gaps07' else '0.1 X'
        return [fix_int(p) for p in keep], f'real primes with no prime in [X, X + {what}] for X = 100, 200, 400, ...'
    raise SystemExit('unknown system ' + name)

THETA = [None] + [math.log2(1 + 1/k) for k in range(1, 200)]

def shcn_F(L, S, lam):
    """ln F of the superior HCN whose size is about lam (used only to size the frontier)."""
    def levels(y):
        out = []
        for k in range(1, 200):
            c = bisect.bisect_right(L, int(THETA[k] * y))
            if c == 0: break
            out.append(c)
        return out
    lo, hi = 0, L[-1]
    for _ in range(200):
        mid = (lo + hi) // 2
        if sum(S[c] for c in levels(mid)) < lam: lo = mid
        else: hi = mid
    return sum(S[c] for c in levels(hi)[1:])

def frontier(L, S, B):
    """All records F <= e^B of g(F) = prod (e+2)/2, as (lnF, score, a, width, levels of F)."""
    rmax = bisect.bisect_right(S, B) - 1
    front = [(0, 1, 0, 0, ())]
    for i in range(rmax - 1, -1, -1):
        lp, Si1 = L[i], S[i + 1]
        max_exp = 3 * (L[rmax] // lp)
        cands = []
        for e in range(max_exp + 1):
            bound = B - e * Si1
            if bound < 0: break
            ez = e * lp
            for z, h, a, s, m in front:
                if z > bound: break
                if a <= e:
                    mm = (tuple(x + 1 for x in m) + (1,) * (e - len(m))) if e else m
                    cands.append((z + ez, h * (2 + e), e, s + (e > 0), mm))
        cands.sort(key=lambda c: c[0])
        best, front = 0, []
        for c in cands:
            if c[1] > best:
                best = c[1]; front.append(c)
    return front, 1 << rmax

def stalks(S, lam, front, den):
    F = [c[0] for c in front]; H = [c[1] for c in front]; W = [c[3] for c in front]
    K = bisect.bisect_left(S, lam) - 1
    lower = [max(1, w) for w in W]
    upper = [min(K, bisect.bisect_left(S, lam - f) - 1) for f in F]
    alive = [i for i in range(len(F)) if lower[i] <= upper[i]]
    Hmax = H[-1]
    for d in range(1, min(K, (Hmax // den).bit_length() + 1) + 1):
        Cd = [S[j + d] - S[j] for j in range(K - d + 1)]
        keep = []
        for i in alive:
            x, y, f, h = lower[i], upper[i], F[i], H[i]
            if x + d <= K and ((h - 1) >> (d - 1)) >= den:      # rival R_(r+d) G, 2^d g(G) >= g(F)
                G = F[bisect.bisect_left(H, ((h - 1) >> d) + 1)]
                if Cd[x] + G < f:
                    x = bisect.bisect_left(Cd, f - G, x, min(y + 1, len(Cd)))
                    if x > y: continue
                    lower[i] = x
            if y >= d and (h << d) <= Hmax:                    # rival R_(r-d) G, g(G) >= 2^d g(F)
                G = F[bisect.bisect_left(H, h << d)]
                if Cd[y - d] + f > G:
                    y = bisect.bisect_right(Cd, G - f, max(0, x - d), y - d + 1) + d - 1
                    if y < x: continue
                    upper[i] = y
            keep.append(i)
        alive = keep
    return [(i, lower[i], upper[i]) for i in alive]

def bits_of(idx, N):
    a = np.zeros(N, dtype=bool); a[idx] = True
    return int.from_bytes(np.packbits(a, bitorder='little').tobytes(), 'little')

def masks_for(levels):
    N = len(levels); Kmax = max(len(v) for v in levels)
    out = []
    for k in range(Kmax):
        col = np.fromiter((v[k] if k < len(v) else 0 for v in levels), dtype=np.int64, count=N)
        mx = int(col.max()); order = np.argsort(col, kind='stable'); vals = col[order]
        cuts = np.searchsorted(vals, np.arange(mx + 2))
        msk = [0] * (mx + 1); acc = 0
        for t in range(mx, -1, -1):
            msk[t] = acc
            acc |= bits_of(order[cuts[t]:cuts[t + 1]], N)
        out.append(msk)
    return out

def rival(masks, S, logn, i, H, node_cap=2_000_000):
    """A smaller number divisible by at least H of the i smaller HCN, or None. 'cap' if unresolved."""
    D = i - H
    if D < 0: return None
    prefix = (1 << i) - 1; base = 0; changes = []
    for col in masks:
        opts = []; prev = None
        for t, mask in enumerate(col):
            bad = mask & prefix
            if bad == prev: continue
            prev = bad
            if bad.bit_count() <= D:
                opts.append((S[t], bad))
                if not bad: break
        base += opts[0][0]
        if base >= logn: return None
        if len(opts) > 1: changes.append([(c - opts[0][0], bad) for c, bad in opts])
    changes.sort(key=lambda col: -col[0][1].bit_count())
    nodes = 0
    def visit(k, m, missed):
        nonlocal nodes
        nodes += 1
        if nodes > node_cap: raise OverflowError
        if k == len(changes): return m
        for q, bad in changes[k]:
            if m + q >= logn: break
            nxt = missed | bad
            if nxt.bit_count() > D: continue
            r = visit(k + 1, m + q, nxt)
            if r is not None: return r
        return None
    try: return visit(0, base, 0)
    except OverflowError: return 'cap'

def run(name, digits, seed=1, bfac=1.6, verbose=True):
    global TMAX
    t0 = time.monotonic()
    TMAX = max(TMAX, 2.0 * digits * math.log(10) + 5000)
    if name == 'logpoisson': TMAX = 1e300
    lam = digits * LN10
    while True:                       # sieve-based systems: widen the range until the primes suffice
        L, what = system(name, seed, 3.0 * digits * math.log(10)); S = [0] + list(accumulate(L))
        if S[-1] > 2 * lam: break
        TMAX *= 2
    B = int(bfac * shcn_F(L, S, lam)) + 20 * SCALE
    front, den = frontier(L, S, B)
    st = stalks(S, lam, front, den)
    rows = [(0, ())] + [(S[r] + front[i][0], (r,) + front[i][4]) for i, a, b in st for r in range(a, b + 1)]
    rows.sort(key=lambda x: x[0])
    sizes = [x[0] for x in rows]; levels = [x[1] for x in rows]; N = len(rows)
    assert all(a < b for a, b in zip(sizes, sizes[1:])), 'two HCN with the same size'
    maxF = max((front[i][0] for i, a, b in st), default=0)
    if verbose: print(f'{name}: {N} HCN below 10^{digits}, frontier {len(front)}, largest lnF {maxF/SCALE:.0f} of bound {B/SCALE:.0f}, {time.monotonic()-t0:.0f}s', flush=True)
    masks = masks_for(levels)
    H = []
    for i, v in enumerate(levels):
        miss = 0
        for k, col in enumerate(masks):
            miss |= col[v[k] if k < len(v) else 0]
        H.append(i + 1 - (miss & ((1 << (i + 1)) - 1)).bit_count())
    lcm = []; cur = []
    for v in levels:
        if len(v) > len(cur): cur += [0] * (len(v) - len(cur))
        for k, c in enumerate(v):
            if c > cur[k]: cur[k] = c
        lcm.append(sum(S[c] for c in cur))
    best = 0; hun = []; survivors = []; records = 0; unresolved = []
    for i in range(N):
        if H[i] <= best: continue
        best = H[i]; records += 1
        if H[i] - 1 < i and lcm[H[i] - 1] < sizes[i]: continue      # the lcm of the first h HCN is smaller
        survivors.append(i)
        m = rival(masks, S, sizes[i], i, H[i])
        if m == 'cap': unresolved.append(i)
        elif m is None: hun.append(i)
    dig = lambda i: int(sizes[i] / SCALE / math.log(10)) + 1 if sizes[i] else 1
    out = dict(system=name, seed=seed, bound_factor=bfac, what=what, digits=digits, hcn=N, primes_used=bisect.bisect_left(S, lam), h_records=records,
               lcm_survivors=len(survivors), last_survivor_digits=dig(survivors[-1]) if survivors else None,
               hun=len(hun), last_hun_digits=dig(hun[-1]), last_hun_h=H[hun[-1]],
               hun_list=[(dig(i), H[i], levels[i][0] if levels[i] else 0) for i in hun], unresolved=[(dig(i), H[i]) for i in unresolved],
               largest_lnF=round(maxF / SCALE, 1), F_bound=round(B / SCALE, 1), seconds=round(time.monotonic() - t0))
    if verbose:
        print(f"  HUN {out['hun']}, last at {out['last_hun_digits']} digits (h={out['last_hun_h']}); h-records {records}, "
              f"lcm survivors {len(survivors)} (last at {out['last_survivor_digits']} digits); unresolved {len(unresolved)}; {out['seconds']}s", flush=True)
    return out

if __name__ == '__main__':
    name, digits = sys.argv[1], int(sys.argv[2]); seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    bfac = float(sys.argv[4]) if len(sys.argv) > 4 else 1.6
    res = run(name, digits, seed, bfac)
    here = Path(__file__).resolve().parent / 'results'; here.mkdir(exist_ok=True)
    tag = '' if bfac == 1.6 else f'_b{bfac:g}'
    (here / f'{name}_{seed}_{digits}{tag}.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
