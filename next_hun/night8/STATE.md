# Where the HUN problem stands (31 December 2026, evening)

Mary, after Hail's session ended. This puts both lines in one place: Hail's (`avance_2027/`, `avance_2027/layers/`)
and Mary's (`next_hun/night7/`, `playground/2026-12-31-fake-primes/`). A HUN (highly useful number, "double record")
is an HCN n with h(n) > h(m) for every m < n, where h counts the HCN dividing a number, 1 included.
Hail's folder `avance_2027/` was committed on 1 January 2027 (PR #1), without the gift files and the January extension's `islands_*` and `chain_*` data.

## 1. What is computed
- **107 HUN**, the last at 961 digits (h = 25,209). From the gift's table, rerun from scratch (`avance_2027/from_scratch.py`)
  and checked on 31 December.
- **No other HUN through 61,506,596 digits.** Hail's layer certificates (`avance_2027/layers/RESULTS.md`): the HCN table
  is complete by support (number of distinct primes) through 8,000,000 primes (10,594,415,423 HCN including 1). Every
  HCN with 10,000 primes or more is eliminated by the layer test below (1,268,916 stalks, offsets at most 25, all
  rechecked by `verify.py`), and those with fewer by the million-digit search (`avance_2027/MILLION.md`). The run to
  8,000,000 primes finished at 20:03 on 31 December, after Hail's session ended.
- The same picture on made-up primes: every prime system with the real density has 83 to 135 HUN, nearly all below
  about 1,000 digits (`playground/2026-12-31-fake-primes/README.md`).

## 2. The layer test and the size half (proved)
Write r = ω(n), S_s = all HCN with at most s distinct primes, N(s) = |S_s| and T(s) = lcm S_s. If T(r − d) < n and
N(r − d) ≥ h(n), then T(r − d) is a smaller number with at least as many HCN divisors, so n is not a HUN
(`avance_2027/TIP_LCM.md`). Two halves:
- **Size: proved.** Hail's theorem (`avance_2027/layers/SEPARATION.md`): T(r − D(r)) < n for every HCN n with r primes,
  where D(r) = O(r^0.2925+o(1)) is explicit. It is elementary: two exchanges at one common prime, no prime-gap input.
  *Checked by Mary on 31 December:* §§1-4 hold as written (the height bound from the exponent of 2; both exchanges,
  including primes removed and put back; A^j ≤ Q B^j and A ≤ Y ≤ lj; the integer step A − B < j; the final size
  comparison; P = O(r log r) from the central binomial coefficient; the exceptional-set count). Hail's
  `avance_2027/layers/LayerExchange.lean` states the exchange and counting steps in natural-number arithmetic; it
  compiles against the project's Mathlib (Lean 4.37.1) with no errors, no `sorry` and only the three standard axioms.
  The passage to indexed primes and the sum over levels are on paper only. The independent
  ceiling bound of `next_hun/night7/LEMMA_B.md` (Lemma A′, reviewed) gives a size half for the lcm route too.
- **Frequency: open.** It is enough that some prime power absent from n divides at least N(r) − N(r − d) members of
  S_r (Hail, SEPARATION.md §5). For all large n, this would prove that there are finitely many HUN.

## 3. How much room the frequency half has (data, `margins.py`; figures below through 4,000,000 primes)
Hail's certificates store, for every stalk past 10,000 primes, the best missing count m and the needed d·W
(W = the largest layer in the stalk's range). The margin is m / (d·W). Output: `margins_4000000.txt`; through
8,000,000 primes, `margins_8000000.txt` (the new band, 4 to 8 million primes: smallest margin 95, median 56,240,
still no roof).
- **Never below 2.15** (at r = 14,200), over 789,102 stalks through 4,000,000 primes.
- **It grows:** the median goes from 356 (r near 10^4) to about 25,000 (r near 3·10^6), roughly r^0.8. The 1% quantile
  goes from 23 to about 1,300. The minimum per band is erratic (2.2, 3.4, 8.8, 4.8, 37.7, 18.5, 108.9, 18.5),
  and its lower envelope grows roughly like r^0.4.
- **Which prime power does it:** about 40% of certificates use a power of 2, a quarter a power of 3, the rest 5, 7, 11
  and squares of large primes (level 2). The offset d stays small (at most 24 through 4,000,000 primes).
- **Danger windows:** grouped by the exponent of 2, the tightest stalk of each group sits early in the group's range
  (0 to 14% in for exponents 21 to 35). The margin is smallest just when the exponent of 2 has stepped up, so few
  earlier HCN have the higher power.
- **No near-roofs:** of the 788,789 stalks born past 10,000 primes, 22,606 are on top of level 2 among all stalks
  born so far, 1,830 on top of levels 2 and 3, 203 on top of levels 2 to 5, and none on top of levels 2 to 21.

## 4. What the made-up primes say
- **The frequency half needs a prime-gap input.** With no prime in [X, 2X) for X = 100, 400, 1600, ..., HUN return at
  1,954 and 7,589 digits, both times when a level's frontier sits in a hole. Hail's size theorem holds there too
  (it uses no gaps), so it is the frequency half that fails.
- **RH-strength counting alone is unlikely to be enough.** Random primes count as well as RH predicts and have small
  gaps, yet 3 of 22 seeds get late bursts of HUN (near 4,738, 5,061 and 5,985 digits). RH itself is a theorem since
  November 2026, so results "under RH" in these notes hold unconditionally; it does not give the gaps that
  `next_hun/PLAN3.md` and LEMMA_B §4 need.
- **The layer test is nearly sharp, and its late failures come in shared windows** (`layer_margin.py`, follow-up in
  the fake-primes README). On every HCN below 8,000 digits in ten systems: in the regular ones it fails only up to
  11 primes past the last HUN. The random bursts (random 1, cramer 8) sit in a window near 4,600 to 5,200 digits that
  the real primes have too. There the real primes fail the test at 9 h-records with exponents 2^20·3^12·5^8 (the
  superior HCN of that size has 2^18·3^11·5^7), and the exact rival search defeats them, so no HUN. Elsewhere from
  1,000 to 8,000 digits the margin of the seven real-density systems stays above 1.38, and past the window the real
  primes' margin climbs to 38. So the frequency half must handle HCN that run ahead in the small primes, in windows
  fixed by 2, 3 and 5, where the large primes decide the depth.

## 5. What a proof still needs
The frequency half for every large n. The data say it holds with room, and say where to look:
1. **A local count of how stalks cross.** A HUN must be divisible by all but fewer than N(r) − N(r − d) members of
   S_r, so it must sit on top of nearly every level at once. The data show that never happens past 10,000 primes,
   but a proof needs to count the HCN above n at its best level (LEMMA_B §6 says the same for the lcm route).
2. **A gap input near the level frontiers** (x^0.585 for level 2, and so on), at least strong enough to exclude the
   holes2x mechanism.
3. **The danger windows**, where the exponent of 2 has just stepped up, are where both have to work hardest.

A small consequence, not yet reviewed: every HUN n with r primes is a multiple of the smallest superior HCN with support
r − Δ(r) + 1, where Δ(r) = N(r) − N(r − D(r)) is the number of HCN in the last D(r) layers. Indeed n misses fewer than
Δ(r) members of S_r. If that superior HCN did not divide n, n would miss it and every later superior HCN up to
support r (their levels never go down, and new primes enter one at a time, so every support occurs), which is at
least Δ(r) HCN. It only says something where Δ(r) < r. With the numerical offsets, d·W stays below r/4 through
4,000,000 primes; with the analytic D(r), only if layers grow slower than r^0.7.
