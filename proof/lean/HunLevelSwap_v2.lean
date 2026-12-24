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
field is also proved from the raw swap data. One arithmetic bridge remains as
a named `sorry`: `swapNumber_gain_level_domination`, the level-box plateau
argument. The other `sorry` is the uniform level-box conjecture itself. No
arithmetic assumption is introduced as an `axiom`.

The uniform conjecture is stated using raw `LevelSwapData`, not a
proof-carrying certificate. A constructor builds the certificate from those
data; its one remaining proof obligation is isolated in the named bridge
lemma above.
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

/-- The natural number represented by a finite prime-exponent profile. -/
def profileNumber (f : ℕ →₀ ℕ) : ℕ :=
  f.prod (fun p e => p ^ e)

/-- Exchange the exponents at two prime coordinates. -/
def swappedProfile (f : ℕ →₀ ℕ) (p q : ℕ) : ℕ →₀ ℕ :=
  Finsupp.equivMapDomain (Equiv.swap p q) f

lemma divisorCount_eq_factorization_product {n : ℕ} (hn : n ≠ 0) :
    divisorCount n = n.factorization.prod (fun _ e => e + 1) := by
  rw [divisorCount, Nat.card_divisors hn, Finsupp.prod,
    Nat.support_factorization]

lemma swappedProfile_prime_support
    {f : ℕ →₀ ℕ} {p q : ℕ}
    (hp : Nat.Prime p) (hq : Nat.Prime q)
    (hf : ∀ r ∈ f.support, Nat.Prime r) :
    ∀ r ∈ (swappedProfile f p q).support, Nat.Prime r := by
  intro r hr
  change r ∈ Finset.map (Equiv.swap p q).toEmbedding f.support at hr
  rcases Finset.mem_map.mp hr with ⟨s, hs, hsr⟩
  have hsprime := hf s hs
  have hsr' : Equiv.swap p q s = r := hsr
  by_cases hsp : s = p
  · subst s
    simpa [Equiv.swap_apply_def] using hq
  · by_cases hsq : s = q
    · subst s
      simpa [Equiv.swap_apply_def] using hp
    · rw [← hsr']
      simpa [Equiv.swap_apply_def, hsp, hsq] using hsprime

lemma profileNumber_factorization
    {f : ℕ →₀ ℕ}
    (hf : ∀ p ∈ f.support, Nat.Prime p) :
    (profileNumber f).factorization = f := by
  exact Nat.factorization_prod_pow_eq_self hf

lemma divisorCount_profileNumber
    {f : ℕ →₀ ℕ}
    (hf : ∀ p ∈ f.support, Nat.Prime p) :
    divisorCount (profileNumber f) = f.prod (fun _ e => e + 1) := by
  have hpos : 0 < profileNumber f := by
    unfold profileNumber Finsupp.prod
    apply Finset.prod_pos
    intro p hp
    exact pow_pos (hf p hp).pos _
  rw [divisorCount_eq_factorization_product (ne_of_gt hpos),
    profileNumber_factorization hf]

lemma divisorCount_profileNumber_swap
    {f : ℕ →₀ ℕ} {p q : ℕ}
    (hp : Nat.Prime p) (hq : Nat.Prime q)
    (hf : ∀ r ∈ f.support, Nat.Prime r) :
    divisorCount (profileNumber (swappedProfile f p q)) =
      divisorCount (profileNumber f) := by
  have hf' := swappedProfile_prime_support hp hq hf
  rw [divisorCount_profileNumber hf', divisorCount_profileNumber hf]
  simpa [swappedProfile] using
    (Finsupp.prod_equivMapDomain (Equiv.swap p q) f (fun _ e => e + 1))

/-- Swapping two prime exponents in increasing prime order strictly decreases
    the represented integer whenever the later exponent is larger. -/
lemma profileNumber_swap_lt
    {f : ℕ →₀ ℕ} {p q : ℕ}
    (hp : Nat.Prime p) (hq : Nat.Prime q) (hpq : p < q)
    (hf : ∀ r ∈ f.support, Nat.Prime r)
    (hlt : f p < f q) :
    profileNumber (swappedProfile f p q) < profileNumber f := by
  classical
  let a := f p
  let b := f q
  let g : ℕ → ℕ → ℕ := fun x e => x ^ e
  let g' : ℕ → ℕ → ℕ := fun x e => (Equiv.swap p q x) ^ e
  let rprof := (f.erase q).erase p
  let R := rprof.prod g
  have hpne : p ≠ q := ne_of_lt hpq
  have hsplitQ := Finsupp.mul_prod_erase' f q g (by intro x; simp [g])
  have hsplitP := Finsupp.mul_prod_erase' (f.erase q) p g
    (by intro x; simp [g])
  have hsplitP' : p ^ a * R = (f.erase q).prod g := by
    simpa [g, R, a, rprof, Finsupp.erase_apply, hpne] using hsplitP
  have hN : profileNumber f = q ^ b * (p ^ a * R) := by
    calc
      profileNumber f = q ^ b * (f.erase q).prod g := by
        simpa [profileNumber, g, b] using hsplitQ.symm
      _ = q ^ b * (p ^ a * R) := by rw [hsplitP'.symm]
  have hswapQ := Finsupp.mul_prod_erase' f q g'
    (by intro x; simp [g'])
  have hswapP := Finsupp.mul_prod_erase' (f.erase q) p g'
    (by intro x; simp [g'])
  have hrest : rprof.prod g' = R := by
    unfold rprof R g' g Finsupp.prod
    apply Finset.prod_congr rfl
    intro x hx
    have hxv : ((f.erase q).erase p) x ≠ 0 :=
      Finsupp.mem_support_iff.mp hx
    have hxp : x ≠ p := by
      intro h
      subst x
      simp at hxv
    have hxq : x ≠ q := by
      intro h
      subst x
      simp [hpne] at hxv
    simp [Equiv.swap_apply_def, hxp, hxq]
  have hsplitSwapP' : q ^ a * rprof.prod g' = (f.erase q).prod g' := by
    simpa [g', a, rprof, Finsupp.erase_apply, hpne] using hswapP
  have hM : profileNumber (swappedProfile f p q) =
      p ^ b * (q ^ a * R) := by
    have hmap : profileNumber (swappedProfile f p q) = f.prod g' := by
      simpa [profileNumber, swappedProfile, g, g'] using
        (Finsupp.prod_equivMapDomain (Equiv.swap p q) f g)
    calc
      profileNumber (swappedProfile f p q) = f.prod g' := hmap
      _ = p ^ b * (f.erase q).prod g' := by
        simpa [g', b] using hswapQ.symm
      _ = p ^ b * (q ^ a * R) := by
        rw [hsplitSwapP'.symm, hrest]
  have hba : a + (b - a) = b := Nat.add_sub_of_le (Nat.le_of_lt hlt)
  have hdpos : b - a ≠ 0 := Nat.sub_ne_zero_of_lt hlt
  have hpow : p ^ (b - a) < q ^ (b - a) :=
    Nat.pow_lt_pow_left hpq hdpos
  have hbase : p ^ b * q ^ a < q ^ b * p ^ a := by
    calc
      p ^ b * q ^ a = (p ^ a * p ^ (b - a)) * q ^ a := by
        rw [← hba, pow_add]
      _ < (p ^ a * q ^ (b - a)) * q ^ a := by
        exact mul_lt_mul_of_pos_right
          (mul_lt_mul_of_pos_left hpow (pow_pos hp.pos a))
          (pow_pos hq.pos a)
      _ = q ^ b * p ^ a := by
        rw [← hba, pow_add]
        ac_rfl
  have hRpos : 0 < R := by
    unfold R rprof Finsupp.prod
    apply Finset.prod_pos
    intro x hx
    have hxv : ((f.erase q).erase p) x ≠ 0 :=
      Finsupp.mem_support_iff.mp hx
    have hxp : x ≠ p := by
      intro h
      subst x
      simp at hxv
    have hxq : x ≠ q := by
      intro h
      subst x
      simp [hpne] at hxv
    have hxf : f x ≠ 0 := by
      simpa [Finsupp.erase_apply, hxp, hxq] using hxv
    exact pow_pos (hf x (Finsupp.mem_support_iff.mpr hxf)).pos _
  calc
    profileNumber (swappedProfile f p q) = p ^ b * (q ^ a * R) := hM
    _ = (p ^ b * q ^ a) * R := by ac_rfl
    _ < (q ^ b * p ^ a) * R := mul_lt_mul_of_pos_right hbase hRpos
    _ = q ^ b * (p ^ a * R) := by ac_rfl
    _ = profileNumber f := hN.symm

/-- Exponent monotonicity for HCNs, proved by exchanging an inverted pair of
    prime exponents. -/
theorem ramanujan_shape_of_hcn {n : ℕ} (hn : IsHCN n) :
    RamanujanShape n.factorization := by
  rcases hn with ⟨hnpos, hmax⟩
  constructor
  · intro p hp
    rw [Nat.support_factorization] at hp
    exact Nat.prime_of_mem_primeFactors hp
  · intro p q hp hq hpq
    by_contra hnot
    have hlt : n.factorization p < n.factorization q := Nat.lt_of_not_ge hnot
    let m := profileNumber (swappedProfile n.factorization p q)
    have hnprod : profileNumber n.factorization = n := by
      simpa [profileNumber] using Nat.prod_factorization_pow_eq_self hnpos.ne'
    have hprofilePrime :
        ∀ r ∈ n.factorization.support, Nat.Prime r := by
      intro r hr
      rw [Nat.support_factorization] at hr
      exact Nat.prime_of_mem_primeFactors hr
    have hm_lt : m < n := by
      simpa [m, hnprod] using
        (profileNumber_swap_lt hp hq hpq hprofilePrime hlt)
    have hdiv' : divisorCount m =
        divisorCount (profileNumber n.factorization) := by
      simpa [m] using
        (divisorCount_profileNumber_swap hp hq hprofilePrime)
    have hdiv : divisorCount m = divisorCount n := by
      simpa [hnprod] using hdiv'
    have hstrict := hmax m hm_lt
    omega

/-- The no-skipped-prime consequence of exponent monotonicity: every prime
    below a prime divisor of an HCN also divides that HCN. -/
theorem ramanujan_no_skipped_prime {n p q : ℕ}
    (hn : IsHCN n) (hp : Nat.Prime p) (hq : Nat.Prime q)
    (hpq : p ≤ q) (hqdiv : q ∣ n) : p ∣ n := by
  have hshape := ramanujan_shape_of_hcn hn
  have hqexp : 1 ≤ n.factorization q :=
    (Nat.Prime.dvd_iff_one_le_factorization hq hn.1.1.ne').mp hqdiv
  have hpexp : 1 ≤ n.factorization p :=
    le_trans hqexp (hshape.2 p q hp hq hpq)
  exact (Nat.Prime.dvd_iff_one_le_factorization hp hn.1.1.ne').mpr hpexp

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
  · exact Nat.le_of_dvd hn.1.1 D.P_dvd_n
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
  simp [addedProfile, addedAt, Finsupp.single_apply]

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
    simp only [Finset.mem_filter, Finset.not_mem_empty]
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
  simp [addedProfile_apply]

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
    (Nat.factorization_le_iff_dvd (ne_of_gt hd.1.1)
      (ne_of_gt hn.1.1)).2 hdn
  have hfacdm : d.factorization ≤ (swapNumber D).factorization := by
    rw [Finsupp.le_def]
    intro p
    by_cases hp : p = D.P
    · subst p
      rw [swapNumber_factorization_at_P hn D,
        Nat.factorization_eq_zero_of_not_dvd hP]
    · rw [swapNumber_factorization_apply hn D p]
      simp only [if_neg hp, addedAt]
      omega
  have hddivm : d ∣ swapNumber D :=
    (Nat.factorization_le_iff_dvd (ne_of_gt hd.1.1)
      (ne_of_gt (swapNumber_pos hn D))).1 hfacdm
  exact hdm hddivm

/-- The selected levels whose boundary prime is `r` fit into the integer
interval between the old exponents at `r` and at any earlier prime `p`. -/
lemma addedAt_le_exponent_gap {n : ℕ} (D : LevelSwapData n)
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
      simpa [hqr] using hbelow p hp hpr
    exact Finset.mem_Ioc.mpr ⟨hlo, hhi⟩
  have hcard := Finset.card_le_card hsub
  have hcardIoc : (Finset.Ioc (n.factorization r) (n.factorization p)).card =
      n.factorization p - n.factorization r := by
    simp
  have hcard' : addedAt D r ≤ n.factorization p - n.factorization r := by
    simpa [T, addedAt, hcardIoc] using hcard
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
            simp only [Finset.mem_filter, Finset.not_mem_empty]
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
          have hgap := addedAt_le_exponent_gap D hp hq hpq'
          have hpneP : p ≠ D.P := ne_of_lt (lt_trans hpq' hqltP)
          rw [swapNumber_factorization_apply hn D q,
            swapNumber_factorization_apply hn D p]
          simp only [if_neg hqP, if_neg hpneP]
          omega

/-- **Unfinished arithmetic bridge lemma (the only bridge `sorry`).**
The plateau argument for a raw swap: if a gain-box HCN exceeds `n` at level
`k`, monotonicity of its own levels forces every intermediate level between
the old exponent of `q_k` and `k` into `T`; the boundary prime is the same
throughout this plateau, so the swap adds enough copies of `q_k`. The level-1
inequality follows because the removed largest prime is the only support
prime lost. No additional mathematical hypothesis is intended; this is a Lean
proof still to be completed. -/
theorem swapNumber_gain_level_domination {n : ℕ} (hn : IsHCN n)
    (D : LevelSwapData n) :
    ∀ d : ℕ, LevelBoxCondition n D.S d →
      ∀ k : ℕ, 1 ≤ k → c d k ≤ c (swapNumber D) k := by
  sorry

/-- Exact formal data for a level swap.

    `m_shape`, `gain_level_domination`, and `loss_complete` are fields of the
    witness. The constructor derives `m_shape` and `loss_complete` from the
    raw swap data; `gain_level_domination` is the remaining named bridge lemma.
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
The only unfinished part of this constructor is the separately named
`swapNumber_gain_level_domination` plateau lemma. -/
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
      n_pos := hn.1.1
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
    {n : ℕ}
    (C : LevelSwapCertificate n) :
    h n + (gainDivisors C).card ≤
      h C.m + (lossDivisors C).card := by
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
It is formulated on raw swap data, not proof-carrying witnesses. Its only
unproved arithmetic inputs are the two separately named bridge lemmas above. -/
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
