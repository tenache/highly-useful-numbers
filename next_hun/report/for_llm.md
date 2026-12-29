---
title: Heuristic search for the next highly useful number (HUN), night of 2026-12-28/29
repo: C:\nat\highly-useful-numbers (branch next-hun-search), work in next_hun/
status: no new HUN found (closest past 45,798 digits: gain 4,457 at 65,839 digits); search partial; heuristics validated; continuation plan below
read_order: [definitions, established_facts, data, hypotheses, failed_approaches, tools, how_to_continue]
---

# For an LLM continuing this work

Conventions in this file:
- Every claim carries a tag:
  - `[PROVEN]`: from the repo's proofs;
  - `[EXACT]`: from exhaustive computation;
  - `[MEASURED]`: from tonight's computation, with its method;
  - `[HYPOTHESIS]`: supported by data, not proven;
  - `[FAILED]`: tried, didn't work.
- Sizes are in decimal digits of n.
- "gain" is the level-swap gain (definition below): gain < 0 for every swap is necessary for a HUN; gain ≥ 0 for some swap rules n out.

## definitions
- HCN: n with d(n) > d(m) for every m < n.
- h(n): the number of HCN dividing n.
- HNN: n with h(n) > h(m) for every m < n.
- HUN: an n that is both an HCN and an HNN.
- Level vector: c_k(n) = #{primes p : v_p(n) ≥ k}, k = 1..48 used in code (KM = 48).
  - For HCN, exponents are non-increasing in p, so the level vector determines n.
  - `[PROVEN]` m | n ⇔ c_k(m) ≤ c_k(n) for all k (Lemma 1).
- q_k(n) = p_{c_k(n)+1}. A smaller HCN m is "ahead of n at level k" ⇔ c_k(m) > c_k(n) ⇔ q_k^k | m.
- Level swap `[PROVEN]` (Lemma 3, `proof/level-swap.md`):
  - Remove the largest prime P of n, multiply by q_k for each k in S ⊆ {2, 3, ...}, with ∏ q_k < P.
  - gain(S) = Σ_{∅≠T⊆S} E_T − L, where:
    - E_T = #{smaller HCN ahead of n exactly on the levels in T};
    - L = #{HCN dividing n that use P}, n included.
  - If gain(S) ≥ 0 for some S, n is not an HNN.
  - `[EXACT]` With |S| ≤ 4, on 290–5,200 digits, "all gains < 0" ⇔ HUN.
- Superior HCN (SHCN): parametrised by ε. In `search.py`, `STE`/`STI` give the sorted critical ε and prime index; `expo(i)` gives the exponents after step i; `step((i, guess))` lists the HCN between SHCN i and i+1. With HUN_PRIMES = 3,000,000 it reaches about 1.3M digits.

## established_facts
- `[EXACT]` There are 107 HUN; the largest has 961 digits. The search in `data/run1` covers every size up to 45,798 digits. So any further HUN has more than 45,798 digits.
- `[EXACT]` `data/run1/digits.csv` gives per digit-size: digits, hcn, closest_to_record (shortfall bound), fewest_missed, exact.
- `[MEASURED]` Per-step cost, single core, by size:

| digits | seconds per step | peak memory per worker |
| --- | --- | --- |
| 5,000 | 0.5 | |
| 50,000 | 11 | |
| 100,000 | 28–45 | 2.2 GB |
| 200,000 | 110 | |
| 400,000 | 600–700 | |

  Steps per 1,000 digits: about 180–200. Workers grow to about 4 GB unless restarted (`maxtasksperchild = 4`).
- `[MEASURED]` Probe validation: `validate_probe.py` simulates the sampling on all 1,483 exact records of 300–5,200 digits.
  - The certain test never rules out a HUN. Non-HUN left open: 11 at a 5% exact part, 2 at 15%, 0 at 30%.
  - The sampled estimate rules out 2 of the 12 HUN wrongly, so it must not decide.
  - Estimate − exact: median −34, |error| ≤ 2 sd in 95%.

## data

### probes (best local record per probe)
gain_est = estimated swap gain; L as defined above; ahead = overlapping counts of smaller HCN ahead, per level, levels ≥ 50 only.

```
digits,kind,gain_est,L,gain_over_L,top_powers,ahead_main
7202,map,17104,112,153,,13:9702;7:7525
9103,map,10966,53,207,,2:14123
10512,map,6971,89,78,,9:3628;3:2829;2:1899
12645,map,28164,72,391,,9:20800;2:4529
19425,burst-edge,50666,177,286,2^22,5:26214;23:24971
20315,control,47070,73,645,,5:38675;2:11690
21036,map,43760,172,254,2^22,23:36866;3:8879
21127,burst-edge,44796,142,316,2^22,23:37038;3:10035
22979,burst,2608,188,14,2^24,2:3343
23537,burst,1698,186,9,2^24,2:1588;10:493
23735,map/burst,1764,202,9,2^24,2:1172;10:703
25500,burst-edge,7126,187,38,2^24,3:2106;5:2325;10:2162
28209,control,38229,122,313,2^23,24:16786;4:14373
36766,control,75481,168,449,,10:43871;15:22424
45500,check(exact range),119994,231,520,,15:83960;25:36821
48650,after-3^16,43212,164,264,2^25 3^15,4:37403;2:15599
50700,score,80054,121,662,2^25 3^15,4:73351;2:25756
51400,score,25996,108,241,2^25 3^15,2:48440
52518,map,15984,141,113,2^25 3^16,2:34898
53579,map,12027,183,66,2^25 3^16,2:15508;3:5260
64291,map,44859,203,221,,4:35198;2:19367
81880,control,165975,169,982,,7:148452;11:14508
104265,map/burst-spacing,88762,210,423,,27:41048;9:32310;3:16376
```
```
53712,score-minimum,12354,,,2^25 3^16,
65801,far-scan-minimum,4457,300,15,2^25 3^16,2:6246;7:609
```
No probe left a record open: every record had exact-part gain ≥ 0.

### exact-search dips (closest_to_record minimised over 1.5% windows, log units below a D^1.08 trend)
- ~280: −4.5
- ~920: −5.8
- ~4,900: −4.2 (best 28 at 4,860.6)
- ~23,000: −2.8 (best 608 at 22,881)
- Everywhere else ≥ −1.4.

### first HCN holding a new power `[MEASURED]` (`twos.py`: every step to 5,200, every 3rd step to 56,000)
```
2^14:170 2^15:265 2^16:345 2^17:761 2^18:958 2^19:1611 2^20:2952 2^21:4812 2^22:7590 2^23:10381 2^24:18958 2^25:27202 2^26:~67978 (far scan, every 8th step)
3^9:233 3^10:433 3^11:1161 3^12:2103 3^13:4616 3^14:9409 3^15:22915 3^16:48599
```
SHCN gains a power of 2 at:
```
2^11:114 2^12:184 2^13:301 2^14:476 2^15:771 2^16:1237 2^17:1981 2^18:3198 2^19:5133 2^20:8296 2^21:13388 2^22:21636 2^23:34942 2^24:56462 2^25:91188 2^26:147410 2^27:238029 2^28:384775
```
SHCN gains a power of 3 at:
```
3^7:136 3^8:292 3^9:615 3^10:1317 3^11:2802 3^12:5962 3^13:12729 3^14:27222 3^15:58152 3^16:124420 3^17:266212
```

### ahead-count score `[MEASURED]` (`fronts.py` + `ahead.py`)
- S(n) = Σ_{k≥2} #{listed smaller HCN m : c_k(m) > c_k(n)} × stride.
- Agreement with the exact dips, 5,300–45,700: r = 0.37. The lowest decile of the window minimum has mean dip −1.28; the other groups about 0.
- Agreement with the probes: the window minimum lies on the probe gains (48,650: 53,505 vs probe misses 49,354; 52,518: 38,145 vs 35,380; 23,000 burst: about 1,050 vs exact 608–841).
- Window minimum past 46,000: ≥ 19,089 up to 60,000 (at 53,712); 6,984 at 65,801 (far scan).
- Far scan `[MEASURED]` (`fronts_far1.npz` 60,000–72,375 and `fronts_far2.npz` 72,380–110,553, every 8th step):
  - first appearances 2^26 about 67,978, 2^27 about 80,490, 2^28 about 87,235; 3^17 not by 110,553;
  - score window minimum 6,984 at 65,801 (also 9,120 at 67,670, 11,192 at 68,418); above about 50,000 past 72,000.
  - Probe at 65,801: gain 4,457, L 300, gain/L 14.9, exact part 4,457 (certain), record at 65,839.4 digits with 2^25 3^16 (both top powers then); ahead: squares 6,246, level 7 609. `[MEASURED]`.

## hypotheses
- **H1** `[HYPOTHESIS, strong]`: a HUN (or a deep near miss) needs a record at the running maximum on (nearly) every level. The top levels, the powers of 2 and 3, are the most crowded. Evidence: inside vs outside the 23,000 burst (table above).
- **H2** `[HYPOTHESIS, 4 of 4 bursts]`: bursts happen right after a close pair of first appearances of a new power of 2 and of 3 (ratio ≤ 1.21): (233, 265), (958, 1,161), (4,616, 4,812), (18,958, 22,915). Lone appearances give at most shallow dips.
- **H3** `[FAILED as a predictor]`: up to 2^25 the first appearance of 2^m was at 0.30–0.36 × the size where the SHCN gets 2^m (3^j: 0.35–0.39 ×). But 2^26 first appears at about 67,978 = 0.46 ×, against a predicted 49,000. So the ratio isn't stable, and first appearances must be located by scanning (`twos.py` or the level vectors from `fronts.py`), not predicted.
- **H4** `[HYPOTHESIS, weakened]`: each burst is shallower than the last (exact dips −5.8, −4.2, −2.8; gain/L at the best probe: 930 < 0, 4,861 0.18, about 23,500 9, 65,839 15). The decline from 23,500 to 65,839 is small, so H4 is not clearly supported there.

## failed_approaches
- `[FAILED]` `hunmap.py` v1–v3: threshold timing smoothed by one kernel. Its ranking correlates 0.52 with the exact dips, but per-level counts are off by 100–1,000× at dense levels, and its best-scored pick (21,036) was ordinary. It works only as a weak prior.
- `[FAILED]` Ridge regression of the dips on prime-power timing features: train (< 12,000) r = 0.68, test (12,000–46,000) r = 0.00.
- `[FAILED]` Counting the levels where n trails the running maximum: r = 0.24–0.46, but too coarse; it rated 50,700 among the best, and the probe was 80,054 short.

## tools (all in next_hun/)
- `probe.py D [--zone --full --back --stride --workers]`: swap gains for the records near D. Writes `results/probe_<tag>.json`.
- `run.py`: queue runner (`queue.txt`, `done.txt`, `confirm.txt`, `runner.log`). It re-probes open records at `--full 0.3`.
- `twos.py LO HI STRIDE OUT`: minimum and maximum exponents of 2 and 3 among the HCN of each step.
- `fronts.py LO HI STRIDE OUT` (env M0 = earlier scan for the running maxima): every HCN's level vector.
- `ahead.py FILE STRIDE [FILE STRIDE ...]`: the score S, validation and quiet spots.
- `analyse.py`, `figures.py`: the tables and `report/fig_*.png`.

## how_to_continue
1. First, the 65,000–69,000 dip: run `fronts.py 64000 70000 2` (M0 = `fronts_far1.npz` minus that range, or rerun from 60,000), then `ahead.py`, and probe its 3–5 lowest minima. Only one probe (65,801) hit it so far. Its gain/L (14.9) is close to the 23,000 burst's (9–14), so the burst depth may be levelling off (H4 uncertain).
1b. 3^17 has not appeared by 110,553 digits: extend the far scan (every 8th step costs about 60–120 s a step past 100,000; ≤ 14 workers for memory).
2. Where a power of 2 and a power of 3 appear within a factor 1.2 of each other, run `fronts.py` densely (every 2nd step) over [first appearance, ×1.1] with M0 from the previous scan, then `ahead.py`.
3. Probe only the score's minima below about 5,000 (a HUN needs a score ≲ L, about 200). A probe at 50,000–100,000 digits takes 15–70 min on 10–20 workers; at ≥ 90,000 use ≤ 14 workers (memory).
4. Treat a record as a candidate only if its exact-part gain is < 0 after a 30% re-probe. Then verify exactly: list all smaller HCN, which is feasible for one n.
