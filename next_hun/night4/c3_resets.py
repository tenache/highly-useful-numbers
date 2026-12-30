"""C3 at level-2 resets, from 962 to N digits (night 4; extends Team B's 88 resets to 22,001 digits).

Inputs: data/levN.npy, data/hN.npy (hun gen, hun hcount2) and cert_ex_962_N.tsv (HUN_EXHAUSTIVE=2 hun certify:
the best gain of the narrow, squares and active families for every h-record; the full family is skipped, and
that every record is ruled out comes from the regular certificate files cert_*.tsv). A level-2 reset is a pair of consecutive records with
c(n') = c(n) + e_2 exactly (Team A's definition). C3 asks whether, at n', the active family (next-in-line
primes at levels 2-5, no small primes) already has a swap with gain >= 0.
Also: does the prime gap after the last squared prime (q = p_{c_2(n')}, gap to the next prime) predict the
active failures? (Team B: no, AUC 0.51, p = 0.93 on 88 resets.)
usage: python -I c3_resets.py N
"""
import sys, math
import numpy as np

N = int(sys.argv[1])
lev = np.load(f'data/lev{N}.npy').astype(np.int64)
h = np.load(f'data/h{N}.npy')
cert = [l.rstrip('\n').split('\t') for l in open(f'cert_ex_962_{N}.tsv')][1:]

# primes and digits as in hun certify
npr = int(lev[:, 0].max()) + 8
lim = int(npr * (math.log(npr) + math.log(math.log(npr)))) + 100
s = np.ones(lim, bool); s[:2] = False
for q in range(2, int(lim ** .5) + 1):
    if s[q]:
        s[q * q::q] = False
pr = np.nonzero(s)[0][:npr]
cl = np.concatenate([[0.0], np.cumsum(np.log10(pr))])
dg = cl[lev].sum(axis=1)

rec = np.nonzero(h > np.concatenate([[-1], np.maximum.accumulate(h)[:-1]]))[0]
recd = rec[(dg[rec] > 962) & (dg[rec] < (95900 if N == 96000 else N))]
assert len(recd) == len(cert), (len(recd), len(cert))
# no active swap at all (written as gain 0 with '()') counts as a failure
act = {int(j): (int(c[8]) if c[9] != '()' else -10**9) for j, c in zip(recd, cert)}

e2 = np.zeros(lev.shape[1], np.int64); e2[1] = 1
resets, others = [], []
for a, b in zip(rec[:-1], rec[1:]):
    if b not in act:
        continue
    if np.array_equal(lev[b], lev[a] + e2):
        resets.append(b)
    else:
        others.append(b)
ra = np.array([act[j] for j in resets]); oa = np.array([act[j] for j in others])
print(f'records 962-{N} digits: {len(recd)}')
print(f'level-2 resets: {len(resets)}; active family fails at {int((ra < 0).sum())} ({(ra < 0).mean():.1%})')
print(f'other records: {len(others)}; active family fails at {int((oa < 0).sum())} ({(oa < 0).mean():.1%})')
for lo, hi in [(962, 5200), (5200, 9000), (9000, 15000), (15000, 22001), (22001, 30000), (30000, 40000), (40000, N)]:
    m = [(act[j] < 0) for j in resets if lo < dg[j] <= hi]
    if m:
        print(f'  resets {lo}-{hi}: {len(m)}, active fails {sum(m)} ({np.mean(m):.0%})')

# gap after the last squared prime at n'
gaps = np.array([pr[lev[j, 1]] - pr[lev[j, 1] - 1] for j in resets], float)
qs = np.array([pr[lev[j, 1] - 1] for j in resets], float)
fail = ra < 0
if 0 < fail.sum() < len(fail):
    rel = gaps / np.log(qs)
    # AUC: chance that a failing reset has a larger relative gap than a passing one
    f, p = rel[fail], rel[~fail]
    auc = (np.sum(f[:, None] > p[None, :]) + 0.5 * np.sum(f[:, None] == p[None, :])) / (len(f) * len(p))
    # permutation p-value (two-sided, 20,000 shuffles)
    rng = np.random.default_rng(1)
    obs = abs(auc - .5); cnt = 0
    for _ in range(20000):
        sh = rng.permutation(fail)
        f2, p2 = rel[sh], rel[~sh]
        a2 = (np.sum(f2[:, None] > p2[None, :]) + 0.5 * np.sum(f2[:, None] == p2[None, :])) / (len(f2) * len(p2))
        cnt += abs(a2 - .5) >= obs
    print(f'gap after the last squared prime / log q: median {np.median(f):.2f} at failing resets, {np.median(p):.2f} at passing; '
          f'AUC {auc:.2f}, permutation p = {cnt / 20000:.2f}')
