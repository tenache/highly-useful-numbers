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
5. **Certificate:** every HCN record from 962 to 22,001 digits (5,104 records) is ruled out by a level swap with one prime at each of ≤ 3 levels. Pure steps are settled by Theorem A where L does not grow (4,425 steps), and checked where it grows (204). All 475 other steps are checked directly (minimum gain 10). See the end of Part 2.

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

On the 30 resets from 962 to 5,200 digits alone, the medians are 1.13 (fail) against 0.79 (ok). That replicates Team A exactly, but p = 0.77 there, and the difference vanishes with the 58 resets beyond.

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
- **11 failures have lead2 > 0** (lead 1 or 2). They lie at 1,812–4,976 digits (7 of them), 14,014, 14,161, 19,044 and 19,693 digits.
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

## Part 2. Theorems A and B and the top-prime lemma: proofs

### Setting
- τ(n) is the number of divisors, 𝓗 the set of HCN.
- Every HCN has the Ramanujan shape: nonincreasing exponents on the first primes. For such n the levels
  are c_k(n) = #{i : v_{p_i}(n) ≥ k}.
- **Lemma 1** (Lean: `lemma1_divisibility_iff_levels`): for two numbers of Ramanujan shape, d | n iff
  c(d) ≤ c(n) componentwise.
- For n ∈ 𝓗, put r = c_1(n) and P = p_r.

Two sets, both depending only on the level vector c(n) and on 𝓗:
- **Box(n, S)** = {d ∈ 𝓗 : c_1(d) < r, and for some nonempty T ⊆ S: c_k(d) = c_k(n)+1 for k ∈ T,
  c_k(d) ≤ c_k(n) for k ≥ 2, k ∉ T}. Lean: `{d | LevelBoxCondition n S d}`.
- **Loss(n)** = {d ∈ 𝓗 : d | n, P | d} = {d ∈ 𝓗 : c_1(d) = r, c_k(d) ≤ c_k(n) for all k ≥ 2}
  (Lemma 1). Lean: `lossDivisors`.

**Δ_S(n) = |Box(n,S)| − |Loss(n)|.** Lemma 3 (Lean: `lemma3_level_swap_inequality`) gives
h(m_S) ≥ h(n) + Δ_S(n), so Δ_S(n) ≥ 0 rules n out.

Neither theorem below uses the record property: both hold for any two HCN whose levels differ as stated.

### Theorem A (pure step)
**Hypotheses.** n, n' ∈ 𝓗 with c_1(n') = c_1(n) + 1 and c_k(n') = c_k(n) for all k ≥ 2.
So n' = n·P', with P' = p_{r+1}. S is any set of levels ≥ 2.

**Definitions.**
- A_S(n) = {d ∈ 𝓗 : c_1(d) = r, and the box condition of Box(n, S) holds at levels ≥ 2}.
- E(n') = {d ∈ Loss(n') : d/P' ∉ 𝓗}.
- F(n) = {g ∈ Loss(n) : g·P' ∉ 𝓗}.

**Conclusions.**
- (A1) Box(n', S) = Box(n, S) ⊔ A_S(n).
- (A2) Loss(n') = {d ∈ 𝓗 : c_1(d) = r+1, c_k(d) ≤ c_k(n) for k ≥ 2}, and h(n') = h(n) + |Loss(n')|.
- (A3) d ↦ d/P' is a bijection from Loss(n') \ E(n') onto Loss(n) \ F(n).
- (A4) **Exact identity:** Δ_S(n') = Δ_S(n) + |A_S(n)| + |F(n)| − |E(n')|.
- (A5) If S is admissible at n (raw `LevelSwapData`), the same S with the same boundary primes is
  admissible at n'.

*Proof.*
- (A1) The two membership conditions are identical except for c_1(d) < r+1 against c_1(d) < r.
  The difference is exactly c_1(d) = r, which is A_S(n).
- (A2) By Lemma 1, an HCN d divides n' and not n iff c(d) ≤ c(n) + e_1 and c(d) ≰ c(n), i.e. iff
  c_1(d) = r+1 with the other levels capped. Such d all contain P', so this set is also Loss(n').
- (A3) Take d ∈ Loss(n'). Then c_2(d) ≤ c_2(n) < r+1 = c_1(d), so v_{P'}(d) = 1. Hence d/P' has
  Ramanujan shape and levels c(d) − e_1: first level r, the others ≤ c(n).
  - If d ∉ E, then d/P' ∈ 𝓗, so d/P' ∈ Loss(n). And (d/P')·P' = d ∈ 𝓗, so d/P' ∉ F.
  - Conversely, if g ∈ Loss(n) \ F, then g·P' ∈ 𝓗 with levels c(g) + e_1, so g·P' ∈ Loss(n').
    And (g·P')/P' = g ∈ 𝓗, so g·P' ∉ E.
  - The two maps are inverse to each other.
- (A4) From (A1), |Box(n',S)| = |Box(n,S)| + |A_S(n)|. From (A3), |Loss(n')| − |E(n')| = |Loss(n)| − |F(n)|.
  Subtract.
- (A5) P' is the new largest prime, with exponent 1. The boundary conditions at levels k ≥ 2 only look
  at exponents ≥ 2, and those are unchanged. The product of the q_k is < P < P'. ∎

**Corollary A.** If Δ_S(n) ≥ 0 and |E(n')| ≤ |A_S(n)| + |F(n)|, then n' is ruled out by the same S.
The open counting step is exactly this inequality.

### Top-prime lemma
**Lemma T.** Let d ∈ 𝓗 have largest prime P' with exponent 1, and let g = d/P'. If g ∉ 𝓗, then:
- (i) every y < g with τ(y) ≥ τ(g) is divisible by P';
- (ii) τ(d) ≤ 4·τ(w) for some w < d/P'². Equivalently, τ(d) ≤ 4·τ(H⁻(d/P'²)), where H⁻(x) is the
  largest HCN below x.

*Proof.*
- Since g ∉ 𝓗, some y < g has τ(y) ≥ τ(g).
- (i) If P' ∤ y, then yP' < gP' = d and τ(yP') = 2τ(y) ≥ 2τ(g) = τ(d). That contradicts d ∈ 𝓗.
- (ii) So y = P'^a·z with a ≥ 1 and P' ∤ z. Put w = y/P' = P'^{a−1}·z. Then w < g/P' = d/P'², and
  τ(w) = a·τ(z).
  - So τ(y) = (a+1)·τ(z) ≤ 2a·τ(z) = 2τ(w).
  - Hence τ(d) = 2τ(g) ≤ 2τ(y) ≤ 4τ(w).
  - The maximum of τ below x is attained at the largest HCN below x. ∎

**Consequence.** E(n') ⊆ E*(n') = {d ∈ Loss(n') : τ(d) ≤ 4·τ(H⁻(d/P'²))}. E* can be computed from the
HCN list alone, and it is a near-tie condition: d has barely more than 4 times the divisors of the best
number about two P'-steps smaller.

### Theorem B (single-level step)
**Hypotheses.** n, n' ∈ 𝓗, k ≥ 2, c(n') = c(n) + e_k (so n' = n·q_k), and S a set of levels ≥ 2 with
k ∉ S.

**Definition.** B_k(n) = {d ∈ 𝓗 : c_1(d) = r, c(d) ≤ c(n) + e_k, c_k(d) = c_k(n) + 1}.

**Conclusions.**
- (B1) Loss(n') = Loss(n) ⊔ B_k(n).
- (B2) Box(n, S) ⊆ Box(n', S): the conditions at n' are the same except that the cap at level k ∉ S
  is one higher.
- (B3) Δ_S(n') = Δ_S(n) + |Box(n',S) \ Box(n,S)| − |B_k(n)| ≥ Δ_S(n) − |B_k(n)|.
- (B4) Admissibility transfers if c_k(n) + 1 < r (so P keeps exponent 1) and no j ∈ S with j < k has
  c_j(n) = c_k(n). That second case is a plateau, where q_j = q_k stops being the boundary prime at
  level j.

*Proof.*
- (B1) An HCN d with c_1(d) = r and c(d) ≤ c(n) + e_k has either c_k(d) ≤ c_k(n), so d ∈ Loss(n),
  or c_k(d) = c_k(n) + 1, so d ∈ B_k(n).
- (B2) is read off the definitions.
- (B3) combines (B1) and (B2).
- (B4) checks the clauses of `LevelSwapData.q_boundary` for the one changed exponent, v_{q_k} = k. ∎

**Checked:** (B3) had 0 violations on the 15 resets where k ∉ the best S, 290–5,200 digits. Earlier I
wrongly left out n' itself, which belongs to B_k(n).

### Lean-ready statements (sketch; not compiled)
They are stated on the existing file's notions (`IsHCN`, `c`, `LevelBoxCondition`, `lossDivisors`).
Finiteness comes from `gainSet_finite`, and Loss ⊆ `n.divisors`.

```lean
namespace HUN
def BoxSet (n : ℕ) (S : Finset ℕ) : Set ℕ := {d | LevelBoxCondition n S d}
def LossSet (n : ℕ) : Set ℕ := {d | IsHCN d ∧ c d 1 = c n 1 ∧ ∀ k, 2 ≤ k → c d k ≤ c n k}
def PureStep (n n' : ℕ) : Prop := c n' 1 = c n 1 + 1 ∧ ∀ k, 2 ≤ k → c n' k = c n k
def LevelStep (n n' k : ℕ) : Prop := 2 ≤ k ∧ c n' k = c n k + 1 ∧ ∀ j, j ≠ k → c n' j = c n j
def ASet (n : ℕ) (S : Finset ℕ) : Set ℕ :=
  {d | IsHCN d ∧ c d 1 = c n 1 ∧ ∃ T : Finset ℕ, T.Nonempty ∧ T ⊆ S ∧
        (∀ k ∈ T, 2 ≤ k ∧ c d k = c n k + 1) ∧ (∀ k, 2 ≤ k → k ∉ T → c d k ≤ c n k)}
def ESet (n' P' : ℕ) : Set ℕ := {d | d ∈ LossSet n' ∧ ¬ IsHCN (d / P')}
def FSet (n P' : ℕ) : Set ℕ := {g | g ∈ LossSet n ∧ ¬ IsHCN (g * P')}
def BSet (n k : ℕ) : Set ℕ :=
  {d | IsHCN d ∧ c d 1 = c n 1 ∧ c d k = c n k + 1 ∧ ∀ j, 2 ≤ j → j ≠ k → c d j ≤ c n j}

theorem lossSet_eq_lossDivisors (hn : IsHCN n) (D : LevelSwapData n) :
    LossSet n = ↑(lossDivisors (buildLevelSwapCertificate hn D)) := sorry
theorem boxSet_pure_step (h : PureStep n n') (S : Finset ℕ) :
    BoxSet n' S = BoxSet n S ∪ ASet n S ∧ Disjoint (BoxSet n S) (ASet n S) := sorry
theorem h_pure_step (hn : IsHCN n) (hn' : IsHCN n') (h : PureStep n n') :
    HUN.h n' = HUN.h n + (LossSet n').ncard := sorry
theorem lossSet_pure_step_bij (hn : IsHCN n) (hn' : IsHCN n') (h : PureStep n n')
    (P' : ℕ) (hP' : P' = Nat.nth Nat.Prime (c n 1)) :
    Set.BijOn (· / P') (LossSet n' \ ESet n' P') (LossSet n \ FSet n P') := sorry
theorem delta_pure_step (hn hn' h S P' hP') :
    ((BoxSet n' S).ncard : ℤ) - (LossSet n').ncard =
      ((BoxSet n S).ncard - (LossSet n).ncard) + (ASet n S).ncard
        + (FSet n P').ncard - (ESet n' P').ncard := sorry
theorem top_prime_lemma {d P' : ℕ} (hd : IsHCN d) (hP' : P'.Prime) (hdvd : P' ∣ d)
    (hlargest : ∀ p, p.Prime → p ∣ d → p ≤ P') (hexp : d.factorization P' = 1)
    (hg : ¬ IsHCN (d / P')) :
    ∃ w, 0 < w ∧ w * P' ^ 2 < d ∧ divisorCount d ≤ 4 * divisorCount w := sorry
theorem delta_level_step (h : LevelStep n n' k) (hk : k ∉ S) :
    BoxSet n S ⊆ BoxSet n' S ∧ LossSet n' = LossSet n ∪ BSet n k ∧
      Disjoint (LossSet n) (BSet n k) := sorry
end HUN
```

Order of difficulty:
- `boxSet_pure_step`, `delta_level_step`: pure set algebra on `c`.
- `top_prime_lemma`: needs τ(y·P') = 2τ(y) for P' ∤ y (`Nat.Coprime.card_divisors_mul`) and
  τ(P'^a·z) = (a+1)·τ(z).
- `lossSet_pure_step_bij`: needs Lemma 1 plus `c (d / P') = c d − e_1`, from the factorization of
  d / P'.

### Lemma D in Lean (sketch; not compiled)
```lean
theorem gain_needs_lead {n : ℕ} (C : LevelSwapCertificate n) {d : ℕ} (hd : d ∈ gainDivisors C) :
    d < n ∧ ∃ k ∈ C.S, c n k < c d k := sorry
-- proof: gain_divides_swapped_number gives d ∣ C.m, so d ≤ C.m < n (swapNumber_lt); the level comes from LevelBoxCondition.
def IsFrontier (n : ℕ) : Prop := ∀ h, IsHCN h → h < n → ∀ k, 2 ≤ k → c h k ≤ c n k
theorem frontier_never_ruled_out {n : ℕ} (C : LevelSwapCertificate n) (hf : IsFrontier n) :
    (gainDivisors C).card = 0 := sorry
-- Hence UniformLevelBoxConjecture → every HCN record past 10^961 is not a frontier record (n ∈ lossDivisors gives card ≥ 1).
```

### The counting step: status
**Open lemma (pure-step counting).** Let n → n′ = nP′ be a pure step between HCN records past 10^961. Then some
admissible S with Δ_S(n) ≥ 0 has |E(n′)| ≤ |A_S(n)| + |F(n)|.
- Equivalently, by (A4), Δ_S(n′) ≥ Δ_S(n).
- Summed over a run of pure steps it reads: L(n) grows no faster than |Box(n, S)|, which only grows.

```lean
def PureStepCounting : Prop :=
  ∀ n n', 10 ^ 961 ≤ n → IsHCNRecord n → IsHCNRecord n' → PureStep n n' →
    ∃ D : LevelSwapData n,
      (lossDivisors (buildLevelSwapCertificate (IsHCNRecord.1 ‹_›) D)).card ≤
        (gainDivisors (buildLevelSwapCertificate (IsHCNRecord.1 ‹_›) D)).card ∧
      (ESet n' (Nat.nth Nat.Prime (c n 1))).ncard ≤
        (ASet n D.S).ncard + (FSet n (Nat.nth Nat.Prime (c n 1))).ncard
```

**Measured, every pure step between records from 962 to 22,001 digits** (`efcheck.py`, `inheritL.py`):
- Pure steps: 4,795 from 290 digits (4,629 past 962).
  - The loss identity |Loss(n′)| − |Loss(n)| = |E| − |F| holds on all 4,795. It is a theorem; this checks the code.
- **The E-bound:**
  - E is nonempty in 249 steps (5.2%); 717 elements in all.
  - Largest |E| per step by band: 9 (290–5,200), 21 (5,200–9,000), 15 (9,000–15,000), 13 (15,000–22,000).
  - Mean |E| per step is 0.10–0.21, with no upward trend.
  - Median |Loss| is 87, 99, 106 and 133 in the same bands.
- **Lemma T:** 0 violations. E* has 830 elements against 717 in E, so the necessary condition is tight to 14%.
- **Where L grows:** 204 steps past 962 digits. At all 204, the best S at n (≤ 3 single levels) has
  |A_S| ≥ ΔL, i.e. Δ_S does not drop.
  - Minimum margin |A_S| − ΔL by band: 6, 18, 24, 26.
  - Minimum Δ_S(n) at those steps: 66, 2,125, 3,845, 5,427.
- **What would close it.** An injection from E(n′) into A_S(n) ⊔ F(n).
  - Lemma T places each d ∈ E within a factor 4 of an HCN below d/P′², which is itself divisible by P′. That is the
    natural handle.
  - I did not find the injection tonight.
  - An easier target, since Δ_S(n) is large: |E| ≤ Δ_S(n) + |A_S| + |F|. The data has slack of at least 64 here, and
    ≥ 2,000 past 5,200 digits. Proving it needs a lower bound on Δ_S, which is the original problem.

### A complete structural certificate from 962 to 22,001 digits
**Induction schema (a theorem).** Let n_0 < n_1 < … be the consecutive HCN records past 10^961. Suppose:
- (i) at n_0, some admissible S has Δ_S ≥ 0;
- (ii) at every pure step n_i → n_{i+1}, `PureStepCounting` holds;
- (iii) at every non-pure step, some admissible S has Δ_S(n_{i+1}) ≥ 0.

Then the uniform level-box conjecture holds at every n_i.
- Proof: induction. At pure steps, (A4) and (A5) carry S forward. If L does not grow, Δ_S cannot drop, because A_S
  and F are ≥ 0.

**Checked on the exact data** (`inheritL.py`, `nonpure.py`):
- 5,104 records from 962 to 22,001 digits.
- 4,629 pure steps:
  - Where L does not grow (4,425 steps), (A4) settles them with no computation.
  - Where L grows (204 steps), checked as above.
- 475 direct checks: the first record, 88 level-2 resets, 89 resets at levels 3–24, and 297 flickers.
  - All 475 are ruled out by one prime at each of ≤ 3 levels: 437 with 3 levels, 38 with 2. Minimum gain 10.
- **So every HCN record from 962 to 22,001 digits is ruled out by a level swap with |S| ≤ 3, one prime per level.**
  - Verifying the certificate needs only 679 explicit swap evaluations (204 + 475), not 5,104.
  - This extends the 5,200-digit certification in `certify\`.
  - It is the empirical form of steps (i)–(iii): the open content of the conjecture now sits in exactly two
    statements, `PureStepCounting` and (iii).

## Files
In `C:\Users\thibbard\AppData\Local\Temp\claude\s\477360607333\scratchpad\plan\agentB\`:
- Scripts: `gaptest.py`, `gapstats.py`, `leadtab.py`, `frontier_rec.py`, `resetfull.py`, `efcheck.py`,
  `inheritL.py`, `nonpure.py`.
- Data in `far\`:
  - `lev22000.npy`, `h22000.npy`;
  - `gap22000.pkl`, `resetfull.pkl`, `ef22000.pkl`, `inh962.pkl`, `inh15k.pkl`, `nonpure.pkl`;
  - the log `gen22000.log`.
- Widened Rust copy: `rust_b\` (`src\main.rs`: `KL = 32`, 28 columns, `hcount2`). The repo is untouched.

## Weakest point
The certificate to 22,001 digits is finite evidence. Both open statements are about size growth, not combinatorics.
- `PureStepCounting` holds with margins that grow (6 → 26). But I have no injection E → A_S ⊔ F, only Lemma T's
  factor-4 confinement.
- (iii) is checked case by case. Its proof would need the lead lemma made quantitative: an earlier HCN leading by
  enough at some level ≤ 7. Tonight's data says that this, not prime gaps, is what decides the resets.
