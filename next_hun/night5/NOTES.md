# Night 5: toward a proof of the pure step (started 2026-12-30)

Goal: prove Team B's open counting step, |E(n')| ≤ |A_S(n)| + |F(n)| (plan3/teamB_round3.md, Theorem A).

## 1. Reduction (from (A3))
|Loss(n')| − |E| = |Loss(n)| − |F|, so the step is the same as **ΔL := |Loss(n')| − |Loss(n)| ≤ |A_S(n)|**:
the HCN dividing n' that use P', minus those dividing n that use P, are at most the HCN with largest prime P
that lead n by exactly one at levels of S (and nowhere more).
- Profile view: for a profile u = (c_2, c_3, ...) ≤ c(n), R(u) = {r : (r, u) is HCN}. E = profiles that start
  at r+1, F = profiles that end at r, ΔL = starts − ends.
- Levels are a partition (c_1 ≥ c_2 ≥ ...), divisibility is diagram containment (Lemma 1). Loss(n) = HCN
  diagrams inside n's with first row r; the step adds one cell to row 1.

## 2. Data, 962–30,000 digits (`e_elements.py`, `step_stats.py`, `positions.py`, `dropped.py`)
- 6,276 pure steps; E nonempty on 379 (964 elements); ΔL > 0 on 330, max ΔL 21.
- ΔL ≤ A_S (estep's best S) on all 126 steps covered (22,001–30,000); ΔL ≤ A_all (every level allowed) on all
  330, with huge slack overall (A_all 24,714 elements against 895 E elements on those 330 steps), min 6.
  So the work is in the admissibility limit (≤ 3 levels, boundary primes' product < P).
- E elements sit before n (323) or between n and n' (572); F elements before n (44). A_all: 21,683 before n,
  3,031 between.
- E elements look like d = n·P'/X with X a product of boundary primes, mostly the top levels (powers of 2).
- Dead ends (tested): ΔL ≤ #HCN between n and n' with largest prime P fails on 58 of 330 steps; "paid by the
  A-type HCN since P' was last used" fails on 292 of 330. Lemma T's necessary condition (P' used by some HCN
  below n) holds always, but on 6,263 of 6,276 steps, so it explains nothing.

## 3. Same day, second round (`general.py`, `show_step.py`, `inject1.py`, `shift2.py`, `fits.py`)
- **The record property is not needed.** On every pair of HCN n, n·P' from 962 to 6,000 digits (1,367 record
  pairs, 195,622 other pairs), ΔL ≤ best admissible A_S. Min slack 6 (records), 16 (others).
- **F is not needed either: |E| ≤ |A_S| on every pair** (min slack 6 and 15). Cleaner target: an injection
  E → A_S.
- Three pairings tried, none is it:
  - d/P' + e_k (next in line at level k): pairs 6 of 964 E elements.
  - "Swap P' for 2s" (same other drops, s extra 2s): s = t pairs 541 of 4,284, greedy 848; fully pairs 254 of
    1,949 steps. It is exactly right on simple cases (1,305.5 digits: E {7,16} ↔ A {7,17+}, ...).
  - "Fits under a payer" (g = d/P' divides some A_S element, maximum matching): all of E matched on 1,550 of
    1,949 steps; 537 E elements have no A_S element above them at all.
- Picture that may lead somewhere (theory/play): levels are separable. log n = Σ_k Θ(c_k) (Θ(c) = log of the
  product of the first c primes) and log τ = Σ_k c_k·log(1 + 1/k). HCN are the record points of
  M(x) = max{log τ : log n ≤ x}. Write s(w) = log τ(w) − M(log w −) (HCN iff s > 0). Then for a profile u,
  s(r+1, u) − s(r, u) = log 2 − [M(x + log P') − M(x)], x = log of (r, u). So **E elements need the record curve
  to grow by less than log 2 across one P' window, F elements need it to grow by more.** ΔL measures how the
  record curve wobbles around its average slope (log 2 per log P near n). This suggests a proof through the
  regularity of M (Ramanujan/Nicolas) rather than a pairing.

## 4. Record-curve round (`curve.py`, `costs.py`; sizes from night4's estep files)
- At every E element (4,284, 962–6,000 digits) the record curve grows by less than log 2 across one P' window,
  but only just: G(x) ≥ −0.020 (log units; log 2 = 0.69), so short of doubling by under 3%. g = d/P' sits at
  most 0.016 below the curve. A window holds 92–200 HCN. x = log g lies 0.07 to 2.25 P'-windows below log n.
- Sizes by band (records, 22,001–96,000 digits): E nonempty on 2–8% of steps, mean |E| 2–5, max |E| 8, 24, 36,
  8, 10, 17, 8, 5 per 10,000-digit band; min A_S where E > 0: 16, 29, 55, 26, 31, 52, 72, 106. E does not grow;
  A_S does, slowly. Worst burst: 36 at 43,445 digits (A_S 59).
- **What a burst is** (43,445 digits, `show_step.py 50000 43445.0074`): 31 of the 36 E elements are HCN *before*
  n that use P' and have 2–3 fewer squares (2:−2, 2:−3). The sequence had P' in, then traded it for squares
  (n has c_2 two or three higher); the HCN of the "P' era" all divide n' and come back as losses.
- **Costs** (`costs.py`): with eps = log 2/log P' (P' free), every vector near n has a cost = sum of its moves
  (lead or drop at level k: eps·log q − log(1+1/k) or the reverse). Loss(n'), E and A_S elements all have
  |cost| < 0.014·log 2 at both steps examined: one thin band of near-optimal vectors. HCN membership is "cost
  small for its position on the curve".
- So the inequality |E| ≤ |A_S| is a comparison of two lattice-point counts in a thin cost band. The per-move
  costs depend on where primes sit relative to Ramanujan's thresholds ((k+1)/k)^{1/eps}: this is Team A's
  benefit framework (gamma), which is where a proof would come from.

## 5. The price model (`price_model.py`, `price_stress.py`)
- Fix eps = log 2/log P'. A shape w = c(n) + delta has price beta(w) = sum_k beta_k(delta_k),
  beta_k(d) = eps·(Theta(c_k + d) − Theta(c_k)) − d·log(1 + 1/k), convex in d. A number that beats w (smaller,
  at least as many divisors) always has a strictly lower price. **So the HCN priced ≤ B are exactly the records,
  by size, among all shapes priced ≤ B** — a finite list from the per-level price tables, nothing else.
- Checked exact: 1,305.5 digits (46,151 shapes ≤ 0.03 log 2, 3,302 model HCN, 0 missed, 0 extra; Loss 82/90,
  E 9, F 1, A_S 34 as in the exact data) and 43,445 digits (5,504,111 shapes ≤ 0.02 log 2 in 41 s, 39,971 model
  HCN, 0 missed, 0 extra; E 36, A_S 61 with my admissibility check, estep's stricter one gives 59).
- Consequence: the counting step is a statement about the price tables, i.e. about the primes near each level
  boundary p_{c_k} (and near P for level 1). Nothing global.
- Stress test: shuffle the prime gaps near every boundary (same gaps, random order) and rerun. First run, 1,305
  digits, 8 shuffles: 6,262 model-HCN pairs, 98 with E > 0, no failure, min A_S − E = 13 (real primes: 25).
  Lesson: the first version priced from c(n), not from the cheapest shape; shuffled worlds then admitted
  millions of shapes and 8 workers reached 55 GB before I stopped them. Now capped and priced from the cheapest.

- **Shuffled gaps (`stress_all.sh`, `stress_all.txt`), 200 worlds each at 1,305, 3,000, 6,000 and 12,000 digits:
  about 2.4 million model-HCN pairs, 83,000 with E > 0, no failure of |E| ≤ |A_S| or ΔL ≤ |A_S|; min slack 4-7.**
  (12,000 digits: 118 of 200 worlds, and the real primes, hit the size cap and were skipped.)
- **Stretched gaps (`stress_sigma.sh`, `stress_sigma.txt`; shuffle, then lognormal weights with sigma 0.5, 1,
  2, same span), 100 worlds each at 1,305 and 3,000 digits: about 1.3 million pairs, 2 genuine failures**
  (unchanged with price limits up to 0.12 log 2):
  - sigma 1, 1,305 digits, seed 17: |E| 8 > |A_S| 6. All E elements drop two squares (2:−2) plus top levels.
    A_S has only leads at level 2 (4) and at the top level (2).
  - sigma 0.5, 3,000 digits, seed 21: |E| 27 > |A_S| 10. Gap after P 1.9 times the local mean, gap at the
    level-2 boundary 0.26 times. A_S again only level 2 (8) and the top level (2).
- **Reading:** the counting step is not pure combinatorics: it survives any reordering of the real gaps, but
  fails when gaps are made more irregular than real ones at the level-1 and level-2 boundaries (a long gap after
  P, squared primes bunched). Those are the same ingredients as C3's one failure (the square of 1129, gap 22
  after it). So the counting step and C3 need the same kind of prime-gap regularity: one tool for both.
- A per-step failure only lowers the lead: Δ_S(n') = Δ_S(n) + A_S − ΔL, and the lead is in the hundreds or more
  past 22,000 digits. A proof could allow rare bad steps if it controls their sum.

## 6. How uneven must gaps be? (`gap_inject.py`, `culprit.py`; 1,305 digits)
- **One long gap never breaks it.** Real primes with one gap set to 2–16 times the local mean (others in a
  window of 60 shrunk to keep the span), at level 1 (around P), at level 2 (around the last squared prime), or
  one at each, offsets −20..20: 232 worlds, 358,394 pairs, **0 failures** (`inject_1305.tsv`). Real primes here
  reach 3.5·log p (level 1) and 3.0·log p (level 2).
- **Clusters never break it either.** Runs of 3, 5 or 8 gaps shrunk to 0.1–0.5 of the mean, at level 2, at
  level 1 followed by a gap of 1–8 times the mean, or both: 406 worlds, 537,246 pairs, **0 failures**
  (`inject_cluster_1305.tsv`).
- **The stretched-world failure (seed 17) is global.** Its level-1 window covers primes 1–870, i.e. all of them.
  Transplanting its gaps into the real primes chunk by chunk (each chunk rescaled to its real span): primes
  1–31, 391–511, both, 1–60 + 391–511, 1–31 + 300–600, 1–120 + 300–600: **no failure**; only all of 1–870
  reproduces it. It needs a coincidence across many level boundaries at once, not one bad gap.
- **Correction to section 5's reading:** the counting step is *not* gap-sensitive the way C3 is. C3 broke on one
  real gap (22 after 1129); the counting step survives single gaps 16 times the mean and tight clusters, and
  breaks only in a rearranged world. So "one tool for both" is weaker than I said: a proof of the counting step
  could rest on average regularity of primes (prime number theorem in short intervals), not a worst-case gap bound.

## 7. Next
- Main line: an explicit injection E → A_S ∪ F, guided by the d = n·P'/X shape: which A element does each E
  element "come from"?
- Play track: the partition picture (Young-lattice counting of corners); and Thomas's tree (re-grafting P').

## 7. C3 made explicit with Dudek (30 December, evening; `c3_dudek.py`)
Dudek 2015 Thm 2 under RH (PALOMAR-2026-11-01-000028, plus the zero count HSWN70 as a hypothesis): for every
t ≥ 2 a prime lies in [t − D(t), t], D(t) = (4/π)√t·ln t. At a level-2 reset the next prime q past y then costs at
most W = ε·ln(1 + D(y)/y). Compared with the largest benefit B of the step (52 + 42 sizes, 2,585 steps,
1,000 to 2,000,000 digits; fit B ≈ 0.085·x^−0.202 from 34k digits, 0.102·x^−0.217 overall):

| x (largest prime) | ≈ digits | Dudek's worst cost / B | cost of a ln²y gap / B |
|---|---|---|---|
| 10^5.3 | 10^5.0 (certificate end) | 1.78 | 0.30 |
| 10^7 | 10^6.6 | 1.34 | 0.09 |
| 10^8 | 10^7.6 | 1.11 | 0.04 |
| 10^10 | 10^9.6 | 0.75 | 0.01 |
| 10^15 | 10^14.6 | 0.27 | 0 |
| 10^20 | 10^19.6 | 0.09 | 0 |

- Measured (real primes): the actual next prime costs a median 0.017·B and at most 0.084·B from 34k digits
  (0.033·B from 300k). Data: q is squared 99% of the time when its cost ≤ 0.1·B.
- **Dudek alone gets W ≤ B from about x = 10^8.5 (≈ 10^8 digits) and W ≤ 0.1·B from about x = 10^20.**
- **Below that, known primes do it.** Maximal prime gaps are verified up to 4·10^18 (Oliveira e Silva, Herzog,
  Pardi, Math. Comp. 83, 2014, the same paper as the Goldbach entry's `EvenGoldbachUpTo`); every one is
  < ln² p. That covers y ≤ 4·10^18, i.e. x ≤ 10^31.8, where a ln² y gap costs ≤ 0.1·B from x ≈ 10^7.
  Overlap with Dudek (from 10^20) is wide. So **the prime side of C3 is explicit at every size**:
  certificate (to 95,900 digits) → real primes → verified gap tables (to x = 10^31.8) → Dudek.
- **What is not explicit: R1**, the HCN side. These ratios use the *measured* B (γ ≈ 0.20–0.22) and the
  *measured* allocation (cost ≤ 0.1·B ⇒ squared). Provably, Theorem B under RH only gives B ≳ x^−0.302; then
  W/B ~ x^{0.0098}·(ln x)^C grows and Dudek never closes it (the exponent 0.302 vs θ/2 = 0.2925, as in plan3).
  No explicit constant fixes an exponent. C3 now waits only on R1: a lower bound B ≥ x^{−γ} with γ < 0.2925
  (any γ < θ/2 works with Dudek; 0.227 is Nicolas's prediction), plus allocation (R1b).
