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

There is exactly one `sorry`: the uniform level-box conjecture.

Two things are deliberately explicit rather than silently assumed:

1. `RamanujanShapeTheorem` is a parameter. Mathlib has `Nat.factorization`
   and the factorization/divisibility API, but does not currently provide the
   HCN predicate or Ramanujan's theorem about HCN exponent profiles.
2. A `LevelSwapCertificate` carries proof fields for the arithmetic bridge:
   the swapped profile is non-increasing, every profile in the level box is
   dominated by it (the plateau argument), and every old divisor lost by the
   swap contains P. These are certificate fields, not axioms or `sorry`s.
   The intended next formalization step is to construct them from the displayed
   q-boundary and product conditions.

The uniform conjecture below is therefore stated for *certified* swaps. It is
an exact formal statement about the gain region and loss set, but the witness
contains these proof obligations. To recover the unbundled research conjecture,
prove that the elementary swap data always generate such certificates.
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

/-- Ramanujan's HCN shape theorem, kept as an explicit theorem parameter.
    It is not currently supplied by Mathlib. -/
def RamanujanShapeTheorem : Prop :=
  ∀ n : ℕ, IsHCN n → RamanujanShape n.factorization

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
    lt_of_lt_of_le (lt_of_lt_of_le (by omega) hpk) (hpoint p)
  have hpb : p ∈ b.factorization.support := by
    simpa [Finsupp.mem_support_iff] using (ne_of_gt hbpos)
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

/-- Exact formal data for a level swap.

    `m_shape`, `gain_level_domination`, and `loss_complete` are proof
    obligations when constructing a certificate:
    * `m_shape`: the swap leaves a non-increasing exponent profile;
    * `gain_level_domination`: the plateau argument, in level-count form;
    * `loss_complete`: every old HCN divisor lost by the swap contains P.

    They are fields of the witness, not axioms or `sorry`s. -/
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

/- The arithmetic bridge from the level-box inequalities to divisibility. -/
theorem gain_divides_swapped_number
    (ram : RamanujanShapeTheorem) {n : ℕ}
    (C : LevelSwapCertificate n) {d : ℕ}
    (hd : LevelBoxCondition n C.S d) :
    d ∣ C.m := by
  have hd0 : d ≠ 0 := ne_of_gt hd.1.1
  have hm0 : C.m ≠ 0 := ne_of_gt C.m_pos
  have hshapeD : RamanujanShape d.factorization := ram d hd.1
  have hlevels : ∀ k : ℕ, 1 ≤ k → c d k ≤ c C.m k :=
    C.gain_level_domination d hd
  exact (lemma1_divisibility_iff_levels hd0 hm0 hshapeD C.m_shape).2 hlevels

/-- The gain region itself, before converting it to a finite set. -/
def gainSet {n : ℕ} (C : LevelSwapCertificate n) : Set ℕ :=
  {d | LevelBoxCondition n C.S d}

/-- The level-box domination certificate proves that every member of the
    *entire* level box divides `m`. Hence the raw level box is finite. -/
theorem gainSet_finite (ram : RamanujanShapeTheorem) {n : ℕ}
    (C : LevelSwapCertificate n) : (gainSet C).Finite := by
  apply (C.m.divisors.finite_toSet).subset
  intro d hd
  have hdm : d ∣ C.m := gain_divides_swapped_number ram C hd
  simpa using (Nat.mem_divisors.mpr ⟨hdm, ne_of_gt C.m_pos⟩)

/-- The gain finset is the full level-box region, not merely those box
    elements which happen to divide `m` by construction. Its finiteness is
    supplied by `gain_level_domination` and Lemma 1. -/
noncomputable def gainDivisors {n : ℕ}
    (ram : RamanujanShapeTheorem) (C : LevelSwapCertificate n) : Finset ℕ :=
  (gainSet_finite ram C).toFinset

@[simp]
theorem mem_gainDivisors (ram : RamanujanShapeTheorem)
    {n : ℕ} (C : LevelSwapCertificate n) {d : ℕ} :
    d ∈ gainDivisors ram C ↔ LevelBoxCondition n C.S d := by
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
  have hAset : A = (A \ B) ∪ (A ∩ B) := by
    ext x
    simp [and_left_comm, and_assoc]
  have hBset : B = (B \ A) ∪ (A ∩ B) := by
    ext x
    simp [and_left_comm, and_assoc]
  have hAdisj : Disjoint (A \ B) (A ∩ B) := by
    refine Finset.disjoint_left.mpr ?_
    intro x hx1 hx2
    exact (Finset.mem_sdiff.mp hx1).2 (Finset.mem_inter.mp hx2).2
  have hBdisj : Disjoint (B \ A) (A ∩ B) := by
    refine Finset.disjoint_left.mpr ?_
    intro x hx1 hx2
    exact (Finset.mem_sdiff.mp hx1).2 (Finset.mem_inter.mp hx2).1
  have hAcard : A.card = (A \ B).card + (A ∩ B).card := by
    rw [hAset, Finset.card_union_of_disjoint hAdisj]
  have hBcard : B.card = (B \ A).card + (A ∩ B).card := by
    rw [hBset, Finset.card_union_of_disjoint hBdisj]
  have hGcard : G.card ≤ (B \ A).card := Finset.card_le_card hG
  have hLcard : (A \ B).card = L.card := by rw [← hL]
  omega

/-- Lemma 3, in its exact finite-count form:

    h(m) - h(n) >= gain - loss.

    The natural-number formulation avoids truncated subtraction. -/
theorem lemma3_level_swap_inequality
    (ram : RamanujanShapeTheorem) {n : ℕ}
    (C : LevelSwapCertificate n) :
    h n + (gainDivisors ram C).card ≤
      h C.m + (lossDivisors C).card := by
  let A : Finset ℕ := hcnDivisors n
  let B : Finset ℕ := hcnDivisors C.m
  let G : Finset ℕ := gainDivisors ram C
  let L : Finset ℕ := lossDivisors C
  have hGsub : G ⊆ B \ A := by
    intro d hd
    have hbox : LevelBoxCondition n C.S d :=
      (mem_gainDivisors ram C).1 (by simpa [G] using hd)
    have hdm : d ∣ C.m := gain_divides_swapped_number ram C hbox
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

/-- Beyond 961 digits, every HCN `h`-record has a certified swap with
    strictly more gained than lost HCN divisors. The certificate allows at
    most four raised levels and records the exact q_k / P construction. -/
def UniformLevelBoxConjecture (ram : RamanujanShapeTheorem) : Prop :=
  ∀ n : ℕ, 10 ^ 961 ≤ n → IsHCNRecord n →
    ∃ C : LevelSwapCertificate n,
      (lossDivisors C).card < (gainDivisors ram C).card

/-- The sole admitted statement: the uniform level-box conjecture. -/
theorem uniform_level_box_conjecture
    (ram : RamanujanShapeTheorem) :
    UniformLevelBoxConjecture ram := by
  sorry

/-- Conditional theorem: assuming Ramanujan's HCN shape theorem and the
    uniform certified level-box conjecture, every HUN is below 10^961
    (hence has at most 961 decimal digits). -/
theorem hun_bounded_of_uniform_level_box
    (ram : RamanujanShapeTheorem)
    (huniform : UniformLevelBoxConjecture ram) :
    ∀ n : ℕ, IsHUN n → n < 10 ^ 961 := by
  intro n hn
  by_contra hnlarge
  have hlarge : 10 ^ 961 ≤ n := Nat.le_of_not_gt hnlarge
  have hrecord : IsHCNRecord n := hun_is_hcnRecord hn
  obtain ⟨C, hgain⟩ := huniform n hlarge hrecord
  have hbalance := lemma3_level_swap_inequality ram C
  have hstrict : h n < h C.m := by
    have hgain' : (lossDivisors C).card < (gainDivisors ram C).card := hgain
    omega
  have hrecordAgainstSwap := hn.2 C.m C.m_lt_n
  omega

/-- The conditional boundedness result is literal finiteness of the set of
    HUNs, since it is a subset of the finite initial segment `range 10^961`. -/
theorem hun_finite_of_uniform_level_box
    (ram : RamanujanShapeTheorem)
    (huniform : UniformLevelBoxConjecture ram) :
    {n : ℕ | IsHUN n}.Finite := by
  apply (Finset.finite_toSet (Finset.range (10 ^ 961))).subset
  intro n hn
  change IsHUN n at hn
  change n ∈ Finset.range (10 ^ 961)
  exact Finset.mem_range.mpr (hun_bounded_of_uniform_level_box ram huniform n hn)

end
end HUN
