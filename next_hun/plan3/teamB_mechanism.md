# Team B (combinatorial / experimental): proposals

All numbers are exact computations on `levels.npy` (all HCN to 5,200 digits), unless marked "far"
(per-level probe runs at 9,103, 22,979 and 23,537 digits with a copy of `next_hun/probe.py`,
exact part only, so they are certain lower bounds). Scripts and outputs are in this folder
(`C:\Users\thibbard\AppData\Local\Temp\claude\s\477360607333\scratchpad\plan\agentB\`).

## Notation
n is an HCN record, c = c(n) its levels, r = c_1(n), P = p_r, q_k = p_{c_k+1} (next prime in line at level k).
- L(n) = #{HCN h : c_1(h) = r, c(h) ≤ c} (lost: use P, divide n).
- N_T(n) = #{HCN h : c_1(h) ≤ r-1, c_k(h) = c_k+1 for k in T, c_k(h) ≤ c_k for other k ≥ 2}.
  These are Lemma 3's gain set split by T, so gain(S) = Σ_{∅≠T⊆S} N_T − L. Write N_k = N_{{k}}.
  (Checked: reproduces `terms.tsv` on 1,216 of 1,216 records.)
- A record transition n → n' (consecutive HCN records) is a **pure P-step** if c(n') = c(n) + e_1
  (n' = n·P'), a **reset** if c(n') = c(n) + e_k for one k ≥ 2 (n' = n·q_k), a **flicker** otherwise.

---

## Proposal 1 (best). Inheritance along the record sequence: a dynamic reduction

### Statement
**Theorem A (pure step; proved below except one counting step).** Let n → n' = n·P' be a pure P-step
between consecutive HCN records and S admissible at n. Then S is admissible at n', and
1. h(n') − h(n) = L(n') (every HCN dividing nP' but not n contains P');
2. N_T(n') = N_T(n) + A_T with A_T ≥ 0 (A_T = the HCN that join N_T: the ones with c_1 = r, or lying
   between n and n'); hence **gain_S(n') = gain_S(n) + A_S − (L(n') − L(n))**, A_S = Σ_{T⊆S} A_T;
3. **φ(h) = h/P' is an injection from L(n') \ E(n') into L(n)**, where E(n') = {h ∈ L(n') : h/P' is not HCN}
   (if h/P' is HCN its levels are c(h) − e_1 ≤ c(n) with c_1 = r). So L(n') − L(n) ≤ |E(n')|;
4. **Top-prime lemma.** If h is HCN, its largest prime P' has exponent 1, and g = h/P' is not HCN, then
   every y < g with d(y) ≥ d(g) is a multiple of P' (else yP' < h and d(yP') = 2d(y) ≥ d(h)). Hence
   h ∈ E(n') ⇒ **4·D(h/P'²) ≥ d(h)**, with D(x) = d(largest HCN ≤ x). (Needs D(xP') ≥ 2D(x) for the
   relevant x, true when P' does not divide the HCN below x; to be checked in the write-up.)

Consequence: if gain_S(n) ≥ 0 and |E(n')| ≤ A_S + (slack in L(n)), then gain_S(n') ≥ 0.

**Theorem B (reset; proved).** If n' = n·q_k (c(n') = c(n) + e_k, k ≥ 2) and S ∌ k is admissible at n, then
gain_S(n') ≥ gain_S(n) − A_k^(r), where A_k^(r) = #{HCN h ≤ n' : c_1(h) = r, c(h) ≤ c(n)+e_k, c_k(h) = c_k(n)+1}
(the swap m' = m·q_k collects every HCN that n' gains except those using P).

**Reduction.** The uniform level-box conjecture follows from three local statements, each about one or two
adjacent P-windows of the HCN sequence: (E) |E(n')| ≤ A_S + slack at pure steps; (R) every record reached
by a reset is ruled out (Proposal 2); (F) flickers inherit a swap (same shape as Theorem B).
So a HUN past 962 digits could only be **born at a reset**.

### Why it is a step
It replaces one global count (won ≥ lost, for all records at once) by step inequalities that compare
HCN in adjacent windows, which is where Nicolas's window structure gives control. Theorems A, B and the
top-prime lemma are elementary and Lean-friendly (finite-set identities on `hcnDivisors` plus
multiplicativity of d). It also explains the observed HUN bursts exactly: along pure steps L stays flat
and each overdue level adds A_k per step until the gain turns positive.

### Checked now (290–5,200 digits: 1,489 records, 1,488 transitions)
- 1,177 pure steps (79%), 93 resets, 218 flickers.
- Identity 1: 1,177 of 1,177. Identity 2: 21,182 of 21,182 (record, level) pairs.
- **Same-swap inheritance on pure steps: 1,177 of 1,177**, minimum margin A_S − ΔL = 3.
  The best gain never decreases along a pure step.
- h/P' is HCN for 99,431 of 99,647 h in L(n') (99.8%). E is nonempty in 78 steps, at most 9 per step.
  Where E exceeds the slack (59 steps), A_S covers it (A_S ≥ 8 there).
- Criterion 4·D(h/P'²) ≥ d(h): 0 contradictions; it flags 249 h, 216 of them exactly the true E.
- Theorem B: 0 violations (15 resets with k ∉ best S).
- Flickers: a swap avoiding the changed levels is inherited in 218 of 218.
- No HUN past 290 digits follows a non-HUN record by a pure step. HUN births: 865.7, 917.1, 957.2,
  960.6 (resets), 297.1 (two-level move).
- Far: 30 of 37 record transitions at 9,103 / 22,979 / 23,537 digits are pure steps, gain_exact
  non-decreasing on all 30; the other 7 are flickers (square q_2 ↔ lower 2's exponent).

### First step and cost
Write the proofs of Theorems A, B and the top-prime lemma (1 day), with the D(xP') ≥ 2D(x) detail.
Then Lean: identities 1–2 and the injection φ on top of `HunLevelSwap_v2` (3–5 days).
In parallel (1–2 h compute): count |E| with the criterion and A_S at far sizes (`probe_b.py` plus about
20 lines) to see whether |E| stays bounded while A_S grows.

### What would kill it
A far pure step with |E(n')| > A_S + slack while gain_S(n) is small (inheritance breaks), or |E| growing
like L (the injection then proves nothing). Also a flaw in Theorem B when the raised level shares its
prime with a level in S (plateau case).

### Confidence: 65
That within a week the theorems are proved on paper and the reduction is written; 30 for the Lean
version in the same week.

---

## Proposal 2. Resets carry the whole difficulty: attack them with single-level counts

### Statement
**Reset conjecture.** Every HCN record past 962 digits reached by a reset (n' = n·q_k) has gain ≥ 0,
by a swap of at most two single levels. With Proposal 1 (E, F) this implies finiteness.

**Mechanism (staircase), from the data.** N_k > 0 almost exactly when q_k^k appeared in some HCN before P
did (4,774 of 4,820 level-records agree). N_k = Σ_s μ_k(s) over the P-windows since then, with a near-constant
per-window multiplicity μ_k (μ_k(1) = current-window count A_k exactly in 59%, within ×2 in 92%).
So gain ≈ Σ_{k∈S} s_k·A_k − L, s_k = overdue age in P-steps (Spearman 0.89 with the true margin).
Typical margin is about 10×: median s_k 37–246 P-steps against a needed L/A of 2–12.

### Checked now
- Resets past 962 digits: 74, **all ruled out** (minimum gain 28, at 4,860.6).
- 73 of 74 already by an inherited swap avoiding the reset level (Theorem B margin).
  The exception, 4,860.6, is the calm moment: 2's exponent goes 19 → 20 and the record survives through
  N_21 = 28 (2^21 had appeared before), plus 239² (N = 103) and 3^13 (N = 52).
- Below 962 digits the 4 non-robust resets are exactly 4 of the 5 HUN births.
- In 78 of 93 resets the reset level is inside the best swap, so robustness matters.
  It fails at 48 non-reset records past 962 digits (calm stretches), where it is not needed.
- Two single levels suffice at **every** record from 962 to 5,200 (1,216 of 1,216), and at all
  40 far records. One level fails only in the calm stretches 963–984 and 4,860–4,984 digits (24 records).

### First step and cost
Half a day. Tabulate all 93 resets (level, robust margin, A_k^(r), which levels carry after).
Add a reset flag to `probe_b.py` and run it on the far zones (the calm ones first).
Hand the analytic team one precise question: a lower bound on the overdue age s_k (how many P-steps
before its SHCN time q_k^k first enters an HCN) for two cheap levels at each reset.
That is a Nicolas window and benefit question.

### What would kill it
A far reset where no swap avoiding the reset level has margin ≥ A_k^(r) and the new record is not
ruled out (that would be a new HUN). Or resets needing three or more levels more and more often.

### Confidence: 35
It is a sharper, smaller target with a mechanism, not a proof.

---

## Proposal 3. A smaller static target for the Lean `sorry`: two single levels

### Statement
**Two-level conjecture.** For every HCN record n past 961 digits there are levels k_1, k_2 with
q_{k_1}·q_{k_2} < P and N_{k_1}(n) + N_{k_2}(n) ≥ L(n).

The sets N_{k_1} and N_{k_2} are disjoint and contained in `gainDivisors`, so it implies
`UniformLevelBoxConjecture`. Each N_k is one-dimensional: HCN that differ from n by one prime at one
level and lack P.

### Checked now
1,216 of 1,216 records (962–5,200 digits), 40 of 40 far records.
Multi-level exceedances carry 1–18% of won mass (mean by size band) and 0 at 22,979 / 23,537 digits.
Best pairs vary: (square, 2's top) 188, (cube, 2's top) 184, (mid level, 3's top) 139, …

### First step and cost
Lean lemma `card N_k1 + card N_k2 ≤ card gainDivisors` and the restated `sorry` (1–2 days).

### What would kill it
A far record needing three levels or multi-level exceedances (none seen).

### Confidence: 30
Easy to do, but only a modest advance on its own.

---

## Killed or weakened by the data
- **Exact injection lost → won by translation** c(h) − e_1 + e_k: lands on a won HCN for 34,912 of 113,686
  lost (31%); by the full swap vector, 895 (0.8%). HCN are too sparse for exact translations.
  The working injection is the other direction in time: h ↦ h/P' (Proposal 1).
- **Calm moments = near-ties of critical exponents relative to P:** weak. The number of frontier pairs
  within 3 P-steps of P has Spearman −0.31 with gain/L, and calm records look like the others.
  Overdue pairs typically enter HCN 10–50 P-steps before their SHCN time, so SHCN-order ties are the
  wrong variable. Calm moments are resets that hit the level carrying the gain (4,860.6).
- **Level 2 alone carries the gain:** N_2 = 0 at 10–17% of records in every size band to 5,200 digits,
  with no downward trend.
- **"Every record is ruled out with any one level forbidden":** false at 48 records past 962 digits.
  It is needed only at resets, where it fails once.

## Weakest point of Proposal 1
Theorems A and B are exact, but they only move the difficulty. The pure-step error term E(n') is a
near-tie set (4·D(h/P'²) ≥ d(h), i.e. P' entered slightly early), and I can bound its size only
empirically: at most 9 per step to 5,200 digits, and it hasn't been measured at far sizes yet. The resets,
where HUN are actually born, are infinitely many and still need the same kind of HCN counting as before
(Proposal 2). If resets become denser at large sizes (more levels active at once), the share of records
handled by inheritance shrinks. So Proposal 1 is a real structural theorem plus a localization. It is
not a proof of finiteness unless the E-bound and the reset statement are proved.

## Files
- `common.py`: loaders. `profile.py`, `profile2.py`: L and N_T per record (`profile2.pkl`, from 100 digits).
- `ages.py`, `neartie.py`, `frontier.py`: lead/age and the near-tie tests.
- `perstep.py`, `period.py`, `potential.py`: staircase and potential.
- `mono.py`, `inherit.py`, `window.py`–`window3.py`, `crit.py`: Theorem A checks.
- `resetbound.py`, `resetrobust.py`, `flicker.py`, `robust.py`: resets and flickers.
- `probe_b.py`, `far2.py`, `probes/`: far per-level runs (repo untouched, bytecode off).

---

# Round 2 (discussion)

Scripts: `active.py`, `round2.py`, `active2.py`, `far_inherit.py`. Far data: `far\lev9000.npy` and `far\h9000.npy`,
made with `hun.exe gen` / `hcount` (363,962 HCN to 9,000 digits; equal to `levels.npy` on all 194,763
shared rows; 33 s + 22 s on 4 threads).

## Q1. Which swaps are inherited, and does active-only inheritance hold?
- Best full swap at the 1,177 pure steps (290–5,200 digits): 10 are all active (levels 2–4), 1,110 are
  mixed (one active prime plus small or top-level primes), 57 use no active level (24 of them add only 2, 3, 5, 7).
  Team A is right that today's margins ride on small primes.
- But Theorem A does not depend on the family: gain_S(n') − gain_S(n) = A_S − ΔL ≥ −|E(n')| for any S.
- **Active family** (Team A's: next-in-line primes at levels 2–4, ≤3 per level, ≤4 in all, product < P):
  - 290–5,200 digits: n is ruled out by an active swap at 996 pure steps. The same active swap is
    non-decreasing at 994, minimum margin −8 (the E term). **0 steps lose active ruling-out**; 13 gain it.
    Of all 3,659 active swaps with gain ≥ 0, 9 decrease; none crosses below 0.
  - **Far, 5,200–9,000 digits (new exact range):** 670 of 670 non-decreasing, minimum margin 2,
    0 crossings. Full best swap: 822 of 822, minimum margin 23.
- So active ruling-out is inherited along pure steps. Team A's 214 active failures (reproduced exactly)
  sit in stretches that begin at resets.

## Q2. Resets won by an active swap
- 290–5,200: 69 of 93 (past 962: 57 of 74). By level that resets: level 2, 22 of 37; level 3, 2 of 3;
  level 4, 4 of 4; levels ≥ 5, 41 of 49.
- Far, 5,200–9,000: **43 of 45** (all 45 ruled out by the full family).

## Critique of Team A's Proposal 1
1. It agrees with the staircase: N_k > 0 needs q_k^k to enter an HCN early, which a frozen λ forbids.
   So Lemma F is the asymptotic form of "N_k = 0 for frozen levels". I expect it to be right.
2. But it only says which swaps will stop working (after about 10^10 digits for 2). It gives no evidence
   that active swaps will work: today they fail at 18% of records, in every band to 9,000 digits
   (179 of 998 past 5,200).
   - The two-prime M_h family (drop P and P⁻; add a ≤ 6, b ≤ 4, c ≤ 3 primes at levels 2–4, ≤ 8 in all)
     rescues **0 of 214** (median best −198): L grows faster than levels 2–4 can win.
   - So the steered-to target has no support in the computable range. It is as much a warning about
     finiteness as a reduction.
3. Freezing also removes small-prime HCN from L (Team A's own caveat). Lemma F bounds won, not won − lost,
   so it doesn't show that today's swaps eventually fail either.
4. **Combined with inheritance** the two results compose: under freezing, finiteness follows from
   (E-bound) + "every large record reached by a reset is ruled out by an active swap".
   - Today: 57 of 74 resets (962–5,200) and 43 of 45 (5,200–9,000).
   - That is the single active statement worth attacking, localized to about 5% of records.

## Q3. Play track
- **Idea:** HUN sit where the top prime P is followed (or preceded) by an unusually large prime gap, since
  the gap sets the length of P's window. If so, large-gap theorems (Ford–Green–Konyagin–Maynard–Tao) would
  argue for infinitely many HUN, and twin primes (bounded gaps) would matter.
- **Test (1 min), killed:**
  - (P'−P)/log P: HUN median 0.78 vs non-HUN 0.81 (Mann–Whitney p = 0.74); gap before P: p = 0.80.
  - Spearman of L with the gap: −0.02; of gain/L with the gap: −0.03.
  - Active-fail records vs the others: p = 0.88.
  - L is set by the windows at levels ≥ 2, not by the top-prime gap. Neither small nor large gaps at P matter.
