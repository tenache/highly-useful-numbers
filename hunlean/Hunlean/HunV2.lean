import Mathlib

/-!
# Highly composite / highly nested numbers: level-swap Lean skeleton

This file formalizes:

* HCN, HNN, HUN, and HCN-record predicates;
* prime-exponent profiles and their level counts;
* Lemma 1 (divisibility iff level-count domination), conditional on the
  Ramanujan shape of the two exponent profiles;
* Lemma 2 (an earlier integer with at least as many HCN divisors rules out HNN);
* the finite-set counting part of Lemma 3;
* the conditional finiteness theorem from a uniform level-box statement.

The exponent-shape theorem for HCNs is proved here by exchanging an
inverted pair of prime exponents. The same exponent-gap argument proves that
the raw swap has non-increasing exponents. The loss-completeness certificate
field is also proved from the raw swap data, and so is the level-box plateau
argument, `swapNumber_gain_level_domination`. There is exactly one `sorry`: the
uniform level-box conjecture itself. No arithmetic assumption is introduced as
an `axiom`, and the finiteness theorems use only Lean's standard axioms.

The uniform conjecture is stated using raw `LevelSwapData`, not a
proof-carrying certificate. A constructor builds the certificate from those
data, with every field proved.

Credit: Ramanujan's exponent-shape proof is adapted from work by Tyler Wildberger
and Anugya Sood (Apache-2.0); see the note above `factorization_anti_of_hcn`.
-/

open scoped BigOperators

namespace HUN

noncomputable section

/-! ## Basic arithmetic predicates -/

def divisorCount (n : ℕ) : ℕ := n.divisors.card

def IsHCN (n : ℕ) : Prop :=
  0 < n ∧ ∀ m : ℕ, m < n → divisorCount m < divisorCount n

noncomputable def hcnDivisors (n : ℕ) : Finset ℕ := by
  classical
  exact n.divisors.filter IsHCN

noncomputable def h (n : ℕ) : ℕ := (hcnDivisors n).card

def IsHNN (n : ℕ) : Prop :=
  ∀ m : ℕ, m < n → h m < h n

def IsHUN (n : ℕ) : Prop := IsHCN n ∧ IsHNN n

/-- An HCN which is a record when `h` is restricted to the HCNs. -/
def IsHCNRecord (n : ℕ) : Prop :=
  IsHCN n ∧ ∀ m : ℕ, m < n → IsHCN m → h m < h n

@[simp]
theorem mem_hcnDivisors {n d : ℕ} (hn0 : n ≠ 0) :
    d ∈ hcnDivisors n ↔ d ∣ n ∧ IsHCN d := by
  classical
  simp [hcnDivisors, hn0]

/-! ## Prime-exponent profiles and levels -/

/-- The profile has prime support and its exponents are non-increasing
    as the prime increases. This is the exponent-shape conclusion of
    Ramanujan's theorem for HCNs. -/
def RamanujanShape (a : ℕ →₀ ℕ) : Prop :=
  (∀ p ∈ a.support, Nat.Prime p) ∧
  (∀ p q : ℕ, Nat.Prime p → Nat.Prime q → p ≤ q → a q ≤ a p)

/-! Ramanujan's exponent monotonicity. Proof adapted from
    Tyler Wildberger and Anugya Sood, "Erdős Problem 381 (JSP-000315)",
    https://github.com/TWildberger/jsp-000315-erdos381 (commit a601973),
    Erdos381/Basic.lean, `factorization_anti_of_isHighlyComposite`, registered on
    Palomar as PALOMAR-2026-12-21-000089. Licensed under Apache-2.0 (copy in
    third_party/jsp-000315-erdos381/LICENSE). Changes: restated for `divisorCount`
    and `IsHCN`, and adjusted for Lean 4.37.1. -/

lemma divisorCount_eq_prod_of_primeFactors_subset {n : ℕ} (hn : n ≠ 0) {S : Finset ℕ}
    (hS : n.primeFactors ⊆ S) :
    divisorCount n = ∏ p ∈ S, (n.factorization p + 1) := by
  rw [divisorCount, Nat.card_divisors hn]
  refine Finset.prod_subset hS fun p _ hp => ?_
  rw [← Nat.support_factorization, Finsupp.notMem_support_iff] at hp
  simp [hp]

theorem factorization_anti_of_hcn {n p q : ℕ} (hn : IsHCN n)
    (hp : p.Prime) (hq : q.Prime) (hpq : p < q) :
    n.factorization q ≤ n.factorization p := by
  by_contra hlt
  replace hlt : n.factorization p < n.factorization q := Nat.lt_of_not_ge hlt
  have hn0 : n ≠ 0 := hn.1.ne'
  set a := n.factorization p
  set b := n.factorization q
  set d := b - a
  have hd_pos : 0 < d := Nat.sub_pos_of_lt hlt
  have hd_le : d ≤ n.factorization q := Nat.sub_le b a
  have hdvd : q ^ d ∣ n := (hq.pow_dvd_iff_le_factorization hn0).mpr hd_le
  let m := (n / q ^ d) * p ^ d
  have hdiv_mul : (n / q ^ d) * q ^ d = n := Nat.div_mul_cancel hdvd
  have hdiv_pos : 0 < n / q ^ d :=
    Nat.div_pos (Nat.le_of_dvd hn.1 hdvd) (pow_pos hq.pos d)
  have hm_pos : 0 < m := mul_pos hdiv_pos (pow_pos hp.pos d)
  have hmn : m < n := by
    have hpow_lt : p ^ d < q ^ d := Nat.pow_lt_pow_left hpq hd_pos.ne'
    calc
      m = (n / q ^ d) * p ^ d := rfl
      _ < (n / q ^ d) * q ^ d := Nat.mul_lt_mul_of_pos_left hpow_lt hdiv_pos
      _ = n := hdiv_mul
  have hσ_eq : divisorCount m = divisorCount n := by
    have hm0 : m ≠ 0 := hm_pos.ne'
    have hdiv0 : n / q ^ d ≠ 0 := hdiv_pos.ne'
    have hpd0 : p ^ d ≠ 0 := (pow_pos hp.pos d).ne'
    have hm_fac : ∀ r, m.factorization r =
        n.factorization r - (q ^ d).factorization r + (p ^ d).factorization r := fun r => by
      simp only [m, Nat.factorization_mul hdiv0 hpd0, Nat.factorization_div hdvd,
        Finsupp.add_apply, Finsupp.tsub_apply]
    have hm_p : m.factorization p = b := by
      rw [hm_fac p, hq.factorization_pow, hp.factorization_pow]
      simp only [Finsupp.single_apply, hpq.ne, hpq.ne', ↓reduceIte]
      omega
    have hm_q : m.factorization q = a := by
      rw [hm_fac q, hq.factorization_pow, hp.factorization_pow]
      simp only [Finsupp.single_apply, hpq.ne, hpq.ne', ↓reduceIte]
      omega
    have hm_other : ∀ r, r ≠ p → r ≠ q → m.factorization r = n.factorization r := by
      intro r hrp hrq
      rw [hm_fac r, hq.factorization_pow, hp.factorization_pow]
      simp only [Finsupp.single_apply, hrq, hrp, hrq.symm, hrp.symm, ↓reduceIte]
      omega
    let S : Finset ℕ := insert p (insert q (n.primeFactors ∪ m.primeFactors))
    have hSn : n.primeFactors ⊆ S :=
      Finset.subset_union_left.trans
        ((Finset.subset_insert q _).trans (Finset.subset_insert p _))
    have hSm : m.primeFactors ⊆ S :=
      Finset.subset_union_right.trans
        ((Finset.subset_insert q _).trans (Finset.subset_insert p _))
    have hpS : p ∈ S := Finset.mem_insert_self p _
    have hqS_erase : q ∈ S.erase p :=
      Finset.mem_erase.mpr ⟨hpq.ne', Finset.mem_insert_of_mem (Finset.mem_insert_self q _)⟩
    rw [divisorCount_eq_prod_of_primeFactors_subset hm0 hSm,
        divisorCount_eq_prod_of_primeFactors_subset hn0 hSn,
        ← Finset.mul_prod_erase S _ hpS,
        ← Finset.mul_prod_erase (S.erase p) _ hqS_erase,
        ← Finset.mul_prod_erase S (fun r => n.factorization r + 1) hpS,
        ← Finset.mul_prod_erase (S.erase p) (fun r => n.factorization r + 1) hqS_erase]
    have hrest :
        ∏ r ∈ (S.erase p).erase q, (m.factorization r + 1) =
          ∏ r ∈ (S.erase p).erase q, (n.factorization r + 1) := by
      refine Finset.prod_congr rfl fun r hr => ?_
      have hrq : r ≠ q := (Finset.mem_erase.mp hr).1
      have hrp : r ≠ p := (Finset.mem_erase.mp (Finset.mem_erase.mp hr).2).1
      rw [hm_other r hrp hrq]
    rw [hm_p, hm_q, hrest]
    change (b + 1) * ((a + 1) * _) = (a + 1) * ((b + 1) * _)
    ring
  exact (hn.2 m hmn).ne hσ_eq

theorem ramanujan_shape_of_hcn {n : ℕ} (hn : IsHCN n) :
    RamanujanShape n.factorization := by
  constructor
  · intro p hp
    rw [Nat.support_factorization] at hp
    exact Nat.prime_of_mem_primeFactors hp
  · intro p q hp hq hpq
    rcases eq_or_lt_of_le hpq with rfl | hlt
    · exact le_rfl
    · exact factorization_anti_of_hcn hn hp hq hlt

/-- The no-skipped-prime consequence of exponent monotonicity: every prime
    below a prime divisor of an HCN also divides that HCN. -/
theorem ramanujan_no_skipped_prime {n p q : ℕ}
    (hn : IsHCN n) (hp : Nat.Prime p) (hq : Nat.Prime q)
    (hpq : p ≤ q) (hqdiv : q ∣ n) : p ∣ n := by
  have hshape := ramanujan_shape_of_hcn hn
  have hqexp : 1 ≤ n.factorization q :=
    (Nat.Prime.dvd_iff_one_le_factorization hq hn.1.ne').mp hqdiv
  have hpexp : 1 ≤ n.factorization p :=
    le_trans hqexp (hshape.2 p q hp hq hpq)
  exact (Nat.Prime.dvd_iff_one_le_factorization hp hn.1.ne').mpr hpexp

/-- Ramanujan's exponent-shape theorem in the form needed here. -/
def RamanujanShapeTheorem : Prop :=
  ∀ n : ℕ, IsHCN n → RamanujanShape n.factorization

theorem ramanujanShapeTheorem : RamanujanShapeTheorem :=
  fun _ hn => ramanujan_shape_of_hcn hn

def levelSet (a : ℕ →₀ ℕ) (k : ℕ) : Finset ℕ :=
  a.support.filter (fun p => k ≤ a p)

def levelCount (a : ℕ →₀ ℕ) (k : ℕ) : ℕ :=
  (levelSet a k).card

/-- `c_k(n)` from the research notes. -/
def c (n k : ℕ) : ℕ := levelCount n.factorization k

/-- The profile version of Lemma 1. This is the finite-initial-segment
    argument: for non-increasing prime profiles, every level set is an
    initial segment of the primes. -/
theorem profile_le_iff_levelCounts
    {a b : ℕ →₀ ℕ}
    (ha : RamanujanShape a) (hb : RamanujanShape b) :
    (∀ p : ℕ, a p ≤ b p) ↔
      ∀ k : ℕ, 1 ≤ k → levelCount a k ≤ levelCount b k := by
  constructor
  · intro hpoint k hk
    unfold levelCount levelSet
    apply Finset.card_le_card
    intro p hp
    rcases Finset.mem_filter.mp hp with ⟨hpa, hpk⟩
    have hbpos : 0 < b p := by
      have hapos : 0 < a p := lt_of_lt_of_le (by omega) hpk
      exact lt_of_lt_of_le hapos (hpoint p)
    have hpb : p ∈ b.support := by
      simpa [Finsupp.mem_support_iff] using (ne_of_gt hbpos)
    exact Finset.mem_filter.mpr ⟨hpb, le_trans hpk (hpoint p)⟩
  · intro hcounts
    by_contra hnot
    have hex : ∃ p : ℕ, b p < a p := by
      by_contra h'
      push_neg at h'
      apply hnot
      intro p
      have hp := h' p
      omega
    obtain ⟨p, hpab⟩ := hex
    let k : ℕ := b p + 1
    have hk : 1 ≤ k := by simp [k]
    have hpa : k ≤ a p := by dsimp [k]; omega
    have hpb : b p < k := by dsimp [k]; omega
    have hpsuppA : p ∈ a.support := by
      simp [Finsupp.mem_support_iff]
      omega
    have hprimeA : Nat.Prime p := ha.1 p hpsuppA
    have hsub : levelSet b k ⊆ (levelSet a k).erase p := by
      intro q hq
      rcases Finset.mem_filter.mp hq with ⟨hqsuppB, hqlev⟩
      have hprimeB : Nat.Prime q := hb.1 q hqsuppB
      have hqne : q ≠ p := by
        intro heq
        subst q
        omega
      have hqLt : q < p := by
        by_contra hqnot
        have hpq : p ≤ q := le_of_not_gt hqnot
        have hmono := hb.2 p q hprimeA hprimeB hpq
        omega
      have hmono : a p ≤ a q := ha.2 q p hprimeB hprimeA (le_of_lt hqLt)
      have hqlevA : k ≤ a q := le_trans hpa hmono
      have hqposA : 0 < a q := lt_of_lt_of_le (by omega) hqlevA
      have hqsuppA : q ∈ a.support := by
        simpa [Finsupp.mem_support_iff] using (ne_of_gt hqposA)
      have hqmemA : q ∈ levelSet a k :=
        Finset.mem_filter.mpr ⟨hqsuppA, hqlevA⟩
      exact Finset.mem_erase.mpr ⟨hqne, hqmemA⟩
    have hpA : p ∈ levelSet a k :=
      Finset.mem_filter.mpr ⟨hpsuppA, hpa⟩
    have hcardSub := Finset.card_le_card hsub
    have hcardErase : ((levelSet a k).erase p).card + 1 =
        (levelSet a k).card := by
      rw [Finset.card_erase_of_mem hpA]
      have hpos : 0 < (levelSet a k).card := Finset.card_pos.mpr ⟨p, hpA⟩
      omega
    have hcount := hcounts k hk
    unfold levelCount at hcount
    omega

/-- Lemma 1 for natural numbers. `RamanujanShape` is required for both
    numbers; the factorization/divisibility equivalence is Mathlib's. -/
theorem lemma1_divisibility_iff_levels
    {a b : ℕ} (ha0 : a ≠ 0) (hb0 : b ≠ 0)
    (ha : RamanujanShape a.factorization)
    (hb : RamanujanShape b.factorization) :
    a ∣ b ↔ ∀ k : ℕ, 1 ≤ k → c a k ≤ c b k := by
  rw [← Nat.factorization_le_iff_dvd ha0 hb0, Finsupp.le_def]
  exact profile_le_iff_levelCounts ha hb

/-- Divisibility always makes every level count weakly smaller; this direction
    does not need Ramanujan's monotonicity theorem. -/
theorem levelCount_mono_of_dvd
    {a b : ℕ} (ha0 : a ≠ 0) (hb0 : b ≠ 0)
    (hab : a ∣ b) (k : ℕ) :
    c a k ≤ c b k := by
  have hfac : a.factorization ≤ b.factorization :=
    (Nat.factorization_le_iff_dvd ha0 hb0).2 hab
  have hpoint : ∀ p : ℕ, a.factorization p ≤ b.factorization p :=
    Finsupp.le_def.mp hfac
  unfold c levelCount levelSet
  apply Finset.card_le_card
  intro p hp
  rcases Finset.mem_filter.mp hp with ⟨hpa, hpk⟩
  have hbpos : 0 < b.factorization p :=
    lt_of_lt_of_le (Nat.pos_of_ne_zero (Finsupp.mem_support_iff.mp hpa)) (hpoint p)
  have hpb : p ∈ b.factorization.support :=
    Finsupp.mem_support_iff.mpr (ne_of_gt hbpos)
  exact Finset.mem_filter.mpr ⟨hpb, le_trans hpk (hpoint p)⟩

/-! ## Lemma 2 -/

/-- Lemma 2: an earlier HCN with at least as many HCN divisors rules out HNN. -/
theorem lemma2_not_hnn_of_earlier_hcn
    {n m : ℕ} (hn : IsHCN n) (hm : IsHCN m)
    (hmn : m < n) (hge : h n ≤ h m) :
    ¬ IsHNN n := by
  intro hrec
  have hlt := hrec m hmn
  omega

/-- Every HUN is a record among the HCNs. -/
theorem hun_is_hcnRecord {n : ℕ} (hn : IsHUN n) : IsHCNRecord n := by
  refine ⟨hn.1, ?_⟩
  intro m hmn hm
  exact hn.2 m hmn

/-! ## Level-box region and the level-swap certificate -/

def LevelBoxCondition (n : ℕ) (S : Finset ℕ) (d : ℕ) : Prop :=
  IsHCN d ∧
  c d 1 < c n 1 ∧
  ∃ T : Finset ℕ,
    T.Nonempty ∧ T ⊆ S ∧
    (∀ k ∈ T, 2 ≤ k ∧ c d k = c n k + 1) ∧
    (∀ k : ℕ, 2 ≤ k → k ∉ T → c d k ≤ c n k)

/-- The elementary consequence of the definition of a level box: it contains
    at least one level at which the divisor profile exceeds that of `n`. -/
theorem levelBox_not_dvd
    {n d : ℕ} {S : Finset ℕ} (hn0 : n ≠ 0)
    (hd : LevelBoxCondition n S d) :
    ¬ d ∣ n := by
  rcases hd with ⟨hdHCN, hfirst, T, hTne, hTS, hTlevels, hTrest⟩
  obtain ⟨k, hkT⟩ := hTne
  have hk2 : 2 ≤ k := (hTlevels k hkT).1
  have hEq : c d k = c n k + 1 := (hTlevels k hkT).2
  intro hdiv
  have hmono := levelCount_mono_of_dvd (ne_of_gt hdHCN.1) hn0 hdiv k
  rw [hEq] at hmono
  omega

/-- Raw level-swap input.  Unlike `LevelSwapCertificate`, this structure
contains no proof fields about the *result* of the swap: it only records the
prime `P` to remove, the levels to raise, their boundary primes `q`, and the
hypotheses from the research notes. -/
structure LevelSwapData (n : ℕ) where
  P : ℕ
  S : Finset ℕ
  q : ℕ → ℕ
  P_prime : Nat.Prime P
  P_dvd_n : P ∣ n
  P_largest : ∀ p : ℕ, Nat.Prime p → p ∣ n → p ≤ P
  P_exponent_one : n.factorization P = 1
  S_levels : ∀ k ∈ S, 2 ≤ k
  S_card_le_four : S.card ≤ 4
  q_prime : ∀ k ∈ S, Nat.Prime (q k)
  q_boundary :
    ∀ k ∈ S,
      (∀ p : ℕ, Nat.Prime p → p < q k → k ≤ n.factorization p) ∧
      (∀ p : ℕ, Nat.Prime p → q k ≤ p → n.factorization p < k)
  product_lt_P : S.prod q < P

/-- The multiplier contributed by the selected levels. -/
def swapMultiplier {n : ℕ} (D : LevelSwapData n) : ℕ := D.S.prod D.q

/-- The integer obtained by removing one copy of `P` and adding the selected
boundary primes. -/
def swapNumber {n : ℕ} (D : LevelSwapData n) : ℕ :=
  n / D.P * swapMultiplier D

/-- The exponent profile contributed by the added prime factors. -/
def addedProfile {n : ℕ} (D : LevelSwapData n) : ℕ →₀ ℕ :=
  D.S.sum (fun k => Finsupp.single (D.q k) 1)

/-- How many selected levels add a copy of the prime `p`. -/
def addedAt {n : ℕ} (D : LevelSwapData n) (p : ℕ) : ℕ :=
  (D.S.filter (fun k => D.q k = p)).card

lemma swapMultiplier_pos {n : ℕ} (D : LevelSwapData n) :
    0 < swapMultiplier D := by
  unfold swapMultiplier
  apply Finset.prod_pos
  intro k hk
  exact (D.q_prime k hk).pos

lemma swapQuotient_pos {n : ℕ} (hn : IsHCN n) (D : LevelSwapData n) :
    0 < n / D.P := by
  apply Nat.div_pos
  · exact Nat.le_of_dvd hn.1 D.P_dvd_n
  · exact D.P_prime.pos

lemma swapMultiplier_ne_zero {n : ℕ} (D : LevelSwapData n) :
    swapMultiplier D ≠ 0 := ne_of_gt (swapMultiplier_pos D)

lemma swapNumber_pos {n : ℕ} (hn : IsHCN n) (D : LevelSwapData n) :
    0 < swapNumber D := by
  unfold swapNumber
  exact Nat.mul_pos (swapQuotient_pos hn D) (swapMultiplier_pos D)

lemma swapNumber_lt {n : ℕ} (hn : IsHCN n) (D : LevelSwapData n) :
    swapNumber D < n := by
  unfold swapNumber
  have hmul := Nat.mul_lt_mul_of_pos_left D.product_lt_P
    (swapQuotient_pos hn D)
  calc
    n / D.P * swapMultiplier D < n / D.P * D.P := hmul
    _ = n := Nat.div_mul_cancel D.P_dvd_n

lemma swap_q_lt_P {n : ℕ} (D : LevelSwapData n) {k : ℕ}
    (hk : k ∈ D.S) : D.q k < D.P := by
  have hdiv : D.q k ∣ swapMultiplier D :=
    Finset.dvd_prod_of_mem D.q hk
  exact (Nat.le_of_dvd (swapMultiplier_pos D) hdiv).trans_lt D.product_lt_P

lemma swapMultiplier_factorization {n : ℕ} (D : LevelSwapData n) :
    (swapMultiplier D).factorization = addedProfile D := by
  classical
  unfold swapMultiplier addedProfile
  rw [Nat.factorization_prod]
  · apply Finset.sum_congr rfl
    intro k hk
    exact (D.q_prime k hk).factorization
  · intro k hk
    exact (D.q_prime k hk).ne_zero

lemma addedProfile_apply {n : ℕ} (D : LevelSwapData n) (p : ℕ) :
    addedProfile D p = addedAt D p := by
  classical
  simp only [addedProfile, addedAt, Finsupp.finsetSum_apply,
    Finsupp.single_apply]
  rw [Finset.sum_boole, Nat.cast_id]
  congr 1
  ext x
  simp [eq_comm]

lemma swapNumber_factorization {n : ℕ} (hn : IsHCN n)
    (D : LevelSwapData n) :
    (swapNumber D).factorization =
      n.factorization - Finsupp.single D.P 1 + addedProfile D := by
  have hquot : n / D.P ≠ 0 := ne_of_gt (swapQuotient_pos hn D)
  have hmult : swapMultiplier D ≠ 0 := swapMultiplier_ne_zero D
  unfold swapNumber
  rw [Nat.factorization_mul hquot hmult,
    Nat.factorization_div D.P_dvd_n, D.P_prime.factorization,
    swapMultiplier_factorization]

lemma addedAt_P_eq_zero {n : ℕ} (D : LevelSwapData n) :
    addedAt D D.P = 0 := by
  classical
  have hempty : D.S.filter (fun k => D.q k = D.P) = ∅ := by
    ext k
    simp only [Finset.mem_filter, Finset.notMem_empty]
    constructor
    · rintro ⟨hk, hq⟩
      exact (ne_of_lt (swap_q_lt_P D hk)) hq
    · intro h
      exact False.elim h
  simp [addedAt, hempty]

lemma swapNumber_factorization_apply {n : ℕ} (hn : IsHCN n)
    (D : LevelSwapData n) (p : ℕ) :
    (swapNumber D).factorization p =
      n.factorization p - (if p = D.P then 1 else 0) + addedAt D p := by
  rw [swapNumber_factorization hn D]
  by_cases h : p = D.P
  · subst h
    simp [addedProfile_apply]
  · simp [addedProfile_apply, Finsupp.single_apply, h, Ne.symm h]

lemma swapNumber_factorization_at_P {n : ℕ} (hn : IsHCN n)
    (D : LevelSwapData n) :
    (swapNumber D).factorization D.P = 0 := by
  rw [swapNumber_factorization_apply hn D D.P]
  simp [D.P_exponent_one, addedAt_P_eq_zero]

lemma swapNumber_not_dvd_P {n : ℕ} (hn : IsHCN n)
    (D : LevelSwapData n) : ¬ D.P ∣ swapNumber D := by
  intro hdiv
  have hpos : 1 ≤ (swapNumber D).factorization D.P :=
    (Nat.Prime.dvd_iff_one_le_factorization D.P_prime
      (ne_of_gt (swapNumber_pos hn D))).mp hdiv
  rw [swapNumber_factorization_at_P hn D] at hpos
  omega

/-- The loss-completeness field is derivable directly from the raw swap data:
if an HCN divisor of `n` does not use `P`, every one of its prime exponents is
still available after the swap. -/
theorem swap_loss_complete {n : ℕ} (hn : IsHCN n)
    (D : LevelSwapData n) {d : ℕ}
    (hdn : d ∣ n) (hd : IsHCN d)
    (hdm : ¬ d ∣ swapNumber D) : D.P ∣ d := by
  by_contra hP
  have hfacdn : d.factorization ≤ n.factorization :=
    (Nat.factorization_le_iff_dvd (ne_of_gt hd.1)
      (ne_of_gt hn.1)).2 hdn
  have hfacdm : d.factorization ≤ (swapNumber D).factorization := by
    rw [Finsupp.le_def]
    intro p
    by_cases hp : p = D.P
    · subst p
      rw [swapNumber_factorization_at_P hn D,
        Nat.factorization_eq_zero_of_not_dvd hP]
    · rw [swapNumber_factorization_apply hn D p]
      have hdp := (Finsupp.le_def.mp hfacdn) p
      simp only [if_neg hp, addedAt]
      omega
  have hddivm : d ∣ swapNumber D :=
    (Nat.factorization_le_iff_dvd (ne_of_gt hd.1)
      (ne_of_gt (swapNumber_pos hn D))).1 hfacdm
  exact hdm hddivm

/-- The selected levels whose boundary prime is `r` fit into the integer
interval between the old exponents at `r` and at any earlier prime `p`. -/
lemma addedAt_le_exponent_gap {n : ℕ} (hn : IsHCN n) (D : LevelSwapData n)
    {p r : ℕ} (hp : Nat.Prime p) (hr : Nat.Prime r) (hpr : p < r) :
    n.factorization r + addedAt D r ≤ n.factorization p := by
  classical
  let T := D.S.filter (fun k => D.q k = r)
  have hsub : T ⊆ Finset.Ioc (n.factorization r) (n.factorization p) := by
    intro k hk
    rcases Finset.mem_filter.mp hk with ⟨hkS, hqr⟩
    rcases D.q_boundary k hkS with ⟨hbelow, habove⟩
    have hlo : n.factorization r < k :=
      habove r hr (le_of_eq hqr)
    have hhi : k ≤ n.factorization p := by
      exact hbelow p hp (by rw [hqr]; exact hpr)
    exact Finset.mem_Ioc.mpr ⟨hlo, hhi⟩
  have hcard := Finset.card_le_card hsub
  have hcardIoc : (Finset.Ioc (n.factorization r) (n.factorization p)).card =
      n.factorization p - n.factorization r := by
    simp
  have hcard' : addedAt D r ≤ n.factorization p - n.factorization r := by
    show T.card ≤ _
    rw [← hcardIoc]
    exact hcard
  have hmono : n.factorization r ≤ n.factorization p :=
    (ramanujan_shape_of_hcn hn).2 p r hp hr (le_of_lt hpr)
  omega

/-- The exponent shape of the raw swap. The gap lemma above bounds the number
of copies added at any prime below `P`. The removed prime `P` has exponent
zero afterwards, and primes above `P` were absent from `n` and cannot be
introduced because every selected boundary prime is below `P`. -/
theorem swapNumber_ramanujanShape {n : ℕ} (hn : IsHCN n)
    (D : LevelSwapData n) : RamanujanShape (swapNumber D).factorization := by
  classical
  constructor
  · intro p hp
    rw [Nat.support_factorization] at hp
    exact Nat.prime_of_mem_primeFactors hp
  · intro p q hp hq hpq
    by_cases hqP : q = D.P
    · subst q
      rw [swapNumber_factorization_at_P hn D]
      exact Nat.zero_le _
    · by_cases hPq : D.P < q
      · have hqnotdiv : ¬ q ∣ n := by
          intro hqdiv
          have hqle := D.P_largest q hq hqdiv
          omega
        have hqfac : n.factorization q = 0 :=
          Nat.factorization_eq_zero_of_not_dvd hqnotdiv
        have hqadded : addedAt D q = 0 := by
          have hempty : D.S.filter (fun k => D.q k = q) = ∅ := by
            ext k
            simp only [Finset.mem_filter, Finset.notMem_empty]
            constructor
            · rintro ⟨hk, hqk⟩
              have hlt := swap_q_lt_P D hk
              rw [hqk] at hlt
              omega
            · intro h
              exact False.elim h
          simp [addedAt, hempty]
        rw [swapNumber_factorization_apply hn D q, hqfac, hqadded]
        simp
      · have hqleP : q ≤ D.P := le_of_not_gt hPq
        have hqltP : q < D.P := lt_of_le_of_ne hqleP hqP
        by_cases hpqeq : p = q
        · subst p
          exact le_rfl
        · have hpq' : p < q := lt_of_le_of_ne hpq hpqeq
          have hgap := addedAt_le_exponent_gap hn D hp hq hpq'
          have hpneP : p ≠ D.P := ne_of_lt (lt_trans hpq' hqltP)
          rw [swapNumber_factorization_apply hn D q,
            swapNumber_factorization_apply hn D p]
          simp only [if_neg hqP, if_neg hpneP]
          omega

/-- If the exponent of `p` in `d` reaches level `k` and in `n` it doesn't, then every
prime at level `k` in `n` is also at level `k` in `d`, and `p` is an extra one. -/
lemma levelSet_subset_erase {n d : ℕ} (hn : IsHCN n) (hd : IsHCN d) {p k : ℕ}
    (hp : Nat.Prime p) (hk : 1 ≤ k) (hnp : n.factorization p < k)
    (hdp : k ≤ d.factorization p) :
    levelSet n.factorization k ⊆ (levelSet d.factorization k).erase p := by
  intro r hr
  rcases Finset.mem_filter.mp hr with ⟨hrs, hrk⟩
  have hrp : Nat.Prime r := (ramanujan_shape_of_hcn hn).1 r hrs
  have hne : r ≠ p := by
    intro h
    rw [h] at hrk
    omega
  have hlt : r < p := by
    by_contra hnot
    have := (ramanujan_shape_of_hcn hn).2 p r hp hrp (le_of_not_gt hnot)
    omega
  have hrd : k ≤ d.factorization r :=
    le_trans hdp ((ramanujan_shape_of_hcn hd).2 r p hrp hp (le_of_lt hlt))
  refine Finset.mem_erase.mpr ⟨hne, Finset.mem_filter.mpr ⟨?_, hrd⟩⟩
  exact Finsupp.mem_support_iff.mpr (by omega)

/-- An HCN in the level box doesn't use the removed prime `P`: it has fewer
distinct primes than `n`, and its primes are an initial segment. -/
lemma levelBox_factorization_P {n d : ℕ} (hn : IsHCN n) (D : LevelSwapData n)
    (hd : LevelBoxCondition n D.S d) : d.factorization D.P = 0 := by
  by_contra hP
  have hsub : levelSet n.factorization 1 ⊆ levelSet d.factorization 1 := by
    intro r hr
    rcases Finset.mem_filter.mp hr with ⟨hrs, hrk⟩
    have hrp : Nat.Prime r := (ramanujan_shape_of_hcn hn).1 r hrs
    have hrdvd : r ∣ n :=
      (Nat.Prime.dvd_iff_one_le_factorization hrp hn.1.ne').mpr hrk
    have hmono := (ramanujan_shape_of_hcn hd.1).2 r D.P hrp D.P_prime
      (D.P_largest r hrp hrdvd)
    exact Finset.mem_filter.mpr ⟨Finsupp.mem_support_iff.mpr (by omega), by omega⟩
  have hcard : c n 1 ≤ c d 1 := Finset.card_le_card hsub
  have := hd.2.1
  omega

/-- The plateau argument at one prime: every level between the exponent of `p` in `n`
and its exponent in `d` is a selected level whose boundary prime is `p`. -/
lemma levelBox_plateau {n d : ℕ} (hn : IsHCN n) (D : LevelSwapData n)
    (hd : LevelBoxCondition n D.S d) {p : ℕ} (hp : Nat.Prime p) :
    Finset.Ioc (n.factorization p) (d.factorization p) ⊆
      D.S.filter (fun k => D.q k = p) := by
  intro k hk
  rcases Finset.mem_Ioc.mp hk with ⟨hnk, hkd⟩
  rcases hd with ⟨hdH, hfirst, T, -, hTS, hTlev, hTrest⟩
  have hk1 : 1 ≤ k := by omega
  have hsub := levelSet_subset_erase hn hdH hp hk1 hnk hkd
  have hpmem : p ∈ levelSet d.factorization k :=
    Finset.mem_filter.mpr ⟨Finsupp.mem_support_iff.mpr (by omega), hkd⟩
  have hcard : c n k < c d k :=
    lt_of_le_of_lt (Finset.card_le_card hsub) (Finset.card_erase_lt_of_mem hpmem)
  have hk2 : 2 ≤ k := by
    by_contra h
    have h1 : k = 1 := by omega
    subst h1
    omega
  have hkT : k ∈ T := by
    by_contra h
    have := hTrest k hk2 h
    omega
  have hkS : k ∈ D.S := hTS hkT
  have heq : c d k = c n k + 1 := (hTlev k hkT).2
  rcases D.q_boundary k hkS with ⟨hbelow, habove⟩
  have hqprime := D.q_prime k hkS
  have hqk : n.factorization (D.q k) < k := habove (D.q k) hqprime le_rfl
  refine Finset.mem_filter.mpr ⟨hkS, ?_⟩
  by_contra hne
  have hqlt : D.q k < p := by
    by_contra h
    have hplt : p < D.q k := by omega
    have := hbelow p hp hplt
    omega
  -- otherwise `d` would have two extra primes at level `k`: `p` and `q k`
  have hqd : k ≤ d.factorization (D.q k) :=
    le_trans hkd ((ramanujan_shape_of_hcn hdH).2 (D.q k) p hqprime hp (le_of_lt hqlt))
  have hqmem : D.q k ∈ (levelSet d.factorization k).erase p :=
    Finset.mem_erase.mpr ⟨hne, Finset.mem_filter.mpr
      ⟨Finsupp.mem_support_iff.mpr (by omega), hqd⟩⟩
  have hqnot : D.q k ∉ levelSet n.factorization k := by
    intro h
    have := (Finset.mem_filter.mp h).2
    omega
  have hss : levelSet n.factorization k ⊂ (levelSet d.factorization k).erase p :=
    Finset.ssubset_iff_subset_ne.mpr ⟨hsub, fun h => hqnot (h ▸ hqmem)⟩
  have h1 : c n k < ((levelSet d.factorization k).erase p).card := Finset.card_lt_card hss
  have h2 : ((levelSet d.factorization k).erase p).card < c d k :=
    Finset.card_erase_lt_of_mem hpmem
  omega

/-- **The bridge lemma (plateau argument).** Every HCN in the level box divides the
swapped number, stated by levels. If a gain-box HCN exceeds `n` at a prime `p`, then
all levels between the two exponents are selected and have boundary prime `p`, so the
swap adds enough copies of `p`. -/
theorem swapNumber_gain_level_domination {n : ℕ} (hn : IsHCN n)
    (D : LevelSwapData n) :
    ∀ d : ℕ, LevelBoxCondition n D.S d →
      ∀ k : ℕ, 1 ≤ k → c d k ≤ c (swapNumber D) k := by
  intro d hd k _
  have hd0 : d ≠ 0 := hd.1.1.ne'
  have hm0 : swapNumber D ≠ 0 := (swapNumber_pos hn D).ne'
  refine levelCount_mono_of_dvd hd0 hm0 ?_ k
  refine (Nat.factorization_le_iff_dvd hd0 hm0).1 (Finsupp.le_def.mpr fun p => ?_)
  by_cases hpP : p = D.P
  · rw [hpP, levelBox_factorization_P hn D hd]
    exact Nat.zero_le _
  · by_cases hp : Nat.Prime p
    · have hcard := Finset.card_le_card (levelBox_plateau hn D hd hp)
      rw [Nat.card_Ioc] at hcard
      rw [swapNumber_factorization_apply hn D p, if_neg hpP]
      unfold addedAt
      omega
    · rw [Nat.factorization_eq_zero_of_not_prime d hp]
      exact Nat.zero_le _

/-- Exact formal data for a level swap.

    `m_shape`, `gain_level_domination`, and `loss_complete` are fields of the
    witness. The constructor derives `m_shape` and `loss_complete` from the
    raw swap data, and `gain_level_domination` from the bridge lemma above.
    None of these fields is an axiom. -/
structure LevelSwapCertificate (n : ℕ) where
  P : ℕ
  m : ℕ
  S : Finset ℕ
  q : ℕ → ℕ
  P_prime : Nat.Prime P
  P_dvd_n : P ∣ n
  P_largest : ∀ p : ℕ, Nat.Prime p → p ∣ n → p ≤ P
  P_exponent_one : n.factorization P = 1
  S_levels : ∀ k ∈ S, 2 ≤ k
  S_card_le_four : S.card ≤ 4
  q_prime : ∀ k ∈ S, Nat.Prime (q k)
  q_boundary :
    ∀ k ∈ S,
      (∀ p : ℕ, Nat.Prime p → p < q k → k ≤ n.factorization p) ∧
      (∀ p : ℕ, Nat.Prime p → q k ≤ p → n.factorization p < k)
  product_lt_P : (∏ k ∈ S, q k) < P
  m_eq : m = n / P * (∏ k ∈ S, q k)
  n_pos : 0 < n
  m_pos : 0 < m
  m_lt_n : m < n
  P_not_dvd_m : ¬ P ∣ m
  m_shape : RamanujanShape m.factorization
  gain_level_domination :
    ∀ d : ℕ, LevelBoxCondition n S d →
      ∀ k : ℕ, 1 ≤ k → c d k ≤ c m k
  loss_complete :
    ∀ d : ℕ, d ∣ n → IsHCN d → ¬ d ∣ m → P ∣ d

/-- Construct the proof-carrying certificate from the raw swap parameters.
Every field is proved. -/
noncomputable def buildLevelSwapCertificate {n : ℕ}
    (hn : IsHCN n) (D : LevelSwapData n) : LevelSwapCertificate n := by
  refine
    { P := D.P
      m := swapNumber D
      S := D.S
      q := D.q
      P_prime := D.P_prime
      P_dvd_n := D.P_dvd_n
      P_largest := D.P_largest
      P_exponent_one := D.P_exponent_one
      S_levels := D.S_levels
      S_card_le_four := D.S_card_le_four
      q_prime := D.q_prime
      q_boundary := D.q_boundary
      product_lt_P := D.product_lt_P
      m_eq := rfl
      n_pos := hn.1
      m_pos := swapNumber_pos hn D
      m_lt_n := swapNumber_lt hn D
      P_not_dvd_m := swapNumber_not_dvd_P hn D
      m_shape := swapNumber_ramanujanShape hn D
      gain_level_domination := swapNumber_gain_level_domination hn D
      loss_complete := ?_ }
  intro d hdn hd hdm
  exact swap_loss_complete hn D hdn hd hdm

/- The arithmetic bridge from the level-box inequalities to divisibility. -/
theorem gain_divides_swapped_number
    {n : ℕ}
    (C : LevelSwapCertificate n) {d : ℕ}
    (hd : LevelBoxCondition n C.S d) :
    d ∣ C.m := by
  have hd0 : d ≠ 0 := ne_of_gt hd.1.1
  have hm0 : C.m ≠ 0 := ne_of_gt C.m_pos
  have hshapeD : RamanujanShape d.factorization :=
    ramanujan_shape_of_hcn hd.1
  have hlevels : ∀ k : ℕ, 1 ≤ k → c d k ≤ c C.m k :=
    C.gain_level_domination d hd
  exact (lemma1_divisibility_iff_levels hd0 hm0 hshapeD C.m_shape).2 hlevels

/-- The gain region itself, before converting it to a finite set. -/
def gainSet {n : ℕ} (C : LevelSwapCertificate n) : Set ℕ :=
  {d | LevelBoxCondition n C.S d}

/-- The level-box domination certificate proves that every member of the
    *entire* level box divides `m`. Hence the raw level box is finite. -/
theorem gainSet_finite {n : ℕ}
    (C : LevelSwapCertificate n) : (gainSet C).Finite := by
  apply (C.m.divisors.finite_toSet).subset
  intro d hd
  have hdm : d ∣ C.m := gain_divides_swapped_number C hd
  simpa using (Nat.mem_divisors.mpr ⟨hdm, ne_of_gt C.m_pos⟩)

/-- The gain finset is the full level-box region, not merely those box
    elements which happen to divide `m` by construction. Its finiteness is
    supplied by `gain_level_domination` and Lemma 1. -/
noncomputable def gainDivisors {n : ℕ}
    (C : LevelSwapCertificate n) : Finset ℕ :=
  (gainSet_finite C).toFinset

@[simp]
theorem mem_gainDivisors
    {n : ℕ} (C : LevelSwapCertificate n) {d : ℕ} :
    d ∈ gainDivisors C ↔ LevelBoxCondition n C.S d := by
  simp [gainDivisors, gainSet]

noncomputable def lossDivisors {n : ℕ} (C : LevelSwapCertificate n) : Finset ℕ := by
  classical
  exact n.divisors.filter (fun d => IsHCN d ∧ C.P ∣ d)

/-! ## Finite-set accounting for Lemma 3 -/

theorem card_balance_of_swap
    {α : Type*} [DecidableEq α]
    (A B G L : Finset α)
    (hG : G ⊆ B \ A) (hL : L = A \ B) :
    A.card + G.card ≤ B.card + L.card := by
  have hA := Finset.card_sdiff_add_card_inter A B
  have hB := Finset.card_sdiff_add_card_inter B A
  rw [Finset.inter_comm B A] at hB
  have hGcard : G.card ≤ (B \ A).card := Finset.card_le_card hG
  subst hL
  omega

/-- Lemma 3, in its exact finite-count form:

    h(m) - h(n) >= gain - loss.

    The natural-number formulation avoids truncated subtraction. -/
theorem lemma3_level_swap_inequality
    {n : ℕ}
    (C : LevelSwapCertificate n) :
    h n + (gainDivisors C).card ≤
      h C.m + (lossDivisors C).card := by
  classical
  let A : Finset ℕ := hcnDivisors n
  let B : Finset ℕ := hcnDivisors C.m
  let G : Finset ℕ := gainDivisors C
  let L : Finset ℕ := lossDivisors C
  have hGsub : G ⊆ B \ A := by
    intro d hd
    have hbox : LevelBoxCondition n C.S d :=
      (mem_gainDivisors C).1 (by simpa [G] using hd)
    have hdm : d ∣ C.m := gain_divides_swapped_number C hbox
    have hdHCN : IsHCN d := hbox.1
    have hdnotn : ¬ d ∣ n := levelBox_not_dvd (ne_of_gt C.n_pos) hbox
    have hdB : d ∈ B := by
      exact (mem_hcnDivisors (ne_of_gt C.m_pos)).2 ⟨hdm, hdHCN⟩
    have hdnotA : d ∉ A := by
      intro hda
      have hda' : d ∣ n ∧ IsHCN d := (mem_hcnDivisors (ne_of_gt C.n_pos)).1 (by simpa [A] using hda)
      exact hdnotn hda'.1
    exact Finset.mem_sdiff.mpr ⟨by simpa [B] using hdB, hdnotA⟩
  have hLeq : L = A \ B := by
    ext d
    constructor
    · intro hd
      have hdL : d ∈ lossDivisors C := by simpa [L] using hd
      rcases Finset.mem_filter.mp hdL with ⟨hdn_mem, ⟨hdHCN, hPd⟩⟩
      have hdn : d ∣ n := (Nat.mem_divisors.mp hdn_mem).1
      have hdA : d ∈ A := (mem_hcnDivisors (ne_of_gt C.n_pos)).2 ⟨hdn, hdHCN⟩
      have hdnotB : d ∉ B := by
        intro hdB
        have hdm : d ∣ C.m :=
          ((mem_hcnDivisors (ne_of_gt C.m_pos)).1 (by simpa [B] using hdB)).1
        exact C.P_not_dvd_m (dvd_trans hPd hdm)
      exact Finset.mem_sdiff.mpr ⟨by simpa [A] using hdA, hdnotB⟩
    · intro hd
      rcases Finset.mem_sdiff.mp hd with ⟨hdA, hdnotB⟩
      have hA' : d ∣ n ∧ IsHCN d :=
        (mem_hcnDivisors (ne_of_gt C.n_pos)).1 (by simpa [A] using hdA)
      rcases hA' with ⟨hdn, hdHCN⟩
      have hnotm : ¬ d ∣ C.m := by
        intro hdm
        have hdB : d ∈ B := (mem_hcnDivisors (ne_of_gt C.m_pos)).2 ⟨hdm, hdHCN⟩
        exact hdnotB (by simpa [B] using hdB)
      have hPd := C.loss_complete d hdn hdHCN hnotm
      have hdn_mem : d ∈ n.divisors :=
        Nat.mem_divisors.mpr ⟨hdn, ne_of_gt C.n_pos⟩
      exact Finset.mem_filter.mpr ⟨hdn_mem, ⟨hdHCN, hPd⟩⟩
  change A.card + G.card ≤ B.card + L.card
  exact card_balance_of_swap A B G L hGsub hLeq

/-! ## Uniform level-box conjecture and conditional finiteness -/

/-- The uniform level-box conjecture, stated using only raw swap data.
For each sufficiently large HCN record, there are parameters `P`, `S`, and
`q` satisfying the arithmetic hypotheses above such that the raw swap
certificate built from them has no more lost HCN divisors than gained ones.
The inequality is deliberately non-strict: a tie already rules out an HNN. -/
def UniformLevelBoxConjecture : Prop :=
  ∀ (n : ℕ) (hlarge : 10 ^ 961 ≤ n) (hrecord : IsHCNRecord n),
    ∃ D : LevelSwapData n,
      (lossDivisors (buildLevelSwapCertificate hrecord.1 D)).card ≤
        (gainDivisors (buildLevelSwapCertificate hrecord.1 D)).card

/-- The genuinely conjectural statement: the uniform level-box conjecture.
It is formulated on raw swap data, not proof-carrying witnesses. Every
arithmetic input is proved above: this is the file's only `sorry`. -/
theorem uniform_level_box_conjecture : UniformLevelBoxConjecture := by
  sorry

/-- If every HCN record past `10^961` has a raw level swap with loss ≤ gain,
then every HUN is below `10^961`.  This is the bound needed to combine with
the exhaustive finite enumeration of the first 961 decimal digits. -/
theorem hun_bounded_of_uniform_level_box
    (huniform : UniformLevelBoxConjecture) :
    ∀ n : ℕ, IsHUN n → n < 10 ^ 961 := by
  intro n hn
  by_contra hnlarge
  have hlarge : 10 ^ 961 ≤ n := Nat.le_of_not_gt hnlarge
  have hrecord : IsHCNRecord n := hun_is_hcnRecord hn
  obtain ⟨D, hgain⟩ := huniform n hlarge hrecord
  let C := buildLevelSwapCertificate hrecord.1 D
  have hbalance := lemma3_level_swap_inequality C
  have hcompare : h n ≤ h C.m := by
    change (lossDivisors C).card ≤ (gainDivisors C).card at hgain
    omega
  have hrecordAgainstSwap := hn.2 C.m C.m_lt_n
  omega

/-- The fixed-bound consequence is literal finiteness of the set of HUNs. -/
theorem hun_finite_of_uniform_level_box
    (huniform : UniformLevelBoxConjecture) :
    {n : ℕ | IsHUN n}.Finite := by
  apply (Finset.finite_toSet (Finset.range (10 ^ 961))).subset
  intro n hn
  change IsHUN n at hn
  change n ∈ Finset.range (10 ^ 961)
  exact Finset.mem_range.mpr (hun_bounded_of_uniform_level_box huniform n hn)

/-- Eventual, unbounded-threshold form of the same swap conjecture. -/
def EventualUniformLevelBoxConjecture : Prop :=
  ∃ N : ℕ, ∀ (n : ℕ) (hlarge : N ≤ n) (hrecord : IsHCNRecord n),
    ∃ D : LevelSwapData n,
      (lossDivisors (buildLevelSwapCertificate hrecord.1 D)).card ≤
        (gainDivisors (buildLevelSwapCertificate hrecord.1 D)).card

/-- Finiteness does not depend on the numerical threshold `10^961`: any
uniform threshold `N` suffices. -/
theorem hun_finite_of_eventual_level_box
    (heventual : EventualUniformLevelBoxConjecture) :
    {n : ℕ | IsHUN n}.Finite := by
  obtain ⟨N, hN⟩ := heventual
  apply (Finset.finite_toSet (Finset.range N)).subset
  intro n hn
  change IsHUN n at hn
  change n ∈ Finset.range N
  by_contra hnot
  have hlarge : N ≤ n := Nat.le_of_not_gt (by
    intro hlt
    exact hnot (Finset.mem_range.mpr hlt))
  have hrecord : IsHCNRecord n := hun_is_hcnRecord hn
  obtain ⟨D, hgain⟩ := hN n hlarge hrecord
  let C := buildLevelSwapCertificate hrecord.1 D
  have hbalance := lemma3_level_swap_inequality C
  have hcompare : h n ≤ h C.m := by
    change (lossDivisors C).card ≤ (gainDivisors C).card at hgain
    omega
  have hrecordAgainstSwap := hn.2 C.m C.m_lt_n
  omega

end
end HUN
