# Round 3, Team B: level-2 resets, and Theorems A and B written out

*2026-12-30, overnight. Everything below is exact: integer counts on exact level vectors. Scripts and data are in this folder.*

## Summary
1. **The gap link is dead.** 88 level-2 resets from 962 to 22,000 digits.
   - Gap (q′ − q)/ln q: median 0.72 at C3 failures, 0.95 at successes. AUC 0.51, Mann-Whitney p = 0.93.
   - Window prime count: also null (p = 0.80).
   - Team A's 1.13 vs 0.79 does not replicate.
2. **The mechanism is the lead.** lead_k(n) = max over earlier HCN of c_k(h) − c_k(n).
   - A swap at level k can only win HCN that lead n at level k. This is a one-line theorem (Lemma D below).
   - When n′ has no lead at levels 2–4, every active swap has gain −L < 0. That happened 6 times in 6, up to
     14,367 digits.
   - lead2 ≤ 0 gives a failure rate of 54% against 18% (Fisher p = 0.0012). As a predictor: AUC 0.24, p = 8.6·10⁻⁵.
   - So C3, as stated, is false at those 6 resets. The fix is to let S use any level (C3′): all 88 level-2 resets past
     962 digits are ruled out by a swap with one prime at each of ≤ 3 levels, minimum gain 199.
3. **Theorems A and B and Lemma T are proved below, with Lean statements.** The counting step stays open, but it is now
   measured on every pure step to 22,000 digits.
   - The loss identity holds exactly on 4,795 of 4,795 steps.
   - |E| ≤ 21 per step; E is nonempty in 249 steps.
   - L grows on 204 pure steps. On all 204, |A_S| ≥ ΔL (minimum margin 6, rising with size: 6, 18, 24, 26).
4. **New exact data.**
   - All 1,064,888 HCN to 22,002 digits, with exact h. That gives 5,588 records.
   - The repo tool's 23-column limit fails at level 24, at about 22,000 digits, as predicted. A widened copy works.
   - The repo `hcount` is O(n²) and timed out. A banded exact version, `hcount2`, took 569 s on 2 threads and matches
     the old count on all 363,962 shared rows.
5. **Certificate:** NP_PLACEHOLDER

## Part 1. Level-2 resets: what predicts a C3 failure

### Data
- `far\lev22000.npy`: 1,064,888 HCN to 22,002.1 digits, 28 level columns.
  - Made by `rust_b\target\release\hun.exe gen 22000 101032 … 2` in 121 s.
  - It agrees with `levels.npy` and `lev9000.npy` on every shared row. Levels 24–28 are zero there.
- `far\h22000.npy`: exact h, from `hun.exe hcount2` in 569 s on 2 threads.
  - Every row before f(j) = min_k (first row whose running max of c_k exceeds c_k(j)) divides row j, so only the band
    [f(j), j] is scanned.
  - It is equal to `h9000.npy` on the 363,962 rows they share.
- **Tool notes for the lead.**
  - The repo's `hun gen 22000` panics with "level 24 used" after 203 s.
  - The repo's `hun hcount` did not finish 1.06M rows in 840 s on 2 threads.
  - Both are fixed in my copy, `rust_b\src\main.rs`: `KL = 32`, 28 output columns, and the new `hcount2` command.
    The repo itself is unchanged.
- **Definitions.** Records are h-records. A level-2 reset is a pair of consecutive records with c(n′) = c(n) + e_2
  exactly; this is Team A's definition.
- **C3** = some active swap has gain ≥ 0 at n′.
  - Active swap: drop P; add a, b, c next-in-line primes at levels 2, 3, 4, with each ≤ 3, 1 ≤ a + b + c ≤ 4, and
    product < P.
  - It is the same family as my round-2 `active.py`, which reproduces Team A's 214 failures out of 1,216.
- Script: `gaptest.py`, then `gapstats.py` and `leadtab.py`.

### Counts
| digits | level-2 resets | C3 fails |
|---|---|---|
| 962–5,200 | 30 | 12 |
| 5,200–10,000 | 13 | 2 |
| 10,000–15,000 | 25 | 10 |
| 15,000–22,000 | 20 | 2 |
| **total** | **88** | **26 (30%)** |

### The gap and window hypotheses (killed)
| predictor | median at fail | median at ok | AUC (fail > ok) | Mann-Whitney p | band-stratified permutation p |
|---|---|---|---|---|---|
| g = (q′−q)/ln q | 0.72 | 0.95 | 0.51 | 0.93 | 0.93 |
| W(0.29) = #primes in (q, q(1+P^−0.29)] | 2.5 | 3 | 0.48 | 0.80 | 0.78 |
| W(0.45) | 0 | 0 | 0.59 | 0.09 | 0.14 |
| **lead2** | **0** | **2** | **0.24** | **8.6·10⁻⁵** | **1.5·10⁻⁴** |

GAP_962_5200

- **A tail hint.** g ≥ 2 gives 6 failures in 8, against 20 in 80 otherwise (Fisher p = 0.0074).
  - The threshold was picked after looking, out of 4 tried (Bonferroni about 0.03), from 8 cases.
  - Inside the lead2 ≤ 0 group, g does not separate failures (p = 0.46). Treat it as noise until more data says otherwise.

### The lead mechanism
**Lemma D (a box needs a lead).** If d ∈ Box(n, S), then d < n and c_k(d) = c_k(n) + 1 for some k ∈ S.
- *Proof.* d | m < n (Lean: `gain_divides_swapped_number`), and the box condition gives the level. ∎
- Hence: if no HCN below n leads n at a level of S, then Δ_S(n) = −|Loss(n)| ≤ −1, since n ∈ Loss(n).

| condition at n′ | C3 fails | otherwise | Fisher p |
|---|---|---|---|
| no lead at levels 2–4 | **6 / 6** (forced by Lemma D) | 20 / 82 | 0.0004 |
| lead2 ≤ 0 | 15 / 28 (54%) | 11 / 60 (18%) | 0.0012 |

- The 6 forced failures are at 3,768, 7,226 and 14,367 digits, among others. The gain is as low as −233 at 14,367.
- So C3 with levels 2–4 only cannot hold at every level-2 reset. It fails whenever the reset leaves n′ at the frontier
  of levels 2–4, and that keeps happening at large sizes.
- **11 failures have lead2 > 0** (lead 1 or 2). Most of them lie in 1,800–5,000 digits and at 14,014 and 14,161 digits.
  There the lead exists but is too small for its count to beat L.

### C3′: let the swap use any level (passes 88 of 88)
- One next-in-line prime at each of ≤ 3 levels, any levels ≥ 2, product < P (`resetfull.py`).
- It rules out **all 88** level-2 resets past 962 digits, with minimum gain 199 (at 4,976 digits).
- Below 962 digits it fails exactly at 291.4 and 917.1 digits. Both are HUN.
- Swaps that rescue the 26 C3 failures:
  - (2, 6, 19) at 1,812 digits;
  - (2, 8, 13) at 4,757 digits;
  - (5, 14, 23) at all ten failures in 14,014–14,672 digits;
  - (2, 5, 23) at 19,044 digits.
  - The top level used (19–23) is the power of 2: q = 2, so the swap doubles the power of 2.
- **Frontier records** are records with no lead at any level ≥ 2. By Lemma D, no level swap can rule them out.
  - Among the 5,588 records to 22,000 digits there are exactly 6. They are the HUN at 0.3, 0.6, 1.1, 1.4, 2.9 and
    3.7 digits.
  - Past 962 digits every record leads at ≥ 2 levels (median 5).
  - The lowest leading level is 2 for 93% of them (4,756 of 5,104), and never above 7.
- **Proposed replacement for C3** (for PLAN3): at every record past 10^961, some swap whose levels include a leading
  level has gain ≥ 0. "Has a lead at all" is a necessary condition. Research question: prove that every large HCN
  record leads at some level ≤ 7.

