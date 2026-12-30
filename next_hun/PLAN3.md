# Plan 3: toward proving that highly useful numbers are finite (30 December 2026)

Made from a planning round: the lead (Personal Claude) and two teams with deliberately different
prompts, each working alone first, then critiquing the other.
- Team A, analytic: `plan3/teamA_analytic.md`
- Team B, data and mechanism: `plan3/teamB_mechanism.md`
- The lead's own ideas, written before reading the teams: `plan3/lead_ideas.md`
- Their scripts: `plan3/scripts_team*`

Objective: any advance, however small, toward proving HUN are finite.

## What we now know (new this round)

1. **Freezing lemma (Team A; sketch proof from Nicolas 1971, Prop. 6 and Thm 1).**
   - For a fixed small prime λ, almost all large HCN have the same λ-exponent as their superior HCN.
   - For such records, swaps that add only small primes win nothing.
   - Today's evidence (the narrow swap, the level box) rides on 2, 3, 5 and 7. That mechanism must die out. Extrapolated, 7 freezes near x ≈ 10^5.5, 5 near 10^6.5, 3 near 10^8.5, and 2 only near 10^10 digits.
   - **A proof has to work with the low levels**: squares, cubes and higher powers of the next primes in line.
   - Levels 1–5, corrected in round 3: Nicolas's exponent is γ = ¼(θ+θ′) ≈ 0.227, not 0.45, which keeps level 5 active.

2. **Inheritance (Team B; elementary, proved except one counting step).**
   - 79% of record-to-record steps are pure steps n → n·P′.
   - Along a pure step, the same swap's gain changes by A_S − ΔL, and ΔL ≤ |E| (at most 9 per step).
   - A swap that rules out n also rules out n·P′. This held on 1,177 of 1,177 pure steps to 5,200 digits and 670 of 670 from 5,200 to 9,000.
   - Ruling-out by active-level swaps is never lost along a pure step either.
   - **So a HUN can only be born at a reset**, where one level k ≥ 2 goes up.

3. **Combined conjecture C (Team A).** Inheritance (C1) and Theorem B for other resets (C2) leave one open statement:
   - **(C3)** When a large record squares a new prime q, some active swap already has gain ≥ 0. In words: the next square is already overdue enough.
   - C1 + C2 + C3 imply finiteness. All open content is in C3: one kind of event, one quantity.
   - C3 fails at 12 of 30 level-2 resets from 962 to 5,200 digits if small primes are forbidden. Those records are not calm, so that is allowed.

4. **C3 is a question about primes near the level-2 threshold.** Raised by the lead; worked out by Team A in round 3 (`plan3/teamA_round3.md`).
   - At a level-2 reset, the next prime q′ can have been squared early only if the gap after the last squared prime fits in the reach of the HCN's benefit. The window's width is about y^(1−γ/θ), where y ≈ x^0.585 and θ = 0.585.
     - Data: at 8 of 8 resets where the gap exceeded that reach, q′² had never appeared.
   - **RH (now proved) suffices exactly when γ < θ/2 ≈ 0.29.**
     - Nicolas's expected γ ≈ 0.227 gives a window of y^0.61, against RH's √y·log y.
     - The measured 0.24–0.29 is borderline.
     - If γ ≥ θ/2, a gap bound beyond RH is needed; Cramér's conjecture would do.
   - Every reset counts, not an average: a single large gap there could let a HUN be born.
   - **Proposition G (conditional):** RH + (R1) a lower bound on how much benefit HCN spend on level-2 jumps + (R2) records lag that front + (R3) the loss stays below x^(1−γ−δ) ⇒ C3 ⇒ (with C1, C2) HUN finite.
     - Data supports R2 and R3.
     - **R1 is the genuine open part.** It is a statement about HCN alone, with no primes and no Baker.
   - Thomas's bounded-gaps link matters here in the large-gap direction: upper bounds on prime gaps near x^0.585.
   - Play-track test (Team A, round 2): failed level-2 resets have median gap 1.13·log q, against 0.79 for the others. That is in the predicted direction, but there are only 30 cases.

5. **Data.** The new Rust tool (`rust/`; validated: identical to the Python table on all 194,763 HCN, about 100 times faster):
   - Every record to 9,000 digits is ruled out (min gain 726 past 5,200).
   - Probes (all HCN in a zone, window-exact; `night3/`): the full swap family rules out every HCN at 10k, 20k and 50k digits.
   - The share that **no active swap** rules out:
     - 12.7% at 4.8k digits
     - 7.9% at 10k
     - 6.1% at 20k
     - 1.6% at 50k
   - It falls with size, but each figure is one zone. The night queue measures 30k–200k.

## Rounds 3–4 (overnight): results
**Team A** (`plan3/teamA_round3.md`):
- **γ measured far out: 0.229 ± 0.014** (42 sizes from 1,000 to 260,000 digits; upper envelope 0.248). That is Nicolas's 0.227, below θ/2 = 0.29. Single sizes swing by a factor of 2, so only the fit counts.
- **R1a proved under RH, up to a factor 3 per sporadic level.** Every superior interval has an HCN with benefit ≥ x^−0.302.
  - The proof counts the HCN in an interval and bounds their gaps with Nicolas's Theorem 5.
  - 0.302 just misses θ/2 = 0.2925, and it is the best RH alone gives.
  - So Proposition G needs **prime gaps ≤ p^0.487** near x^0.585. That is slightly beyond RH's p^(1/2+o(1)), and well within Cramér's conjecture. Unconditionally we only have p^0.525 (Baker–Harman–Pintz).
- **R1b, the allocation part, is unproved:** that benefit is actually spent on level-2 jumps. The data supports it: level-2 spend is 34–62% of the maximum at every size, with no decay. In a synthetic test with prime gaps cut out, HCN jump the gap whenever it costs ≤ 0.2·B, every time.
- Lemma F: full proof written (one input to double-check: Nicolas's Theorem 1 for every ε in the SHCN's range).

**Team B** (`plan3/teamB_round3.md`):
- **Exact data to 22,002 digits** (1,064,888 HCN, 5,588 records). **Certificate: all 5,104 records from 962 to 22,001 digits are ruled out by swaps with at most 3 levels**:
  - 4,425 by Theorem A with no computation;
  - 204 pure steps where L grows, checked;
  - 475 other steps checked directly, gain ≥ 10.
- **The gap after the last squared prime does not predict C3 failures:** 88 level-2 resets, AUC 0.51, p = 0.93. The window's prime count doesn't either.
  - Gaps matter for the *proof* (Proposition G's hypothesis), not for what happens at these sizes.
- **Lemma D:** a swap can only win HCN that lead n at one of its levels. With no lead at levels 2–4, an active swap must fail. That happened 6 times out of 6 (up to 14,367 digits), so C3 restricted to levels 2–4 is false at these sizes. Any-level swaps (one prime at each of up to 3 levels) rule out all 88 resets (gain ≥ 199). Asymptotically, a lead must come from levels 1–5: that is exactly R1.
- **Proofs written:** Theorems A and B, Lemma T and Lemma D, with Lean sketches.
  - Theorem A is now an exact identity: Δ_S(n′) = Δ_S(n) + |A_S| + |F| − |E|.
  - Open: the counting step |E| ≤ |A_S| + |F|. Measured: |E| ≤ 21 per step, and the margin grows from 6 to 26 with size.

**State of the proof after the night.** Finiteness of HUN follows from:
- RH (proved);
- prime gaps ≤ p^0.487 near x^0.585 (just past RH);
- R1b (allocation);
- R2 and R3 (data-supported);
- Team B's counting step.

Each piece is a clean statement about either primes or HCN alone.

## Killed this round
- "The preceding superior HCN beats each record": 0 of 1,645 records.
- Mapping each lost HCN to a won one by shifting levels: only 31% land.
- Calm moments as near-ties of critical exponents: weak (ρ = −0.31). They are resets instead.
- The gap after the top prime P: no effect (p = 0.74).
- The gap at the level-2 threshold as a *predictor* of failures: no effect on 88 resets (p = 0.93). It survives only as a hypothesis in the proof (prime gaps ≤ p^0.487).
- Nicolas's two-prime swap family: rescues 0 of 214 active failures.

## The plan

### Main line
1. **Write the proofs** (paper first, then Lean):
   - Lemma F (Team A).
   - Theorems A and B and the top-prime lemma (Team B).
   - Theorem A is finite-set identities: a good first Lean target next to `proof/lean/HunLevelSwap_v2_compiled.lean`.
2. **Attack C3 analytically** (round 3 turned this into Proposition G; R1 is what is left).
   - (a) Pin down the level-2 window width in Nicolas's coordinates, with the exact γ that the benefit argument needs.
   - (b) Decide whether C3 follows from RH (now proved) or needs gap bounds beyond it.
   - (c) Find the existence half: HCN that really are ahead at level 2 (Erdős 1944 builds HCN by exactly such square-for-prime swaps).
   - Next: prove or test R1 (a lower bound on the HCN benefit spectrum).
   - Measure γ far out: the night's benefit sweep, in `night3/sweep/*_steps.tsv`.
   - Either way, a clean conditional theorem ("RH + R1–R3 ⇒ HUN finite") is within reach. That would be a real, publishable step.
3. **Measure C3 and the gap link on many more resets.**
   - Exact data to 15,000+ digits with `hun gen`.
   - Zone probes far out.
   - Correlate active failures with the gap after the last squared prime, and with the number of primes in the level-2 window.

### Corrections loop
After each step, ask whether the data answers the question:
- If the gap correlation grows with more resets, promote point 4 to the main line.
- If the active-failure share stops falling, Lemma F becomes a warning: there may be infinitely many HUN, and it is time to look for a construction.

### Play track (keep some effort here: the winning idea may come from left field)
- The RH proofs' shape (lead): an *excess* forced by a hypothetical infinite family, contradicted by a divisibility upper bound and a construction. Here the excess would be infinitely many perfect alignments of level thresholds.
- Chebyshev floor functions: SHCN exponents are ⌊1/(p^ε − 1)⌋, like lcm(1..x).
- Simultaneous records (Team A): HUN as the moments when several "random walks" (levels) are all at their records at once. Pólya/Dvoretzky–Erdős: finitely often in 3 or more dimensions.

### Infrastructure
`rust/` (`hun hcount | squares | gen | probe`):
- Next: incremental fronts, to reach 10^6 digits.
- Also: a `records` command (U values far out, from window counts).
