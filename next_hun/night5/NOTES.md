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

## 3. Next
- Main line: an explicit injection E → A_S ∪ F, guided by the d = n·P'/X shape: which A element does each E
  element "come from"?
- Play track: the partition picture (Young-lattice counting of corners); and Thomas's tree (re-grafting P').
