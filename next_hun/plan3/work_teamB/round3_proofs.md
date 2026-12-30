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
