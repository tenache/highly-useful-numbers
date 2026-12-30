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

## 5. Next
- Main line: an explicit injection E → A_S ∪ F, guided by the d = n·P'/X shape: which A element does each E
  element "come from"?
- Play track: the partition picture (Young-lattice counting of corners); and Thomas's tree (re-grafting P').
