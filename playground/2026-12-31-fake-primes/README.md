# Fake primes: does HUN finiteness depend on the primes?

Owner: Mary. Started 2026-12-31. **Verdict: unclear, but informative** (below). The follow-up shows the late
bursts sit in a window every system has; the real primes fail the layer test there too, but make no HUN.

## Idea
Run the whole HCN and HUN search on made-up prime systems. If HUN stop early for every prime-like system, a proof
might need only crude counting. If some systems keep making HUN, whatever separates them from the real primes is
what a proof must use.

## Method
- `hun_any_primes.py <system> <digits> [seed] [bound factor]`: the exact stalk method of `avance_2027/GENERATE.md`
  and `avance_2027/small.py`, rewritten with logarithms in fixed point (scale 2^96), so that any increasing list of
  reals can serve as the primes. Every system keeps the real 2, 3, 5, 7, 11, 13. Results go to `results/`.
- Checks: on the real primes it reproduces the 107 HUN exactly (digits and h), and the stored HCN counts
  (26,498 below 10^1000 and 98,735 below 10^3000, not counting 1). A wider frontier bound (factor 2.5 instead
  of 1.6) gives identical results (random, gaps10, logpoisson). No rival search hit its node cap.
- `summary.py [band]` prints every run with its HUN per band of digits.

## Systems
| name | primes after 13 |
| --- | --- |
| real | the real primes |
| smooth | every gap exactly about ln t (perfectly regular) |
| random | gaps exponential with mean ln t (Cramér) |
| cramer | odd integers m kept with probability 2/ln m (gaps at least 2, like real primes) |
| jitter | gaps ln t times a uniform factor in [0.5, 1.5] |
| dense, sparse | random, with mean gap ln t / 2 or 2 ln t |
| gaps07, gaps10 | real primes with no prime in [X, X + X^0.7] or [X, 1.1X], X = 100, 200, 400, ... |
| holes2x | real primes with no prime in [X, 2X), X = 100, 400, 1600, ... (breaks Bertrand) |
| pow50, pow25 | random with π(t) ≈ t^0.5 or t^0.25 |
| logsq, log100, logpoisson | random with π(t) ≈ 10 (ln t)^2, 100 ln t or 10 ln t |

## Results
To 10,000 digits:
| system | seeds | HUN | last HUN (digits) | HUN past 2,000 digits |
| --- | --- | --- | --- | --- |
| real | 1 | 107 | 961 | none |
| smooth | 1 | 107 | 899 | none |
| gaps10 | 1 | 111 | 823 | none |
| jitter | 6 | 87-115 | 313-1,016 | none |
| cramer | 12 | 83-135 | 275-1,092 | seed 8: 10 HUN at about 5,061 |
| random | 9 | 86-132 | 352-1,092 | seed 1: 7 HUN at about 4,738 |
| dense | 1 | 97 | 5,985 | 2 HUN at about 5,985 |
| sparse | 1 (seed 2) | 135 | 2,187 | 21 HUN at about 2,187 |
| holes2x | 1 | 108 | 7,589 | 15 HUN at about 7,589 (and 6 at 1,954) |

To 1,500 or 3,000 digits (sparser systems are slow):
| system | digits | HUN | last HUN | primes in use at the limit |
| --- | --- | --- | --- | --- |
| pow50 | 1,500 | 132 | 718 | 357 |
| pow25 | 1,500 | 395 | 1,495 | 209 |
| logsq | 1,500 | 175 | 1,492 | 591 |
| log100 | 1,500 | 265 | 1,450 | 610 |
| logpoisson | 3,000 | 541 and 473 (2 seeds) | 2,977 and 2,998 | about 350 |

## What it says
1. **About a hundred HUN is typical.** Every system with the real density, regular or random, has 83 to 135 HUN,
   nearly all below about 1,000 digits. The real primes' 107 is not special.
2. **Too few primes keeps HUN coming.** Systems with far fewer primes (π(t) ≈ t^0.25 or a power of ln t) still make
   HUN steadily at 1,500 to 3,000 digits, while π(t) ≈ t^0.5 stops at 718. Not decisive: at these sizes the sparse
   systems use only 200 to 600 primes, while the real HUN stop at 323 primes.
3. **Late HUN come in bursts.** A burst is a run of HUN a few digits apart. In the random systems each step adds the
   next prime (about 4 digits per step at 5,000 digits), like the real primes' last run ending at 961 digits.
4. **Late bursts come from a window that every system has** (revised after the follow-up below). They appear in
   random systems (about 1 seed in 10 by 10,000 digits) and with big holes (holes2x), not in the regular ones. But
   the random bursts sit at about 4,700 to 5,200 digits, where the real primes also fail the layer test, with no
   HUN. Random primes count as well as RH predicts and have small gaps, so RH-strength counting plus small gaps
   does not by itself stop late HUN.
5. **Holes explain the holes2x bursts, not the random ones.** At 1,954 digits the largest prime (6,397) sits at the
   edge of the hole [6,400, 12,800), so level 1 can't grow (the 6 HUN share the same 551 primes), and the level-2
   frontier x^0.585 ≈ 168 is inside [100, 200). At 7,589 digits level 1 has just crossed [25,600, 51,200) and the
   level-2 frontier (569) is inside [400, 800). This fits Lemma B, whose pinning needs no long gaps near the level
   frontiers: breaking that brings HUN back. In the random bursts (random 1, cramer 8, dense 1) the gaps near
   x^θ_k, levels 1 to 5, look ordinary (at most about 3 ln y). They sit in the window of the follow-up below.

## Follow-up: the layer test on every HCN
`layer_margin.py <system> <digits> [seed]` lists every HCN below 10^digits and, for each n below 10^(2·digits/3)
with r primes, finds d, the smallest offset with T(r − d) < n. It compares the misses the test needs,
N(r) − N(r − d), with the actual ones, N(r) − h(n). The test excludes n exactly when miss ≥ need, so a HUN always
fails it. The **union margin** is miss / need. `margin_summary.py` prints the margins by band. It ran on ten systems
to 12,000 digits, analysing to 8,000. Checks: all 106 HUN above 1 fail the test, and the script's own rival search
finds the same HUN as the main runs. Per support, the smallest margins and the counts are in
`results/margin_by_support_12000.json`; the raw per-HCN files (about 20 MB each) are not committed, since
`layer_margin.py` regenerates each in about a minute.
1. **The test is nearly sharp.** In smooth, jitter 1, random 2 and cramer 1 it fails at 167 to 192 HCN, all at
   most 11 primes past the last HUN (it never fails past 319 primes). The real primes fail at 190 HCN up to 329
   primes (the last HUN has 322), then only in the window of point 2.
2. **Late failures come in windows set by the small primes, the same in every system of the real density.**
   Smallest union margin near 4,600 to 5,200 digits:

   | real | random 1 | cramer 8 | cramer 1 | smooth | random 2 | jitter 1 |
   | --- | --- | --- | --- | --- | --- | --- |
   | 0.62 | 0.04 | 0.53 | 6.9 | 4.9 | 13.0 | 13.8 |

   The real primes fail there at 9 h-records (1,330 to 1,349 primes, 4,861 to 4,893 digits), which the exact
   rival search defeats: no HUN, as the million-digit search also says. random 1 and cramer 8 make their late HUN
   there. In real, random 1, cramer 8 and sparse 2, every failure past 400 primes has the exponents
   2^20·3^12·5^8, or one step more in 2 or 3. The superior HCN of that size has 2^18·3^11·5^7, so these are HCN
   that run ahead in the small primes. Between 1,000 and 8,000 digits, outside this window, the union margin of
   these seven systems never falls below 1.38. dense 1 and holes2x fail in windows of their own (dense near
   1,870 and 6,000 digits, holes2x at its holes).
3. **Past the window, the real primes' margin grows:** the smallest per band rises from 6.8 at 5,500 digits to 38
   at 7,500. Hail's one-prime-power margins never go below 2.15 from 10,000 to 8,000,000 primes
   (`next_hun/night8/margins_8000000.txt`).
4. **The windows are not simple coincidences of the steps of 2, 3 and 5.** On Hail's certificates, the stalks with
   the lowest 0.1% of margins are no closer than average to a coincidence of the next exponent steps of 2, 3 and 5
   (median relative distance 1.0%, against 0.7% for all stalks). What they share is an exponent of 2 (often of 3)
   above the superior HCN's.

## Next
- Name what makes the window near 4,600 to 5,200 digits deep for real, random 1 and cramer 8 but shallow for smooth,
  jitter and random 2: which large primes decide it.
- Find the real primes' later windows (Hail's tightest stalks: 11,558 to 14,200 primes, margins 2.15 to 3.6) and
  see whether their depth shrinks in a way a proof could follow.
- Whether random systems make HUN forever (a steady rate of ladders) or only finitely often needs runs far past
  10,000 digits, which this code can't reach (memory grows with the number of HCN).
