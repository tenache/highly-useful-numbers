# A heuristic search for the next highly useful number (night of 28–29 Dec 2026)

## Setting
- *HCN*: highly composite numbers.
- h(n): the number of HCN dividing n.
- *HNN*: an n with h(n) > h(m) for every m < n.
- *HUN*: an HCN that is also an HNN.

The exact search (`data/run1`) settles every size up to 45,798 digits. It finds 107 HUN, and the last has 961 digits. The question of the night: is there a HUN beyond 45,798 digits, and where would it most likely be?

**Result: none found.** The closest record past 45,798 digits is at 65,839 digits, with swap gain 4,457 (a HUN needs < 0). Coverage is partial (below), so this isn't a proof of absence. But the data now explain *where* HUN occur, and a cheap score reproduces the expensive test. Together they say where to look next, and why the odds fall with size.

## Notation
- Levels: c_k(n) = #{primes p : v_p(n) ≥ k}. Since exponents are non-increasing along the primes, an HCN is fixed by its level vector, and m | n iff c_k(m) ≤ c_k(n) for every k (Lemma 1).
- q_k: the next prime at level k, p_{c_k+1}. A smaller HCN is *ahead of n at level k* iff it holds q_k^k.
- misses(n): the number of smaller HCN not dividing n. A HUN needs misses(n) < slack(n).

## The test: level swap (Lemma 3, `proof/level-swap.md`)
Drop the largest prime P of n, and raise the levels in a set S (k ≥ 2, each by multiplying by q_k), keeping the product below P. Then

    gain(S) = Σ_{∅≠T⊆S} E_T − L

- E_T counts the smaller HCN ahead of n exactly on the levels in T and nowhere else.
- L counts the HCN dividing n that use P (n included).

gain ≥ 0 for some S rules n out. On 290–5,200 digits, |S| ≤ 4 separates the HUN exactly.

## The probe (`probe.py`)
For a size D:
- it lists every HCN in a zone D(1 ± 0.0015) and in the exact stretch D(1 − f) .. D (f = 5%, sometimes 3%);
- further back, to D(1 − 0.6), it lists one superior-HCN step in r = 25 (or 40), each row weighted r;
- local records are HCN whose estimated h exceeds every earlier one in the listed stretch;
- the swap test runs on records and near-records.

Two numbers per record:
- **gain_exact** counts only rows of the exact part. E_T can only grow as more rows are counted, so gain_exact ≥ 0 is a *certain* rule-out (when no HCN using P lies in the sampled part).
- **gain_est** adds the sampled rows. Its error comes from per-step sampling variance (Σ r(r−1)·hits_step²).

**Validation**: the sampling, simulated on all 1,483 exact records of 300–5,200 digits.
- The certain test never closed a HUN. It left 11, 2 and 0 non-HUN open at f = 5%, 15% and 30%.
- The estimate wrongly closed 2 of the 12 HUN (866 and 961 digits), and its |error| ≤ 2 sd in 95% of records. So only the certain test decides; an open record is re-probed at f = 30%.
- An adversarial review before the run found a blocker: int16 levels overflow above about 168,000 digits. It also found a step counted twice, and records seeded from the first zone HCN. All were fixed (PLAN.md, *Changes in version 3*).

## Probes (25 sizes; none left a record open)
Best record per probe: best swap gain (gain/L in brackets), then the overlapping counts of smaller HCN ahead at the levels that block.

| digits | gain | blocking levels |
| --- | --- | --- |
| 7,202 | 17,104 (153) | 13: 9,702, 7: 7,525 |
| 10,512 | 6,971 (78) | 9, 3, 2 |
| 19,425 | 50,666 (286) | 5: 26,214, 23: 24,971 |
| 21,127 | 44,796 (316) | 23: 37,038, 3: 10,035 |
| **22,979** | **2,608 (14)** | 2: 3,343 |
| **23,537** | **1,698 (9)** | 2: 1,588, 10: 493 |
| **23,735** | **1,764 (9)** | 2: 1,172, 10: 703 |
| 25,500 | 7,126 (38) | 3, 5, 10, 15 |
| 28,209 (control) | 38,229 (313) | 24: 16,786, 4: 14,373 |
| 45,500 (check) | 119,994 (520) | 15: 83,960, 25: 36,821 |
| 48,650 | 43,212 (264) | 4: 37,403, 2: 15,599 |
| 50,700 | 80,054 (662) | 4: 73,351, 2: 25,756 |
| 51,400 | 25,996 (241) | 2: 48,440 |
| 52,518 | 15,984 (113) | 2: 34,898 |
| **53,579** | **12,027 (66)** | 2: 15,508, 3: 5,260 |
| 53,712 (score minimum) | 12,354 | |
| 64,291 | 44,859 (221) | 4: 35,198, 2: 19,367 |
| **65,801** | **4,457 (15)** | 2: 6,246, 7: 609 |
| 81,880 (control) | 165,975 (982) | 7: 148,452 |
| 104,265 | 88,762 (423) | 27: 41,048, 9: 32,310 |

All results are in `results/`. The full table is printed by `analyse.py`.

## Findings
**1. Near misses come in bursts.**
- The exact search's per-digit closeness (`digits.csv`, `closest_to_record`), minimised over 1.5% windows, grows like D^1.08.
- Its deep dips below that trend: ~280 (−4.5, in log units), ~920 (−5.8), ~4,900 (−4.2), ~23,000 (−2.8). Elsewhere it stays above about −1.4.
- Each dip is shallower than the last.

**2. A burst opens when records hold the record powers of 2 and 3.**
- Inside the 23,000 burst the best records hold 2^24, two more than the superior HCN (2^22). No smaller HCN holds 2^25, so the top levels contribute nothing.
- Just outside (19,425, 21,127, 28,209) most misses sit at levels 23–24: smaller HCN with one more factor 2.
- First appearances of new powers in any HCN (`twos.py`, from every step up to 5,200 and every 3rd step up to 56,000):

| power | first HCN holding it (digits) |
| --- | --- |
| 2^14 … 2^26 | 170, 265, 345, 761, 958, 1,611, 2,952, 4,812, 7,590, 10,381, 18,958, 27,202, about 67,978 |
| 3^9 … 3^16 | 233, 433, 1,161, 2,103, 4,616, 9,409, 22,915, 48,599 |

- The bursts sit right after *close pairs*: (233, 265), (958, 1,161), (4,616, 4,812), (18,958, 22,915).
- Lone new powers (345, 1,611, 2,952, 7,590, 27,202) give at most shallow dips.
- Up to 2^25, 2^m first appeared at 0.30–0.36 × the size where the superior HCN gets it (3^j at 0.35–0.39 ×). But 2^26 appears at about 67,978 = 0.46 ×, so this ratio doesn't predict reliably.

**3. Past 46,000, 2 and 3 don't line up.**
- 2^25 has been the top power of 2 since 27,202, and 2^26 first appears at about 67,978. 3^16 appears at 48,599.
- At 48,650 and 50,700 the records still hold 3^15. From 52,518 they hold 2^25 and 3^16, the top powers until 2^26 appears at about 67,978, and the top levels are quiet. What blocks then is level 2 (squares: 34,898 at 52,518; 15,508 at 53,579; 6,246 at 65,839) and level 4.

**4. A cheap score reproduces the probes (`fronts.py`, `ahead.py`).**
- For every HCN listed in every 3rd step, the score is S(n) = Σ_{k≥2} #{listed smaller HCN with c_k > c_k(n)} × stride. It is an upper bound on the misses at levels ≥ 2.
- Its minimum over a window tracks the exact dips (r = 0.37 on 5,300–45,700; the lowest decile has mean dip −1.28, against about 0 for the rest).
- It lies on top of the probes' best gains everywhere they overlap (`fig_score.png`): 23,000 burst about 1,050 (exact closest 608–841); 48,650 53,505 (probe misses 49,354); 52,518 38,145 (35,380).
- Past 46,000 its window minimum is about 19,000 or more up to 60,000, then dips to 6,984 at 65,801 (see the far scan).

**5. What didn't work.**
- *The map:* threshold timing smoothed by one kernel, `hunmap.py`. Its ranking correlates 0.52 with the exact dips, but its per-level counts were off by 100–1,000× at dense levels, and its best-scored pick (21,036) was ordinary.
- *A ridge regression* of the dips on prime-power timing: train r = 0.68 (< 12,000), test r = 0.00.

## Interpretation
A HUN needs a record that is, at once, at or near the running maximum on every level: no smaller HCN holds a prime power it lacks. The top levels (powers of 2 and 3) are the most crowded, so the condition is met only where new record powers of 2 and 3 have just appeared together. The thresholds of 2 and 3 drift apart (their ratio log 3 / log 2 is irrational), so such coincidences recur irregularly, roughly every factor 3–5 in size. Up to 23,000 each burst was shallower, as the lower levels (squares, 4th powers) carry ever more HCN. But the 65,839 record (gain/L 15, against 9 at 23,500) suggests the decline may level off, so the question stays open.

## Coverage and caveats
- Each probe covers ±0.15% around its size. Past 46,000 that is about 3% of the log-range 46,000–105,000.
- The score covers 5,300–60,000 (every 3rd step) and 60,000–140,000 (every 8th step, see below). Its resolution is about 0.1–0.6% in size, so a burst narrower than that could slip through.
- The score is an upper bound on the misses at levels ≥ 2. A HUN needs it far below L ~ 150–300 at these sizes. The lowest measured past 46,000 is the 65,801 probe: gain 4,457, misses about 7,133.
- The burst depths in gain/L: 930 (< 0, HUN), 4,861 (0.18), about 23,500 (9), 65,839 (15). The decline slows between the last two, so with probes this sparse a deeper point near 65,000–69,000, or a later burst, isn't ruled out.
- The map's correlation is in-sample below 5,200.

## Far scan, 60,000 to about 110,553 digits (every 8th step)
- **New record powers of 2 arrive quickly here:** 2^26 at about 67,978, 2^27 at about 80,490, 2^28 at about 87,235 (all first appearances in any listed HCN). 3^17 has not appeared by 110,553. So no close pair of new powers of 2 and 3 lies in this range.
- **One dip:** the score's window minimum falls to 6,984 at 65,801, 9,120 at 67,670 and 11,192 at 68,418, just before and at 2^26's first appearance. These are the lowest values past 46,000, but about 7× the 23,000 burst's (about 1,050). Past 72,000 the minimum stays above about 50,000.
- Probe at 65,801: **gain 4,457** (L 300, gain/L 14.9; exact part 4,457, certain), the record at 65,839.4 digits holding 2^25 and 3^16, both the top powers at that size (2^26 first appears only at about 67,978). Blocking levels: squares (6,246 ahead) and 7th powers (609). That is the closest record past 46,000 by a factor 2.7, and **in gain/L it is close to the 23,000 burst (9–14)**..

## Where to look next
0. Densely around 65,000–69,000: one probe (±0.15%) hit the score's minimum there. The score's stride-8 resolution there is coarse, so the dip's deepest point may not have been probed.
1. The next close pair of new powers of 2 and 3. Their first appearances can't be predicted reliably (the ratio failed at 2^26), so locate them by scanning (`twos.py`, or the level vectors `fronts.py` saves). Then score with `ahead.py` and probe only the minima.
2. The squares are the next blocker once 2 and 3 are aligned. A refinement would condition the score on the square front (c_2) as well.

## Files
Under `C:\nat\highly-useful-numbers\next_hun\`:
- `PLAN.md`, `journal.md` (every round: questions, answers, decisions);
- `probe.py`, `run.py`, `analyse.py`, `twos.py`, `fronts.py`, `ahead.py`, `figures.py`;
- `results/`, `fronts_all.npz`, `ahead_scores.npz`, `twos_*.npz`;
- `report/fig_*.png`.
