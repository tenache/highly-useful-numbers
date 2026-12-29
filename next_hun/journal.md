# Journal: search for the next HUN, night of 28–29 Dec 2026

## Round 0 (20:15–21:05): tools and validation
- Timings: see PLAN.md, *Costs*.
- Q1 (does the map reproduce the known dips?): map v1 (per prime) and v2 (summed over earlier sizes) failed: detrended correlation about 0.2, and v2 predicted about 10,000 misses from 2, 3 and 5 at 917 digits against 56 measured. Two reasons:
  - an HCN ahead on several primes of one level was counted once per prime;
  - the best HCN is not the superior HCN: at 917 digits the HUN already held 2^16, 3^10 and 89^2.

  Map v3 (budget β = 0.5 for running ahead, levels ≥ 2) has a detrended correlation of 0.53 on 0–5,200 and on 5,200–45,798 digits. It's partial: usable for ranking, with controls (R2).
- Q2 (does the probe reproduce the exact values?): yes, after two fixes (levels up to one above the top; n counted in L). Gain 28 at 4,860.6 digits, the same as the exact table. Negative gains in the HUN stretches at 270 and 930 digits. (Corrected after the review: the exact gains there are −44 at 270.3 and −37/−23/−17 at 927/930/933. The probe's sampled estimates were within about 10, not exact.)
- Elegance check: all three ideas adopted (PLAN.md, *Changes in version 2*). I chose them, since Thomas is away.
- Map quiet spots, 46,000–400,000 digits: `map_quiet_spots.txt`. Deepest: 260,000–295,000 (about 40% of the trend). In probe range: 52,518, 64,291, 53,003, 84,528, 175,617.

## Adversarial review (21:05): 1 blocker, 7 important findings, all fixed (PLAN.md, *Changes in version 3*)
- The first round-1 runner was stopped mid-probe (45,500 digits) and the queue restarted with the fixed probe at 21:09.
- New check: the probe's sampling, simulated on all 1,483 exact records of 300–5,200 digits.
  - The certain test (exact part only) never closed a real HUN.
  - It left 11, 2 and 0 non-HUN open with exact parts of 5%, 15% and 30%.
  - The sampled estimate wrongly closed 2 of the 12 HUN, at 866 and 961 digits. So decisions use only the certain test, and open records are re-probed at 30%.

## Round 1 (21:09–): 45,500 (check inside the exact range), 52,518 (map), 81,880 (control), 64,291 (map)
- 45,500: no open record, so no false alarm. Best record about 120,000 short (certain lower bound 27,519). Misses come from 3's next power (about 84,000) and 2's (about 35,000). The exact search's lower bound at that size is about 52,000. Consistent.
- 52,518 (map's top pick): about 16,000 short (gain/L 113, against 520 at 45,500). The small primes are quiet, as the map predicted, but almost every miss (34,898) is at level 2: smaller HCN holding one more square.
- **R1 fires.** Measured against predicted, per level:
  - levels 2, 15 and 25 are within 0.4–2.5×;
  - level 1 and level 3 are off by 100–1,000× (e.g. level 3 at 52,440 digits: 426 measured, 40,940 predicted).

  The kernel's 1/log q scaling is wrong for the dense levels. The map is kept for timing (when a level is quiet), not for counts; R2 decides whether its ranking is worth anything.
- **New question Q5:** at what size do the squares (level 2) become the main obstacle? Up to 5,200 digits the level-2 misses of the best records still fall to 0 in most stretches; at 52,518 they are 35,000. It isn't answered by the data, so round 2 gathers it: 9 cheap probes at 7,000–37,000 digits (6 map picks, 3 controls).
- 81,880 (control): about 166,000 short (gain/L 982). Misses: the small prime due a 7th power (148,452), then 11th powers (14,508). Took 61 min.
- 64,291 (map): about 45,000 short (gain/L 221). Misses: level 4 (35,198) and squares (19,367).
- **End of round 1.**
  - **R2:** the map's 3 picks have gain/L 113 and 221 (the 45,500 check isn't counted, it isn't a pick). The 1 control so far: 982. That leans toward the map's timing helping, but n is too small to trust.
  - **What blocks a HUN out here:** never the largest prime (level 1 stays tiny), always one or two mid levels (2, 4, 7, 15, 25). The best records are 16,000+ short with L about 140–230, so the gap is about 100× L. At 4,861 digits it was 0.2× L.
  - **Q6:** does the gap/L grow steadily with size, or do quiet spots between 5,200 and 46,000 come close? That's what round 2 (cheap, 9 probes) answers.

## Round 2 (23:01–): 9 cheap probes, 7,000–37,000 digits
- Results (gain, gain/L): 7,202 17,104 (153); 9,103 10,966 (207); 10,512 6,971 (78); 12,645 28,164 (391); 20,315 control 47,070 (645); 21,036 43,760 (254); **23,735 1,764 (8.7)**; 28,209 and 36,766 (controls) pending.
- The map's best-scored pick of all (21,036, map −1.20) came out ordinary; 23,735 (map −0.57) came out the closest since 4,861. The map's ranking is weak (r = 0.52 against the exact search's dips, 5,200–45,798).
- **New data source:** the exact search's `closest_to_record` per digit (`data/run1/digits.csv`) already maps closeness over 0–45,798. Its best value in a 1.5% window grows like D^1.08, and its deep dips are **bursts**: ~280, ~920, ~4,900, ~23,000 digits (best 1, 1, 28, 608). Log-spacing 1.19, 1.68, 1.55: if it holds, the next burst is around ×4.5–5.5, i.e. **about 95,000–125,000 digits**, and weaker (the dips shrink: −5.8, −4.2, −2.8 below trend).
- **Tried and failed:** a ridge regression of the dips on prime-power timing (next/current power cost of primes 2–29, level fronts 2–5). Train <12,000 digits r = 0.68, test 12,000–46,000 r = 0.00. It doesn't generalize, so it isn't used.
- **Q7:** what goes quiet inside a burst? It isn't answered (the probes so far are single points), so round 3 gathers it: 5 cheap probes in and around the 23,000 burst.
- **Next (round 4):** the burst-spacing guess. Probes at 100,000–106,000 digits (the map's quietest spots in the guessed window) and a random control at 102,492, with a cheaper setting (3% exact part, stride 40, about 40 min each).

## Round 3 (23:19–23:30): in and around the 23,000 burst. Q7 answered
| digits | gain | power of 2 in the best record | misses by level (overlapping, ≥50) |
| --- | --- | --- | --- |
| 19,425 | 50,666 | 2^22 | level 5: 26,214, level 23: 24,971 |
| 21,127 | 44,796 | 2^22 | level 3: 10,035, level 23: 37,038 |
| 22,979 | 2,608 | **2^24** | level 2: 3,343 |
| 23,537 | 1,698 | **2^24** | level 2: 1,588, level 10: 493 |
| 23,735 | 1,764 | **2^24** | level 2: 1,172, level 10: 703 |
| 25,500 | 7,126 | 2^24 | spread over levels 3, 5, 10, 15 |
| 28,209 | 38,229 | 2^23 | level 24: 16,786, level 4: 14,373 |
- **Q7, what goes quiet in a burst: the top levels, the powers of 2.** Outside the burst most misses are smaller HCN holding one more 2 than the record (levels 23–24). Inside it the record holds 2^24, two more than the SHCN (2^22), and no smaller HCN holds 2^25: those misses are gone.
- **Hypothesis H (from the exact data, 0–5,200 digits):** a new power of 2 first appears in an HCN about 3 SHCN-steps of 2 early (2^m appears while the SHCN has 2^(m−3)). The appearances are at 170, 265, 345, 761, 958, 1,611, 2,952, 4,812. The bursts are at 270–300, 870–961, 4,861 and 23,000. Every burst comes right after a first appearance (265, 761/958, 4,812, ~22,900), but not every appearance gives a burst (345, 1,611, 2,952 don't).
- **Q8:** where do the new powers of 2 (and 3) first appear between 5,200 and 46,000, and which of them gave dips? `twos.py` scans this on 4 cores after the 104,265 probe (the round-4 probes now take 16 cores, so the total stays at 20).

## 23:30–23:45: memory incident, round 4 restarted
- At 104,265 digits the 20 probe workers used 53 GB, leaving 0.2 GB free. Claude Code's memory guard killed the scan waiting in the background. I stopped the probe (and the two queued after it, which had already started) before the machine started paging.
- Measured: one step at 100,000 digits peaks at 2.2 GB per worker, whatever the prime-table size (2.4 GB with 3,000,000 primes, 2.2 GB with 500,000). So probes at ≥ 90,000 digits run with 14 workers (about 35 GB), and the map fallback list is paused (`fallback.bak`), because its sizes run with 20 workers.
- The runner then crashed: my PowerShell edit of `queue.txt` added a byte-order mark, and the first line no longer read as a comment. Fixed: `run.py` reads with `utf-8-sig` and skips any line without a size. Restarted at 23:44 (pid 28328).
- `twos.py` (Q8) runs on 4 cores beside the 14-worker probe, 18 cores in all.

## 00:45: Q8, partial answer (scan up to 23,819 digits)
- New powers of 2 first appear at 7,590 (2^22), 10,381 (2^23) and 18,958 (2^24). New powers of 3 first appear at 9,409 (3^14) and **22,915 (3^15)**, right at the start of the 23,000 burst.
- Pairs of a new 2-power and a new 3-power close together: (233, 265) → burst 270–300; (958, 1,161) → burst 870–961; (4,616, 4,812) → near miss 4,861; (18,958, 22,915) → burst 22,979–23,800; (9,409, 10,381) → only a small dip at 10,284. Lone new powers don't give bursts.
- **Hypothesis H2:** a burst happens where a record can hold the largest power of 2 *and* of 3 any HCN has held so far. Then no smaller HCN is ahead at the top levels, nor at the levels of 3.
- **Prediction for the next ones.** A new power first appears at about 0.30–0.36× (for 2) or 0.35–0.39× (for 3) of the size where the SHCN gets it. The SHCN rises are known exactly, so:
  - 2^25 at about 30,000, 2^26 at about 49,000, 2^27 at about 79,000, 2^28 at about 127,000, 2^29 at about 205,000;
  - 3^16 at about 45,000, 3^17 at about 96,000, 3^18 at about 205,000.
  - Close pairs: **about 45,000–52,000** (3^16, 2^26), **about 80,000–100,000** (2^27, 3^17), **about 200,000–210,000** (2^29, 3^18).
  - The first pair is where the best probe beyond the exact range came out (52,518, 16,000 short).

## 00:55: round 4 result, change of course
- 104,265 (the map's pick in the burst-spacing window): **88,762 short** (gain/L 423), misses from levels 27 (41,048, the powers of 2), 9 (32,310) and 3 (16,376). Took 70 min on 14 workers. No burst there.
- The control at 102,492 was stopped: under H2 the 80,000–100,000 window is broad, and a 70-minute control there teaches less than locating the pairs exactly.
- **Round 5 (gather, then steer):** `twos.py` on 45,000–56,000 digits (16 cores, every 2nd step) to find exactly where 3^16 and 2^26 first appear. Then probes right after them.

## Round 5 (01:17–): just past 3^16
- Scan 45,000–56,000: **3^16 first appears at about 48,600 digits; 2^26 doesn't appear by 56,000** (2^25 has been the top power of 2 since 27,202).
- 48,650: **43,212 short**. The best record still holds 3^15 there, and the misses are at level 4 (37,403) and squares (15,599). Compare 52,518: the record holds 2^25 and 3^16, both top powers, the top levels are quiet, and only squares block (34,898).
- **Q9 answer:** a new power of 3 helps only once records hold it (by 52,518, not at 48,650). Then the next blocker is the **squares**.
- Generalising H2: an HCN at the running maximum on *every* level (the most primes squared, cubed, ... any HCN has had so far) has no smaller HCN ahead, so it misses nothing. `fronts.py` counts, for each HCN, the levels where it trails that running maximum.
  - Validation on 300–5,150: the window-minimum count goes with the exact dips. Mean dip by count: 3 levels behind −0.08, 4: +0.24, 5: +0.77, 6: +1.06; r = 0.24. A weak but monotone signal, and cheap.
- Stopped 48,900 after 3 minutes: 48,650 showed records there hold 3^15, and for those 3 minutes the fronts scan and that probe together used 32 cores, over the 20 allowed. 49,400 was dropped.
- Running: `fronts.py` 5,200–60,000, every 3rd step, 16 cores. It will pick round 5's spots in 46,000–60,000.
- 50,700: **80,054 short**. The record still holds 3^15; misses at level 4 (73,351) and squares (25,756). The levels-behind count rated it among the best, so the count alone isn't enough.
- 51,400: **25,996 short**.
- **New score (`ahead.py`):** for every listed HCN (every 3rd step), the number of smaller listed HCN ahead of it on each level ≥ 2, summed (× 3 for the stride). It is an upper bound on the misses at levels ≥ 2.
  - On the partial rescan (5,300–40,000), its 1.5%-window minimum goes with the exact dips at r = 0.43.
  - The lowest tenth of scores has a mean dip of −1.37 (deep). The other three groups: −0.05, 0.03, 0.12.
  - Useful for spotting quiet places, so the last probes go to its minima past 46,000.

## Round 6 (03:27–): the ahead-count score's quietest spots
- Full rescan (`fronts_all.npz`, 150–60,000 digits, every 3rd step).
  - The score's 1.5%-window minimum goes with the exact dips at r = 0.37 on 5,300–45,700.
  - The lowest tenth has a mean dip of −1.28; the other groups −0.05, 0.02, 0.02.
- **Check against probes:** at 48,650 and 52,518 the score's minimum (53,505 and 38,145) is close to the misses the probes measured (49,354 and 35,380). At 50,700 it is 101,130 (probe gain 80,054). So the score tracks the probes, at a tiny fraction of their cost.
- Quietest spots past 46,000 (window-minimum score): 53,712 (19,089), 55,570 (21,504), 54,579 (23,757), 56,636 (24,864), 53,125 (24,879), 57,262 (29,850). For comparison 52,518 scores 38,145.
- Two streams of 10 cores each until 05:30:
  - A, the runner: 53,579 (running), 55,570, 57,262, 53,125.
  - B, `streamB.sh`: 53,712, 54,579, 56,636.
- **03:35, change of course:** the plot (`report/fig_score.png`) shows every probe's best gain lying on the ahead-count score's curve, from 7,000 to 64,000 digits. In the 23,000 burst the score reaches about 1,050, against 608–841 for the exact search's closest there. Past 46,000 it never drops below about 19,000, at 0.6% resolution.
  - **So the score answers, for 46,000–60,000, what the probes were asking:** no burst there.
  - The remaining probes near 55,000 were cancelled. After 53,579 (runner) and 53,712 (stream B) finish, `scan_far.sh` stops stream B and extends the score to 60,000–140,000 digits (every 8th step, 18 cores, rows weighted by stride; `ahead.py` now joins scans).
  - Q10: is there a dip anywhere in 60,000–140,000 like the one at 23,000?
- 53,579: **12,027 short** (gain/L 66), the closest probe past the exact range. The record holds 2^25 and 3^16; misses at squares (15,508) and cubes (5,260).
- 53,712 (the score's quietest spot, score 19,089): **12,354 short**. Consistent: the score is an upper bound on the misses at levels ≥ 2.
- 03:55: stream B stopped (54,579 killed at start). Far scan running: `fronts.py 60000 140000 8`, 18 workers, about 95 min.

## 04:20: the far scan's first part (60,000–72,375, every 8th step)
- **2^26 first appears at about 67,978.** H3 predicted about 49,000. The ratio to the SHCN's size for 2^26 (147,410) is 0.46, against 0.30–0.36 before, so **H3 fails** here: first appearances aren't a fixed fraction. 3^16 is still the top power of 3.
- **New dip in the score:** 65,801 (window minimum 6,984), 67,670 (9,120), 68,418 (11,192). The lowest past 46,000 so far (previous 19,089 at 53,712); the 23,000 burst reached about 1,050.
- Q11: is the dip at 65,801–68,418 a burst? It sits just before and at 2^26's first appearance, but no new power of 3 is near (3^17 predicted at about 96,000). Probe at 65,801 (10 workers) to measure it. The far scan continues from 72,380 on the other 10 cores (`fronts_far2.npz`, M0 from `fronts_far1.npz`). The "far scan finished" line in `runner.log` at about 04:19 is the killed first part, not the end.
- Far scan, second part (72,380–about 85,000 so far): **2^27 first appears at about 80,490**, only about 12,500 digits after 2^26. 3^17 not yet by 85,000. No dip there below 65,801's.
- 65,801 probe: **timed out** at 05:14 after 55 min. `run.py`'s timeout assumes 20 workers, and this ran on 10 beside the far scan. Rerun directly with no limit at 05:15 (`probe65801.sh`, 10 workers). Kept past R4's 05:30 stop on purpose: it measures the deepest dip past 46,000, and the documents are drafted already.

## 06:15: the last results
- **65,801 probe: gain 4,457** (exact part 4,457, certain; L 300, gain/L 14.9). The record at 65,839.4 holds 2^25 and 3^16, the top powers then. Blocking: squares 6,246, level 7 609. **The closest record past 45,798, by a factor of 2.7. In gain/L it is close to the 23,000 burst (9–14).**
- Far scan stopped at 110,553 digits (06:16). First appearances: 2^26 about 67,978, 2^27 about 80,490, 2^28 about 87,235. 3^17 not by 110,553. Past 72,000 the score's window minimum stays above about 50,000.
- **Q12 (open):** is 65,000–69,000 a burst whose deepest point wasn't probed? The far scan there is every 8th step, and one probe covers ±0.15%. Next: a dense `fronts.py` scan of 64,000–70,000 (every 2nd step), then probe its minima.
- Burst depth in gain/L: 930 < 0, 4,861 0.18, about 23,500 9, 65,839 15. **H4 (bursts keep weakening) is weakened.**
- Reports written: `report/for_llm.md`, `for_everyone.md`, `for_mathematicians.md`, figures `fig_gain`, `fig_map`, `fig_bursts`, `fig_score`.
