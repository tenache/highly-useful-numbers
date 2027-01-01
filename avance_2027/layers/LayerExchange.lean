module
public import Mathlib

/-!
Standalone proof of the stalk interpolation and exclusion tests for Thomas.
Adapted from Hunlean/HunV2.lean and Hunlean/Stalk.lean.
Includes the exponent-ordering argument credited below, under Apache-2.0.
This file makes no claim that there is a last HUN.
-/

public section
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
        add_apply, Finsupp.tsub_apply]
    have hm_p : m.factorization p = b := by
      rw [hm_fac p, hq.factorization_pow, hp.factorization_pow]
      simp only [Finsupp.single_apply, hpq.ne, ↓reduceIte]
      omega
    have hm_q : m.factorization q = a := by
      rw [hm_fac q, hq.factorization_pow, hp.factorization_pow]
      simp only [Finsupp.single_apply, hpq.ne', ↓reduceIte]
      omega
    have hm_other : ∀ r, r ≠ p → r ≠ q → m.factorization r = n.factorization r := by
      intro r hrp hrq
      rw [hm_fac r, hq.factorization_pow, hp.factorization_pow]
      simp only [Finsupp.single_apply, hrq, hrp, ↓reduceIte]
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


end
end HUN


/-!
# Interpolation of highly composite numbers along a level

The endpoints can certify an entire stalk, at *any* exponent.
See also next_hun/night7/FAMILIES.md, Lemma R (the first level).
Only the definitions, divisor formula and Ramanujan shape from HunV2 are used.
-/

namespace HUN.Stalk

lemma tau_pos {n : ℕ} (hn : 0 < n) : 0 < divisorCount n :=
  Finset.card_pos.mpr ⟨1, Nat.mem_divisors.mpr ⟨one_dvd n, hn.ne'⟩⟩

/-- Adding the same factor gives a greater relative increase in divisor count
on the side with smaller exponents at the affected primes. -/
theorem diminishingReturns {a b d : ℕ} (ha : a ≠ 0) (hb : b ≠ 0) (hd : d ≠ 0)
    (h : ∀ p ∈ d.primeFactors, a.factorization p ≤ b.factorization p) :
    divisorCount (b*d) * divisorCount a ≤ divisorCount (a*d) * divisorCount b := by
  let S := ((b*d).primeFactors ∪ a.primeFactors) ∪ ((a*d).primeFactors ∪ b.primeFactors)
  have h₁ : (b*d).primeFactors ⊆ S := Finset.subset_union_left.trans Finset.subset_union_left
  have h₂ : a.primeFactors ⊆ S := Finset.subset_union_right.trans Finset.subset_union_left
  have h₃ : (a*d).primeFactors ⊆ S := Finset.subset_union_left.trans Finset.subset_union_right
  have h₄ : b.primeFactors ⊆ S := Finset.subset_union_right.trans Finset.subset_union_right
  rw [divisorCount_eq_prod_of_primeFactors_subset (mul_ne_zero hb hd) h₁,
      divisorCount_eq_prod_of_primeFactors_subset ha h₂,
      divisorCount_eq_prod_of_primeFactors_subset (mul_ne_zero ha hd) h₃,
      divisorCount_eq_prod_of_primeFactors_subset hb h₄,
      ← Finset.prod_mul_distrib, ← Finset.prod_mul_distrib]
  refine Finset.prod_le_prod ?_
  intro p _
  simp only [Nat.factorization_mul hb hd, Nat.factorization_mul ha hd, add_apply]
  by_cases hp : d.factorization p = 0
  · rw [hp]; exact le_of_eq (by ring)
  · have hm : p ∈ d.primeFactors := by
      rw [← Nat.support_factorization]
      exact Finsupp.mem_support_iff.mpr hp
    have := Nat.mul_le_mul_right (d.factorization p) (h p hm)
    nlinarith

/-- If a positive number fails the record test, an earlier record witnesses it. -/
lemma earlier {n : ℕ} (hn : 0 < n) (h : ¬ IsHCN n) :
    ∃ w < n, IsHCN w ∧ divisorCount n ≤ divisorCount w := by
  classical
  have hex : ∃ w, divisorCount n ≤ divisorCount w := ⟨n, le_rfl⟩
  let w := Nat.find hex
  have hw : divisorCount n ≤ divisorCount w := Nat.find_spec hex
  have hw₀ : 0 < w := by
    by_contra! hz
    have : w = 0 := by omega
    have hp := (tau_pos hn).trans_le hw
    simp [this, divisorCount] at hp
  have hrec : IsHCN w :=
    ⟨hw₀, fun z hz => lt_of_lt_of_le (lt_of_not_ge (Nat.find_min hex hz)) hw⟩
  have hle : w ≤ n := Nat.find_min' hex le_rfl
  exact ⟨w, hle.lt_of_ne (fun he => h (he ▸ hrec)), hrec, hw⟩

/-- Interpolate between two records. The primes added before the middle
come first, and their exponents at the middle exceed those of the later
primes by at most one. For a usual stalk these exponents are 1 and 0.
The two multipliers need not be squarefree or coprime. -/
theorem interpolate {a d e : ℕ} (left : IsHCN a) (right : IsHCN (a*d*e))
    (order : ∀ p ∈ d.primeFactors, ∀ q ∈ e.primeFactors, p ≤ q)
    (gap : ∀ p ∈ d.primeFactors, ∀ q ∈ e.primeFactors,
      (a*d).factorization p ≤ (a*d).factorization q + 1) :
    IsHCN (a*d) := by
  have hd : d ≠ 0 := by intro hz; have := right.1; simp [hz] at this
  have he : e ≠ 0 := by intro hz; have := right.1; simp [hz] at this
  have hn := mul_pos left.1 (Nat.pos_of_ne_zero hd)
  by_contra fail
  obtain ⟨w, hlt, hw, hcount⟩ := earlier hn fail
  by_cases full : ∀ p ∈ d.primeFactors, (a*d).factorization p ≤ w.factorization p
  · have hdw : d ∣ w := by
      rw [← Nat.factorization_le_iff_dvd hd hw.1.ne', Finsupp.le_def]
      intro p
      by_cases hp : d.factorization p = 0
      · exact hp ▸ Nat.zero_le _
      · have hm : p ∈ d.primeFactors := by
          rw [← Nat.support_factorization]
          exact Finsupp.mem_support_iff.mpr hp
        have := full p hm
        rw [Nat.factorization_mul left.1.ne' hd, add_apply] at this
        omega
    obtain ⟨b, hb⟩ := hdw
    rw [mul_comm] at hb
    subst w
    have hb₀ : b ≠ 0 := by intro hz; have := hw.1; simp [hz] at this
    have hba : b < a := lt_of_mul_lt_mul_right hlt (Nat.zero_le _)
    have hcmp := diminishingReturns left.1.ne' hb₀ hd (by
      intro p hp
      have := full p hp
      simp only [Nat.factorization_mul left.1.ne' hd, Nat.factorization_mul hb₀ hd,
        add_apply] at this
      omega)
    exact (not_lt_of_ge hcmp) (calc
      divisorCount (a*d) * divisorCount b < divisorCount (a*d) * divisorCount a :=
        Nat.mul_lt_mul_of_pos_left (left.2 b hba) (tau_pos hn)
      _ ≤ _ := Nat.mul_le_mul_right _ hcount)
  · push Not at full
    obtain ⟨p, hp, hdef⟩ := full
    have hcmp := diminishingReturns hw.1.ne' hn.ne' he (by
      intro q hq
      have hanti := (ramanujan_shape_of_hcn hw).2 p q (Nat.prime_of_mem_primeFactors hp)
        (Nat.prime_of_mem_primeFactors hq) (order p hp q hq)
      have := gap p hp q hq
      omega)
    have hstrict := right.2 (w*e) (Nat.mul_lt_mul_of_pos_right hlt (Nat.pos_of_ne_zero he))
    exact (not_lt_of_ge hcmp) (calc
      divisorCount (w*e) * divisorCount (a*d) < divisorCount (a*d*e) * divisorCount (a*d) :=
        Nat.mul_lt_mul_of_pos_right hstrict (tau_pos hn)
      _ ≤ _ := Nat.mul_le_mul_left _ hcount)



/-- Two endpoints certify a whole chain of distinct HCN divisors.
Each of the new primes starts with the same exponent k in a. -/
theorem chain {a k : ℕ} (left : IsHCN a) (S : Finset ℕ)
    (pr : ∀ p ∈ S, Nat.Prime p)
    (level : ∀ p ∈ S, a.factorization p = k)
    (right : IsHCN (a * ∏ p ∈ S, p)) :
    ∃ G : Finset ℕ, G.card = S.card + 1 ∧
      ∀ x ∈ G, IsHCN x ∧ a ∣ x ∧ x ∣ (a * ∏ p ∈ S, p) := by
  induction S using Finset.induction_on_max with
  | empty =>
    refine ⟨{a}, by simp, ?_⟩
    intro x hx
    obtain rfl := Finset.mem_singleton.mp hx
    exact ⟨left, dvd_refl _, by simp⟩
  | insert p S hmax ih =>
    have hp : p ∉ S := fun h => (hmax _ h).false
    have pp := pr p (Finset.mem_insert_self _ _)
    have ps : ∀ q ∈ S, Nat.Prime q := fun q h => pr q (Finset.mem_insert_of_mem h)
    have ls : ∀ q ∈ S, a.factorization q = k :=
      fun q h => level q (Finset.mem_insert_of_mem h)
    have lp := level p (Finset.mem_insert_self _ _)
    rw [Finset.prod_insert hp, mul_comm p, ← mul_assoc] at right ⊢
    let d := ∏ q ∈ S, q
    have hd : d ≠ 0 := Finset.prod_ne_zero_iff.mpr fun q h => (ps q h).ne_zero
    have hdS : d.primeFactors = S := Nat.primeFactors_prod ps
    have sq : Squarefree d := by
      have hh := Nat.squarefree_prod_primeFactors d
      rwa [hdS] at hh
    have mid : IsHCN (a*d) := by
      apply interpolate left right
      · rw [hdS, pp.primeFactors]
        intro q hq t ht
        rw [Finset.mem_singleton.mp ht]
        exact (hmax q hq).le
      · rw [hdS, pp.primeFactors]
        intro q hq t ht
        rw [Finset.mem_singleton.mp ht, Nat.factorization_mul left.1.ne' hd,
          add_apply, add_apply, ls q hq, lp]
        have := sq.natFactorization_le_one q
        omega
    obtain ⟨G, hc, hg⟩ := ih ps ls mid
    have fresh : a*d*p ∉ G := by
      intro hx
      have hle : a*d*p ≤ a*d := Nat.le_of_dvd mid.1 (hg _ hx).2.2
      exact (lt_irrefl (a*d)) ((show a*d < a*d*p from
        by simpa using Nat.mul_lt_mul_of_pos_left pp.one_lt mid.1).trans_le hle)
    refine ⟨insert (a*d*p) G, ?_, ?_⟩
    · rw [Finset.card_insert_of_notMem fresh, Finset.card_insert_of_notMem hp, hc]
    intro x hx
    rcases Finset.mem_insert.mp hx with he | h
    · subst x
      exact ⟨right, dvd_mul_of_dvd_left (dvd_mul_right a d) p, dvd_refl _⟩
    · obtain ⟨h₁,h₂,h₃⟩ := hg x h
      exact ⟨h₁,h₂,dvd_mul_of_dvd_left h₃ p⟩

/-- A sufficient test against *any* smaller positive rival m.
Only the two ends of the winning chain require HCN proofs. -/
theorem exclude {a k m n : ℕ} (left : IsHCN a) (S : Finset ℕ)
    (pr : ∀ p ∈ S, Nat.Prime p)
    (level : ∀ p ∈ S, a.factorization p = k)
    (right : IsHCN (a * ∏ p ∈ S, p))
    (hm : 0 < m) (hlt : m < n) (missing : ¬ a ∣ n)
    (fits : (a * ∏ p ∈ S, p) ∣ m)
    (loss : (hcnDivisors n \ hcnDivisors m).card ≤ S.card + 1) :
    ¬ IsHUN n := by
  intro hn
  obtain ⟨G, hc, hg⟩ := chain left S pr level right
  have gain : G ⊆ hcnDivisors m \ hcnDivisors n := by
    intro x hx
    obtain ⟨h₁,h₂,h₃⟩ := hg x hx
    exact Finset.mem_sdiff.mpr ⟨(mem_hcnDivisors hm.ne').mpr ⟨h₃.trans fits,h₁⟩,
      fun h => missing (h₂.trans ((mem_hcnDivisors hn.1.1.ne').mp h).1)⟩
  have bal := card_balance_of_swap (hcnDivisors n) (hcnDivisors m) G _ gain rfl
  have hrec := hn.2 m hlt
  unfold h at hrec
  omega

/-- Combine disjoint divisor intervals. The condition on different indices
is automatic for first-level stalks with different repeated prime patterns. -/
theorem excludeMany {ι : Type} (I : Finset ι) (a k : ι → ℕ) (S : ι → Finset ℕ)
    {m n : ℕ} (hm : 0 < m) (hlt : m < n)
    (left : ∀ i ∈ I, IsHCN (a i))
    (pr : ∀ i ∈ I, ∀ p ∈ S i, Nat.Prime p)
    (level : ∀ i ∈ I, ∀ p ∈ S i, (a i).factorization p = k i)
    (right : ∀ i ∈ I, IsHCN (a i * ∏ p ∈ S i, p))
    (missing : ∀ i ∈ I, ¬ a i ∣ n)
    (fits : ∀ i ∈ I, (a i * ∏ p ∈ S i, p) ∣ m)
    (sep : ∀ i ∈ I, ∀ j ∈ I, i ≠ j →
      ¬ a i ∣ (a j * ∏ p ∈ S j, p) ∨ ¬ a j ∣ (a i * ∏ p ∈ S i, p))
    (loss : (hcnDivisors n \ hcnDivisors m).card ≤ ∑ i ∈ I, ((S i).card + 1)) :
    ¬ IsHUN n := by
  classical
  intro hn
  have witnesses : ∀ i ∈ I, ∃ G : Finset ℕ, G.card = (S i).card + 1 ∧
      ∀ x ∈ G, IsHCN x ∧ a i ∣ x ∧ x ∣ (a i * ∏ p ∈ S i, p) :=
    fun i hi => chain (left i hi) (S i) (pr i hi) (level i hi) (right i hi)
  choose! G hsize hmem using witnesses
  have disj : (↑I : Set ι).PairwiseDisjoint G := by
    intro i hi j hj hij
    apply Finset.disjoint_left.mpr
    intro x hxi hxj
    obtain ⟨_,di,ei⟩ := hmem i hi x hxi
    obtain ⟨_,dj,ej⟩ := hmem j hj x hxj
    exact (sep i hi j hj hij).elim (fun h => h (di.trans ej)) (fun h => h (dj.trans ei))
  have gain : I.biUnion G ⊆ hcnDivisors m \ hcnDivisors n := by
    intro x hx
    obtain ⟨i,hi,hx'⟩ := Finset.mem_biUnion.mp hx
    obtain ⟨hx₁,hx₂,hx₃⟩ := hmem i hi x hx'
    exact Finset.mem_sdiff.mpr ⟨(mem_hcnDivisors hm.ne').mpr ⟨hx₃.trans (fits i hi),hx₁⟩,
      fun h => missing i hi (hx₂.trans ((mem_hcnDivisors hn.1.1.ne').mp h).1)⟩
  have bal := card_balance_of_swap (hcnDivisors n) (hcnDivisors m) _ _ gain rfl
  rw [Finset.card_biUnion disj, Finset.sum_congr rfl hsize] at bal
  have hrec := hn.2 m hlt
  unfold h at hrec
  omega


/-! ## The last twig and the surviving stalks -/

/-- The exponents in d / rad(d). This label ignores every first copy. -/
def repeats (d : ℕ) : ℕ → ℕ := fun p => d.factorization p - 1

/-- Two champions on the same stalk at the same final prime coincide. -/
theorem sameTip {x y P : ℕ} (hx : IsHCN x) (hy : IsHCN y) (hp : P.Prime)
    (px : P ∣ x) (py : P ∣ y)
    (tx : ∀ q : ℕ, q.Prime → q ∣ x → q ≤ P)
    (ty : ∀ q : ℕ, q.Prime → q ∣ y → q ≤ P)
    (h : repeats x = repeats y) : x = y := by
  have eq : ∀ q, x.factorization q = y.factorization q := by
    intro q
    by_cases hq : q.Prime
    · by_cases le : q ≤ P
      · have ax := (ramanujan_shape_of_hcn hx).2 q P hq hp le
        have ay := (ramanujan_shape_of_hcn hy).2 q P hq hp le
        have bx := (hp.dvd_iff_one_le_factorization hx.1.ne').mp px
        have by' := (hp.dvd_iff_one_le_factorization hy.1.ne').mp py
        have hh := congrFun h q
        unfold repeats at hh
        omega
      · rw [Nat.factorization_eq_zero_of_not_dvd (show ¬ q ∣ x from fun d => le (tx q hq d)),
            Nat.factorization_eq_zero_of_not_dvd (show ¬ q ∣ y from fun d => le (ty q hq d))]
    · rw [Nat.factorization_eq_zero_of_not_prime x hq, Nat.factorization_eq_zero_of_not_prime y hq]
  apply Nat.dvd_antisymm
  · exact (Nat.factorization_le_iff_dvd hx.1.ne' hy.1.ne').mp
      (Finsupp.le_def.mpr fun q => (eq q).le)
  · exact (Nat.factorization_le_iff_dvd hy.1.ne' hx.1.ne').mp
      (Finsupp.le_def.mpr fun q => (eq q).ge)

/-- Stalks with an HCN divisor of n at the P step. -/
noncomputable def active (n P : ℕ) : Finset (ℕ → ℕ) := by
  classical
  exact ((hcnDivisors n).filter (fun x => P ∣ x)).image repeats

/-- Replacing the last prime P by any positive integer u < P loses exactly
one HCN per fitting stalk at P, independently of the graft u. -/
theorem oneLossPerStalk {t P u : ℕ} (ht : 0 < t) (hp : P.Prime)
    (single : ¬ P ∣ t) (top : ∀ q : ℕ, q.Prime → q ∣ t*P → q ≤ P)
    (hu : 0 < u) (small : u < P) :
    (hcnDivisors (t*P) \ hcnDivisors (t*u)).card = (active (t*P) P).card := by
  classical
  have hn := (mul_pos ht hp.pos).ne'
  have hm := (mul_pos ht hu).ne'
  have key : hcnDivisors (t*P) \ hcnDivisors (t*u) =
      (hcnDivisors (t*P)).filter (fun x => P ∣ x) := by
    ext x
    rw [Finset.mem_sdiff, Finset.mem_filter, mem_hcnDivisors hn, mem_hcnDivisors hm]
    constructor
    · rintro ⟨⟨d,hx⟩,miss⟩
      refine ⟨⟨d,hx⟩, ?_⟩
      by_contra absent
      have cop := (hp.coprime_iff_not_dvd.mpr absent).symm
      have xt : x ∣ t := cop.dvd_of_dvd_mul_right d
      exact miss ⟨dvd_mul_of_dvd_left xt u, hx⟩
    · rintro ⟨hx,px⟩
      refine ⟨hx, fun hm' => ?_⟩
      have pu := (hp.dvd_mul.mp (px.trans hm'.1)).resolve_left single
      exact (not_le_of_gt small) (Nat.le_of_dvd hu pu)
  rw [key, active]
  symm
  apply Finset.card_image_of_injOn
  intro x hx y hy he
  obtain ⟨dx,px⟩ := Finset.mem_filter.mp hx
  obtain ⟨dy,py⟩ := Finset.mem_filter.mp hy
  obtain ⟨xdiv,xh⟩ := (mem_hcnDivisors hn).mp dx
  obtain ⟨ydiv,yh⟩ := (mem_hcnDivisors hn).mp dy
  exact sameTip xh yh hp px py (fun q hq d => top q hq (d.trans xdiv))
    (fun q hq d => top q hq (d.trans ydiv)) he

/-- Attaching only fresh primes does not change the repeated part. -/
lemma repeats_graft {a : ℕ} (ha : 0 < a) (S : Finset ℕ)
    (pr : ∀ p ∈ S, Nat.Prime p) (fresh : ∀ p ∈ S, a.factorization p = 0) :
    repeats (a * ∏ p ∈ S, p) = repeats a := by
  let d := ∏ p ∈ S, p
  have hd : d ≠ 0 := Finset.prod_ne_zero_iff.mpr fun q h => (pr q h).ne_zero
  have hdS : d.primeFactors = S := Nat.primeFactors_prod pr
  have sq : Squarefree d := by
    have hh := Nat.squarefree_prod_primeFactors d
    rwa [hdS] at hh
  funext p
  change (a*d).factorization p - 1 = a.factorization p - 1
  rw [Nat.factorization_mul ha.ne' hd, add_apply]
  by_cases h : d.factorization p = 0
  · simp [h]
  · have hm : p ∈ d.primeFactors := by
      rw [← Nat.support_factorization]
      exact Finsupp.mem_support_iff.mpr h
    rw [hdS] at hm
    have := sq.natFactorization_le_one p
    rw [fresh p hm]
    omega

lemma repeats_mono {a b : ℕ} (ha : 0 < a) (hb : 0 < b) (d : a ∣ b) :
    repeats a ≤ repeats b := by
  intro p
  have le := Finsupp.le_def.mp ((Nat.factorization_le_iff_dvd ha.ne' hb.ne').mpr d) p
  exact Nat.sub_le_sub_right le 1

/-- Endpoint test stated entirely in stalks. Count the fitting stalks at P
once. To refute the double record it suffices to find disjoint winning stalks
whose combined lengths meet that count. -/
theorem stalkTest {ι : Type} (I : Finset ι) (a : ι → ℕ) (S : ι → Finset ℕ)
    {t P u : ℕ} (ht : 0 < t) (hp : P.Prime)
    (single : ¬ P ∣ t) (top : ∀ q : ℕ, q.Prime → q ∣ t*P → q ≤ P)
    (hu : 0 < u) (small : u < P)
    (left : ∀ i ∈ I, IsHCN (a i))
    (pr : ∀ i ∈ I, ∀ p ∈ S i, Nat.Prime p)
    (fresh : ∀ i ∈ I, ∀ p ∈ S i, (a i).factorization p = 0)
    (right : ∀ i ∈ I, IsHCN (a i * ∏ p ∈ S i, p))
    (missing : ∀ i ∈ I, ¬ a i ∣ t*P)
    (fits : ∀ i ∈ I, (a i * ∏ p ∈ S i, p) ∣ t*u)
    (distinct : ∀ i ∈ I, ∀ j ∈ I, i ≠ j → repeats (a i) ≠ repeats (a j))
    (enough : (active (t*P) P).card ≤ ∑ i ∈ I, ((S i).card + 1)) :
    ¬ IsHUN (t*P) := by
  refine excludeMany I a (fun _ => 0) S (mul_pos ht hu)
    (Nat.mul_lt_mul_of_pos_left small ht) left pr fresh right missing fits ?_ ?_
  · intro i hi j hj hij
    by_contra! h
    have h₁ := repeats_mono (left i hi).1 (right j hj).1 h.1
    have h₂ := repeats_mono (left j hj).1 (right i hi).1 h.2
    rw [repeats_graft (left j hj).1 (S j) (pr j hj) (fresh j hj)] at h₁
    rw [repeats_graft (left i hi).1 (S i) (pr i hi) (fresh i hi)] at h₂
    exact distinct i hi j hj hij (le_antisymm h₁ h₂)
  · rw [oneLossPerStalk ht hp single top hu small]
    exact enough


/-! ## A single choice of graft and winning stalks for a whole branch -/

/-- The new factors of a later node are larger primes than the old tip.
They cannot repair the missing divisibility of a divisor of the old rival. -/
theorem oldGainPersists {t P u D x : ℕ}
    (top : ∀ q : ℕ, q.Prime → q ∣ t*P → q ≤ P)
    (hu : 0 < u) (small : u < P)
    (newPrimes : ∀ q : ℕ, q.Prime → q ∣ D → P < q)
    (fits : x ∣ t*u) (missing : ¬ x ∣ t*P) :
    ¬ x ∣ t*P*D := by
  have cop : Nat.Coprime (t*u) D := by
    refine Nat.coprime_of_dvd ?_
    intro q hq hdiv hd
    have big := newPrimes q hq hd
    rcases hq.dvd_mul.mp hdiv with left | right
    · exact (not_le_of_gt big) (top q hq (dvd_mul_of_dvd_left left P))
    · exact (not_le_of_gt (small.trans big)) (Nat.le_of_dvd hu right)
  exact fun h => missing ((Nat.Coprime.of_dvd_left fits cop).dvd_of_dvd_mul_right h)

/-- Fix the winners once, at the beginning of a target stalk. At any later
node the only numerical test left is the ceiling on the active losses.
D = 1 is allowed, so the first node is covered by the same theorem.
The target nodes themselves do not have to be HCN. -/
theorem wholeStalk {ι : Type} (I : Finset ι) (a : ι → ℕ) (S : ι → Finset ℕ)
    {t P u : ℕ} (hp : P.Prime)
    (top : ∀ q : ℕ, q.Prime → q ∣ t*P → q ≤ P)
    (hu : 0 < u) (small : u < P)
    (left : ∀ i ∈ I, IsHCN (a i))
    (pr : ∀ i ∈ I, ∀ p ∈ S i, Nat.Prime p)
    (fresh : ∀ i ∈ I, ∀ p ∈ S i, (a i).factorization p = 0)
    (right : ∀ i ∈ I, IsHCN (a i * ∏ p ∈ S i, p))
    (missing : ∀ i ∈ I, ¬ a i ∣ t*P)
    (fits : ∀ i ∈ I, (a i * ∏ p ∈ S i, p) ∣ t*u)
    (distinct : ∀ i ∈ I, ∀ j ∈ I, i ≠ j → repeats (a i) ≠ repeats (a j)) :
    ∀ T Q D : ℕ, (T*Q = t*P*D) → (∀ q : ℕ, q.Prime → q ∣ D → P < q) →
      Q.Prime → (¬ Q ∣ T) → (∀ q : ℕ, q.Prime → q ∣ T*Q → q ≤ Q) →
      (active (T*Q) Q).card ≤ ∑ i ∈ I, ((S i).card + 1) →
      ¬ IsHUN (T*Q) := by
  intro T Q D he newPrimes hQ single last enough
  have pd : P ∣ T*Q := by
    rw [he]
    exact dvd_mul_of_dvd_left (dvd_mul_left P t) D
  have pq := last P hp pd
  have htT : t ∣ T := by
    have htprod : t ∣ T*Q := by
      rw [he]
      exact dvd_mul_of_dvd_left (dvd_mul_right t P) D
    have hnq : ¬ Q ∣ t := by
      intro hd
      rcases eq_or_lt_of_le pq with heq | lt
      · have htP : t*Q ∣ T*Q := by
          rw [he, heq]
          exact dvd_mul_right _ _
        exact single (hd.trans (Nat.dvd_of_mul_dvd_mul_right hQ.pos htP))
      · exact (not_le_of_gt lt) (top Q hQ (dvd_mul_of_dvd_left hd P))
    exact (hQ.coprime_iff_not_dvd.mpr hnq).symm.dvd_of_dvd_mul_right htprod
  have hT : 0 < T := by
    by_contra! hz
    have hz' : T = 0 := by omega
    exact single (by rw [hz']; exact dvd_zero _)
  refine stalkTest I a S hT hQ single last hu (small.trans_le pq) left pr fresh right
    ?_ ?_ distinct enough
  · intro i hi
    rw [he]
    exact oldGainPersists top hu small newPrimes
      ((dvd_mul_right (a i) _).trans (fits i hi)) (missing i hi)
  · intro i hi
    exact (fits i hi).trans (Nat.mul_dvd_mul htT (dvd_refl u))

#print axioms oldGainPersists
#print axioms wholeStalk

/-! ## A record test for the repeated part of a candidate -/

/-- Compare multiples of a fixed base by their divisor counts. -/
def BaseRecord (A F : ℕ) : Prop :=
  0 < F ∧ ∀ v : ℕ, v < F → divisorCount (A*v) < divisorCount (A*F)

/-- Extending the base by any factor coprime to the record multiplier
preserves the record, even when the rival multiplier shares new primes. -/
theorem extendBase {A F D : ℕ} (hA : 0 < A) (hD : 0 < D)
    (cop : Nat.Coprime D F) (hr : BaseRecord A F) :
    BaseRecord (A*D) F := by
  refine ⟨hr.1, ?_⟩
  intro v hv
  rcases Nat.eq_zero_or_pos v with rfl | vp
  · have := tau_pos (mul_pos (mul_pos hA hD) hr.1)
    simpa [divisorCount] using this
  have cmp := diminishingReturns hA.ne' (mul_pos hA vp).ne' hD.ne' (by
    intro p _
    rw [Nat.factorization_mul hA.ne' vp.ne', add_apply]
    omega)
  have eqDir := diminishingReturns (mul_pos hA hr.1).ne' hA.ne' hD.ne' (by
    intro p hp
    have nd : ¬ p ∣ F := by
      intro pd
      obtain ⟨pp,dp,_⟩ := Nat.mem_primeFactors.mp hp
      have hh := Nat.dvd_gcd dp pd
      rw [cop.gcd_eq_one] at hh
      exact pp.ne_one (Nat.eq_one_of_dvd_one hh)
    rw [Nat.factorization_mul hA.ne' hr.1.ne', add_apply,
        Nat.factorization_eq_zero_of_not_dvd nd, add_zero])
  have strict : divisorCount (A*v*D) * divisorCount A <
      divisorCount (A*F*D) * divisorCount A :=
    cmp.trans_lt ((Nat.mul_lt_mul_of_pos_left (hr.2 v hv)
      (tau_pos (mul_pos hA hD))).trans_le eqDir)
  rw [mul_right_comm A D v, mul_right_comm A D F]
  exact lt_of_mul_lt_mul_right strict (Nat.zero_le _)

/-- Start at a full HCN, strip a chosen base and freely adjoin more base
primes outside the residual multiplier. In particular A can be the
primorial of the support and D any product of larger primes. -/
theorem repeatRecord {A F D : ℕ} (h : IsHCN (A*F)) (hD : 0 < D)
    (cop : Nat.Coprime D F) : BaseRecord (A*D) F := by
  have ha : 0 < A := Nat.pos_of_ne_zero (by
    intro h0
    have := h.1
    simp [h0] at this)
  have hf : 0 < F := Nat.pos_of_ne_zero (by
    intro h0
    have := h.1
    simp [h0] at this)
  exact extendBase ha hD cop ⟨hf,fun v hv => h.2 _ (Nat.mul_lt_mul_of_pos_left hv ha)⟩

#print axioms extendBase
#print axioms repeatRecord


/-! ## Exact cost of a bundle of repeated prime copies -/

/-- The divisor count ratio for adding one copy of a prime, with
denominators cleared. -/
theorem tauStep {n p : ℕ} (hn : 0 < n) (hp : p.Prime) :
    divisorCount (n*p) * (n.factorization p + 1) =
      divisorCount n * (n.factorization p + 2) := by
  let U := insert p (n.primeFactors ∪ (n*p).primeFactors)
  have h₁ : n.primeFactors ⊆ U :=
    Finset.subset_union_left.trans (Finset.subset_insert _ _)
  have h₂ : (n*p).primeFactors ⊆ U :=
    Finset.subset_union_right.trans (Finset.subset_insert _ _)
  have pm : p ∈ U := Finset.mem_insert_self _ _
  rw [divisorCount_eq_prod_of_primeFactors_subset (mul_pos hn hp.pos).ne' h₂,
      divisorCount_eq_prod_of_primeFactors_subset hn.ne' h₁,
      ← Finset.mul_prod_erase U _ pm,
      ← Finset.mul_prod_erase U (fun q => n.factorization q + 1) pm]
  have rest : (∏ q ∈ U.erase p, ((n*p).factorization q + 1)) =
      ∏ q ∈ U.erase p, (n.factorization q + 1) := by
    refine Finset.prod_congr rfl fun q hq => ?_
    have ne := (Finset.mem_erase.mp hq).1
    simp [Nat.factorization_mul hn.ne' hp.ne_zero, hp.factorization, ne]
  rw [rest, Nat.factorization_mul hn.ne' hp.ne_zero, add_apply, hp.factorization_self]
  ring

/-- Adding j distinct primes already present to at least height k−1
multiplies the divisor count by at most ((k+1)/k)^j. -/
theorem repeatCost {n k : ℕ} (hn : 0 < n) (S : Finset ℕ)
    (pr : ∀ p ∈ S, Nat.Prime p) (height : ∀ p ∈ S, k ≤ n.factorization p + 1) :
    divisorCount (n * ∏ p ∈ S, p) * k^S.card ≤ divisorCount n * (k+1)^S.card := by
  induction S using Finset.induction_on with
  | empty => simp
  | @insert p S hp ih =>
    have pp := pr p (Finset.mem_insert_self _ _)
    have ps : ∀ q ∈ S, Nat.Prime q := fun q h => pr q (Finset.mem_insert_of_mem h)
    have prev := ih ps (fun q h => height q (Finset.mem_insert_of_mem h))
    let z := n * ∏ q ∈ S, q
    have hz : 0 < z := mul_pos hn (Finset.prod_pos fun q h => (ps q h).pos)
    have le : k ≤ z.factorization p + 1 := by
      have sub : n ∣ z := dvd_mul_right _ _
      have h := Finsupp.le_def.mp ((Nat.factorization_le_iff_dvd hn.ne' hz.ne').mpr sub) p
      have := height p (Finset.mem_insert_self _ _)
      omega
    have one : divisorCount (z*p) * k ≤ divisorCount z * (k+1) := by
      apply le_of_mul_le_mul_right _ (show 0 < z.factorization p + 1 from Nat.succ_pos _)
      calc
        _ = divisorCount (z*p) * (z.factorization p + 1) * k := by ring
        _ = divisorCount z * ((z.factorization p + 2) * k) := by rw [tauStep hz pp, mul_assoc]
        _ ≤ divisorCount z * ((k+1) * (z.factorization p + 1)) :=
          Nat.mul_le_mul_left _ (by nlinarith)
        _ = _ := by ring
    rw [Finset.prod_insert hp, mul_comm p, ← mul_assoc, Finset.card_insert_of_notMem hp,
        pow_succ, pow_succ]
    change divisorCount (z*p) * _ ≤ _
    calc
      _ = divisorCount (z*p) * k * k^S.card := by ring
      _ ≤ divisorCount z * (k+1) * k^S.card := Nat.mul_le_mul_right _ one
      _ = divisorCount z * k^S.card * (k+1) := by ring
      _ ≤ _ := by rw [← mul_assoc]; exact Nat.mul_le_mul_right _ prev

/-- Fresh primes exactly double the count, independently of the starting base. -/
theorem freshCost {n : ℕ} (hn : 0 < n) (T : Finset ℕ)
    (pr : ∀ p ∈ T, Nat.Prime p) (fresh : ∀ p ∈ T, ¬ p ∣ n) :
    divisorCount (n * ∏ p ∈ T, p) = divisorCount n * 2^T.card := by
  induction T using Finset.induction_on with
  | empty => simp
  | @insert p T hp ih =>
    have pp := pr p (Finset.mem_insert_self _ _)
    have pt : ∀ q ∈ T, Nat.Prime q := fun q h => pr q (Finset.mem_insert_of_mem h)
    have prev := ih pt (fun q h => fresh q (Finset.mem_insert_of_mem h))
    let d := ∏ q ∈ T, q
    have hd : 0 < d := Finset.prod_pos fun q h => (pt q h).pos
    have nd : ¬ p ∣ n*d := by
      intro h
      have pd := (pp.dvd_mul.mp h).resolve_left (fresh p (Finset.mem_insert_self _ _))
      have mem : p ∈ d.primeFactors := Nat.mem_primeFactors.mpr ⟨pp,pd,hd.ne'⟩
      have heq : d.primeFactors = T := Nat.primeFactors_prod pt
      exact hp (heq ▸ mem)
    have step := tauStep (mul_pos hn hd) pp
    rw [Nat.factorization_eq_zero_of_not_dvd nd, zero_add, zero_add, mul_one] at step
    rw [Finset.prod_insert hp, mul_comm p, ← mul_assoc, Finset.card_insert_of_notMem hp, pow_succ,
        step, ← mul_assoc, prev]

/-- At a record, any bundle of repeated copies must cost no more than
any bundle of fresh primes that matches its divisor gain. -/
theorem bundleBound {n k : ℕ} (hk : 0 < k) (S T : Finset ℕ)
    (record : IsHCN (n * ∏ p ∈ S, p))
    (ps : ∀ p ∈ S, Nat.Prime p) (pt : ∀ q ∈ T, Nat.Prime q)
    (height : ∀ p ∈ S, k ≤ n.factorization p + 1)
    (fresh : ∀ q ∈ T, ¬ q ∣ n)
    (score : (k+1)^S.card ≤ 2^T.card * k^S.card) :
    (∏ p ∈ S, p) ≤ ∏ q ∈ T, q := by
  have hn : 0 < n := Nat.pos_of_ne_zero (by
    intro hz; have := record.1; simp [hz] at this)
  by_contra! h
  have cmp := record.2 _ (Nat.mul_lt_mul_of_pos_left h hn)
  have bad := Nat.mul_lt_mul_of_pos_right cmp (pow_pos hk S.card)
  rw [freshCost hn T pt fresh, mul_assoc] at bad
  exact bad.not_ge ((repeatCost hn S ps height).trans (Nat.mul_le_mul_left _ score))

#print axioms tauStep
#print axioms repeatCost
#print axioms freshCost
#print axioms bundleBound

/-! ## LCM certificates for the second record

The convention here counts 1. Adding 1 to an HCN family leaves its LCM
unchanged. Hence the prefix criterion of night7/LEMMA_B.md uses exactly
the same LCM with its alternative convention of excluding 1.
-/

/-- A smaller common multiple supports at least as many HCN divisors
as the number of different HCNs used to form it. -/
theorem lcmScore (S : Finset ℕ) (records : ∀ d ∈ S, IsHCN d) :
    S.card ≤ h (S.lcm id) := by
  have pos : S.lcm id ≠ 0 :=
    Finset.lcm_ne_zero_iff.mpr fun d hd => (records d hd).1.ne'
  apply Finset.card_le_card
  intro d hd
  exact (mem_hcnDivisors pos).mpr ⟨Finset.dvd_lcm (f := id) hd, records d hd⟩

/-- Prefix test, also valid for an arbitrary collection of HCNs. -/
theorem lcmTest {n : ℕ} (S : Finset ℕ) (records : ∀ d ∈ S, IsHCN d)
    (enough : h n ≤ S.card) (smaller : S.lcm id < n) : ¬ IsHUN n :=
  fun hn => (hn.2 _ smaller).not_ge (enough.trans (lcmScore S records))

/-- The window formulation. In a prefix S count the misses, then
compare them to all HCN divisors outside S. Equality suffices. -/
theorem lcmWindow {n : ℕ} (S : Finset ℕ) (records : ∀ d ∈ S, IsHCN d)
    (enough : (hcnDivisors n \ S).card ≤ (S \ hcnDivisors n).card)
    (smaller : S.lcm id < n) : ¬ IsHUN n := by
  apply lcmTest S records _ smaller
  have bal := card_balance_of_swap (hcnDivisors n) S (S \ hcnDivisors n) _ (by exact le_rfl) rfl
  unfold h
  omega

/-- An exact characterization. Testing just the initial segment is
sufficient to exclude a candidate. Allowing every family of exactly
h(n) HCNs makes the criterion necessary as well. -/
theorem recordIffMinLcm {n : ℕ} (hn : IsHCN n) :
    IsHUN n ↔ ∀ S : Finset ℕ, (∀ d ∈ S, IsHCN d) → S.card = h n → n ≤ S.lcm id := by
  constructor
  · intro hu S hs size
    exact le_of_not_gt (fun lt => lcmTest S hs size.ge lt hu)
  · intro test
    refine ⟨hn, ?_⟩
    intro m lt
    rcases Nat.eq_zero_or_pos m with rfl | hm
    · have hp : 0 < h n :=
        Finset.card_pos.mpr ⟨n,(mem_hcnDivisors hn.1.ne').mpr ⟨dvd_refl n,hn⟩⟩
      have hz : h 0 = 0 := by simp [h, hcnDivisors]
      rwa [hz]
    · by_contra! hle
      obtain ⟨S,sub,size⟩ := Finset.exists_subset_card_eq
        (show h n ≤ (hcnDivisors m).card from hle)
      have good : ∀ d ∈ S, d ∣ m ∧ IsHCN d :=
        fun d hd => (mem_hcnDivisors hm.ne').mp (sub hd)
      have div : S.lcm id ∣ m := Finset.lcm_dvd fun d hd => (good d hd).1
      exact lt.not_ge ((test S (fun d hd => (good d hd).2) size).trans (Nat.le_of_dvd hm div))

#print axioms lcmScore
#print axioms lcmTest
#print axioms lcmWindow
#print axioms recordIffMinLcm

/-! ## Testing one replacement with a divisor histogram -/

/-- The missing factor for d after a deletion leaves t. -/
theorem residualDvd {t d u : ℕ} (ht : 0 < t) :
    d ∣ t*u ↔ d / Nat.gcd d t ∣ u := by
  have pos : 0 < Nat.gcd d t := Nat.gcd_pos_of_pos_right d ht
  have cop : Nat.Coprime (d / Nat.gcd d t) (t / Nat.gcd d t) :=
    Nat.coprime_div_gcd_div_gcd pos
  conv_rhs =>
    rw [← cop.dvd_mul_left, ← Nat.mul_dvd_mul_iff_left pos, Nat.mul_div_cancel' (Nat.gcd_dvd_left d t),
        ← mul_assoc, Nat.mul_div_cancel' (Nat.gcd_dvd_right d t)]

/-- Count by residual factors in a fixed prefix, including the boundary
u = q. For each d the only test that still depends on u is divisibility. -/
theorem residualScore {t q u : ℕ} (ht : 0 < t) (hu : 0 < u) (le : u ≤ q)
    (D : Finset ℕ) (prefixSpec : ∀ d, d ∈ D ↔ IsHCN d ∧ d ≤ t*q) :
    h (t*u) = (D.filter (fun d => d / Nat.gcd d t ∣ u)).card := by
  have pos := mul_pos ht hu
  unfold h
  congr 1
  ext d
  rw [mem_hcnDivisors pos.ne', Finset.mem_filter, prefixSpec, ← residualDvd ht]
  exact ⟨fun h => ⟨⟨h.2,(Nat.le_of_dvd pos h.1).trans (Nat.mul_le_mul_left _ le)⟩,h.1⟩,
    fun h => ⟨h.2,h.1.1⟩⟩

/-- A replacement by a smaller multiplier rules out a double record.
The deleted factor q may be repeated or even composite. -/
theorem residualTest {t q u : ℕ} (ht : 0 < t) (hu : 0 < u) (lt : u < q)
    (D : Finset ℕ) (prefixSpec : ∀ d, d ∈ D ↔ IsHCN d ∧ d ≤ t*q)
    (enough : (D.filter (fun d => d / Nat.gcd d t ∣ q)).card ≤
      (D.filter (fun d => d / Nat.gcd d t ∣ u)).card) : ¬ IsHUN (t*q) := by
  intro hn
  have hlt := hn.2 (t*u) (Nat.mul_lt_mul_of_pos_left lt ht)
  rw [residualScore ht hu lt.le D prefixSpec,
      residualScore ht (hu.trans lt) le_rfl D prefixSpec] at hlt
  exact hlt.not_ge enough

#print axioms residualDvd
#print axioms residualScore
#print axioms residualTest

/-!
## A certificate by complete support layers
All sets here include 1 when the cutoff permits it.
The numerical tables suppress 1 in both counts.
-/

/-- All HCN up to B with at most r distinct primes. -/
noncomputable def layers (B r : ℕ) : Finset ℕ := by
  classical
  exact (Finset.range (B+1)).filter (fun d => IsHCN d ∧ d.primeFactors.card ≤ r)

theorem mem_layers {B r d : ℕ} :
    d ∈ layers B r ↔ d ≤ B ∧ IsHCN d ∧ d.primeFactors.card ≤ r := by
  classical
  simp [layers]

/-- Every HCN divisor lies in the support prefix, regardless of the order
of HCN in neighbouring layers. -/
theorem layersContain {B r n : ℕ} (hn : 0 < n) (hb : n ≤ B)
    (hr : n.primeFactors.card ≤ r) : hcnDivisors n ⊆ layers B r := by
  intro d hd
  obtain ⟨div,rec⟩ := (mem_hcnDivisors hn.ne').mp hd
  exact mem_layers.mpr ⟨(Nat.le_of_dvd hn div).trans hb,rec,
    (Finset.card_le_card (Nat.primeFactors_mono div hn.ne')).trans hr⟩

/-- All occurrences of a missing factor can be subtracted at once.
This also applies to a prime power whose prime already divides n. -/
theorem missingCount {B r n u : ℕ} (hn : 0 < n) (hb : n ≤ B)
    (hr : n.primeFactors.card ≤ r) (missing : ¬ u ∣ n) :
    h n + ((layers B r).filter (fun x => u ∣ x)).card ≤ (layers B r).card := by
  have dis : Disjoint (hcnDivisors n) ((layers B r).filter (fun x => u ∣ x)) := by
    refine Finset.disjoint_left.mpr ?_
    intro d hd hd'
    exact missing ((Finset.mem_filter.mp hd').2.trans ((mem_hcnDivisors hn.ne').mp hd).1)
  unfold h
  rw [← Finset.card_union_of_disjoint dis]
  exact Finset.card_le_card (Finset.union_subset (layersContain hn hb hr) (Finset.filter_subset _ _))

/-- The factor may be chosen at an earlier tip a. One count certifies
all later tips r for which the size and last-layer bounds hold. -/
theorem layerTest {B r a s n u : ℕ} (hb : n ≤ B) (hr : n.primeFactors.card ≤ r)
    (early : a ≤ r) (missing : ¬ u ∣ n)
    (size : (layers B s).lcm id < n)
    (frequency : (layers B r).card ≤
        (layers B s).card + ((layers B a).filter (fun x => u ∣ x)).card) :
    ¬ IsHUN n := by
  intro hu
  have mm := missingCount hu.1.1 hb hr missing
  have sub : layers B a ⊆ layers B r := by
    intro d hd
    obtain ⟨b,hc,ha⟩ := mem_layers.mp hd
    exact mem_layers.mpr ⟨b,hc,ha.trans early⟩
  have le : ((layers B a).filter (fun x => u ∣ x)).card ≤
      ((layers B r).filter (fun x => u ∣ x)).card :=
    Finset.card_le_card (Finset.filter_subset_filter _ sub)
  exact lcmTest (layers B s) (fun d hd => (mem_layers.mp hd).2.1) (by omega) size hu

/-- Conditional only. Any eventual supply of these certificates proves
finiteness. No size threshold or asymptotic frequency is assumed elsewhere. -/
theorem finiteOfLayerTest (N : ℕ)
    (supply : ∀ n : ℕ, N ≤ n → IsHCN n →
      ∃ B a s u : ℕ, n ≤ B ∧ a ≤ n.primeFactors.card ∧ (¬ u ∣ n) ∧
        (layers B s).lcm id < n ∧
        (layers B n.primeFactors.card).card ≤
          (layers B s).card + ((layers B a).filter (fun x => u ∣ x)).card) :
    Set.Finite {n : ℕ | IsHUN n} := by
  refine (Set.finite_Iio N).subset ?_
  intro n hn
  change IsHUN n at hn
  change n < N
  by_contra! h
  obtain ⟨B,a,s,u,hb,ha,miss,size,freq⟩ := supply n h hn.1
  exact layerTest hb le_rfl ha miss size freq hn

#print axioms layersContain
#print axioms missingCount
#print axioms layerTest
#print axioms finiteOfLayerTest
/-!
## A two-sided price bound using two separate supports
-/

/-- Adding one copy on each of j primes whose original exponents
are at most k-1 increases the divisor count by a factor at least
((k+1)/k)^j. -/
theorem growCost {n k : ℕ} (hn : 0 < n) (S : Finset ℕ)
    (pr : ∀ p ∈ S, Nat.Prime p) (low : ∀ p ∈ S, n.factorization p + 1 ≤ k) :
    divisorCount n * (k+1)^S.card ≤ divisorCount (n * ∏ p ∈ S, p) * k^S.card := by
  induction S using Finset.induction_on with
  | empty => simp
  | @insert p S hp ih =>
    have pp := pr p (Finset.mem_insert_self _ _)
    have ps : ∀ q ∈ S, Nat.Prime q := fun q h => pr q (Finset.mem_insert_of_mem h)
    have prev := ih ps (fun q h => low q (Finset.mem_insert_of_mem h))
    let d := ∏ q ∈ S, q
    have hd : 0 < d := Finset.prod_pos fun q h => (ps q h).pos
    have nd : ¬ p ∣ d := by
      intro pd
      have mem : p ∈ d.primeFactors := Nat.mem_primeFactors.mpr ⟨pp,pd,hd.ne'⟩
      have heq : d.primeFactors = S := Nat.primeFactors_prod ps
      exact hp (heq ▸ mem)
    have le : (n*d).factorization p + 1 ≤ k := by
      rw [Nat.factorization_mul hn.ne' hd.ne', add_apply, Nat.factorization_eq_zero_of_not_dvd nd,
          add_zero]
      exact low p (Finset.mem_insert_self _ _)
    have one : divisorCount (n*d) * (k+1) ≤ divisorCount (n*d*p) * k := by
      apply le_of_mul_le_mul_right _ (show 0 < (n*d).factorization p + 1 from Nat.succ_pos _)
      calc
        _ = divisorCount (n*d) * ((k+1)*((n*d).factorization p + 1)) := by ring
        _ ≤ divisorCount (n*d) * (((n*d).factorization p + 2)*k) :=
          Nat.mul_le_mul_left _ (by nlinarith)
        _ = divisorCount (n*d*p) * ((n*d).factorization p + 1) * k := by
          rw [tauStep (mul_pos hn hd) pp, mul_assoc]
        _ = _ := by ring
    rw [Finset.prod_insert hp, mul_comm p, ← mul_assoc, Finset.card_insert_of_notMem hp,
        pow_succ, pow_succ, ← mul_assoc]
    calc
      _ ≤ divisorCount (n*d) * k^S.card * (k+1) := Nat.mul_le_mul_right _ prev
      _ = divisorCount (n*d) * (k+1) * k^S.card := by ring
      _ ≤ divisorCount (n*d*p) * k * k^S.card := Nat.mul_le_mul_right _ one
      _ = _ := by change _ = divisorCount (n*d*p) * _; ring

/-- Deleting h distinct prime copies costs at most 2^h in divisor score.
If the new low copies recover that, they must cost at least as much. -/
theorem reverseBundle {n k : ℕ} (hk : 0 < k) (U T : Finset ℕ)
    (record : IsHCN (n * ∏ p ∈ T, p))
    (pu : ∀ p ∈ U, Nat.Prime p) (pt : ∀ p ∈ T, Nat.Prime p)
    (low : ∀ p ∈ U, n.factorization p + 1 ≤ k)
    (score : 2^T.card * k^U.card ≤ (k+1)^U.card) :
    (∏ p ∈ T, p) ≤ ∏ p ∈ U, p := by
  have hn : 0 < n := Nat.pos_of_ne_zero (by
    intro hz; have := record.1; simp [hz] at this)
  have old := repeatCost (k:=1) hn T pt (fun p _ => Nat.succ_pos _)
  rw [one_pow, mul_one] at old
  by_contra! h
  have cmp := record.2 _ (Nat.mul_lt_mul_of_pos_left h hn)
  have bad := Nat.mul_lt_mul_of_pos_right cmp (pow_pos hk U.card)
  exact bad.not_ge (calc
    _ ≤ divisorCount n * 2^T.card * k^U.card := Nat.mul_le_mul_right _ old
    _ = divisorCount n * (2^T.card * k^U.card) := by ring
    _ ≤ _ := (Nat.mul_le_mul_left _ score).trans (growCost hn U pu low))

/-- The lower support sells high copies D against fresh primes G, and
the upper support buys low copies U against removed primes T. A single
separator Q is enough. No prime-gap estimate occurs here. -/
theorem separatedBundles {m n k Q A B : ℕ} (hk : 0 < k) (hQ : 1 ≤ Q)
    (D G U T : Finset ℕ)
    (left : IsHCN (m * ∏ p ∈ D, p)) (right : IsHCN (n * ∏ p ∈ T, p))
    (pd : ∀ p ∈ D, Nat.Prime p) (pg : ∀ p ∈ G, Nat.Prime p)
    (pu : ∀ p ∈ U, Nat.Prime p) (pt : ∀ p ∈ T, Nat.Prime p)
    (high : ∀ p ∈ D, k ≤ m.factorization p + 1) (fresh : ∀ p ∈ G, ¬ p ∣ m)
    (low : ∀ p ∈ U, n.factorization p + 1 ≤ k)
    (equal : D.card = U.card) (rounding : G.card ≤ T.card + 1)
    (sell : (k+1)^D.card ≤ 2^G.card * k^D.card)
    (buy : 2^T.card * k^U.card ≤ (k+1)^U.card)
    (da : ∀ p ∈ D, A ≤ p) (ub : ∀ p ∈ U, p ≤ B)
    (gq : ∀ p ∈ G, p ≤ Q) (tq : ∀ p ∈ T, Q ≤ p) :
    A^D.card ≤ Q^G.card ∧ A^D.card ≤ Q * B^D.card := by
  have leftBound : A^D.card ≤ Q^G.card := calc
    _ = ∏ _p ∈ D, A := by simp
    _ ≤ ∏ p ∈ D, p := Finset.prod_le_prod da
    _ ≤ ∏ p ∈ G, p := bundleBound hk D G left pd pg high fresh sell
    _ ≤ ∏ _p ∈ G, Q := Finset.prod_le_prod gq
    _ = _ := by simp
  have rightBound : Q^T.card ≤ B^D.card := calc
    _ = ∏ _p ∈ T, Q := by simp
    _ ≤ ∏ p ∈ T, p := Finset.prod_le_prod tq
    _ ≤ ∏ p ∈ U, p := reverseBundle hk U T right pu pt low buy
    _ ≤ ∏ _p ∈ U, B := Finset.prod_le_prod ub
    _ = _ := by simp [equal]
  refine ⟨leftBound,leftBound.trans ?_⟩
  calc
    _ ≤ Q^(T.card+1) := Nat.pow_le_pow_right hQ rounding
    _ = Q * Q^T.card := by rw [pow_succ, mul_comm]
    _ ≤ _ := Nat.mul_le_mul_left _ rightBound

/-- Integer Bernoulli inequality, with denominators cleared. -/
lemma bernoulliNat (B t l : ℕ) :
    (B+l*t) * B^l ≤ B * (B+t)^l := by
  induction l with
  | zero => simp
  | succ l ih =>
    calc
      _ ≤ (B+l*t) * B^l * (B+t) := by
        rw [pow_succ]
        nlinarith [Nat.zero_le (l*t*t*B^l)]
      _ ≤ B * (B+t)^l * (B+t) := Nat.mul_le_mul_right _ ih
      _ = _ := by rw [pow_succ, mul_assoc]

/-- At binary length L, j = L*l copies suffice when A ≤ l*j.
Then the two endpoint primes differ by less than j. -/
theorem endpointGap {A B Q L l : ℕ} (pos : 0 < B) (bits : Q < 2^L)
    (cap : A ≤ l*(L*l)) (ratio : A^(L*l) ≤ Q * B^(L*l)) :
    A < B + L*l := by
  by_contra! h
  have base : 2 * B^l ≤ A^l := by
    apply le_of_mul_le_mul_left _ pos
    calc
      _ = (B+B)*B^l := by ring
      _ ≤ (B+l*(L*l))*B^l := by
        have hle : B ≤ l*(L*l) := by omega
        exact Nat.mul_le_mul_right _ (Nat.add_le_add_left hle _)
      _ ≤ _ := (bernoulliNat B (L*l) l).trans (Nat.mul_le_mul_left _ (Nat.pow_le_pow_left h l))
  have lift := Nat.pow_le_pow_left base L
  rw [mul_pow, ← pow_mul, ← pow_mul, Nat.mul_comm l L] at lift
  exact (Nat.mul_lt_mul_of_pos_right bits (pow_pos pos (L*l))).not_ge (lift.trans ratio)

#print axioms growCost
#print axioms reverseBundle
#print axioms separatedBundles
#print axioms bernoulliNat
#print axioms endpointGap
/-- Eliminate the separate numerical cap on the high endpoint by
taking H to bound the number of fresh primes per block of L copies. -/
theorem dyadicEndpoint {A B Q L l g H : ℕ} (pos : 0 < B) (bits : Q < 2^L)
    (copies : 0 < L*l) (round : g ≤ l*H) (choose : 2^H ≤ L*l*l)
    (sell : A^(L*l) ≤ Q^g) (ratio : A^(L*l) ≤ Q * B^(L*l)) :
    A < B + L*l := by
  apply endpointGap pos bits _ ratio
  have hp : A^(L*l) ≤ (2^H)^(L*l) := calc
    _ ≤ Q^g := sell
    _ ≤ (2^L)^g := Nat.pow_le_pow_left bits.le _
    _ ≤ (2^L)^(l*H) := Nat.pow_le_pow_right (by positivity) round
    _ = _ := by rw [← pow_mul, ← pow_mul]; congr 1; ring
  have he : A ≤ 2^H := le_of_not_gt fun h =>
    hp.not_gt (Nat.pow_lt_pow_left h copies.ne')
  rw [Nat.mul_comm l]
  exact he.trans choose

/-- Turn an endpoint comparison into a bound for one level.
The hypothesis prices is needed only if the two bundles fit with a gap. -/
theorem widthDifference {a b j : ℕ} (jpos : 0 < j) (p : ℕ → ℕ)
    (spacing : ∀ i t, i ≤ t → p i + (t-i) ≤ p t)
    (prices : a + 2*j ≤ b → p (b-j+1) < p (a+j) + j) : b < a + 3*j := by
  by_cases large : a + 2*j ≤ b
  · have := spacing (a+j) (b-j+1) (by omega)
    have := prices large
    omega
  · omega

#print axioms dyadicEndpoint
#print axioms widthDifference

#print axioms sameTip
#print axioms oneLossPerStalk
#print axioms stalkTest

#print axioms excludeMany
#print axioms interpolate
#print axioms chain
#print axioms exclude

/-- A cheaper base with at least the same divisor count rules out every
multiple of b that avoids the fresh factors in t. -/
theorem sale {a b t n : ℕ} (hn : IsHCN n) (ha : 0 < a) (lt : a < b)
    (ht : t ≠ 0) (cost : a ∣ b*t) (gain : divisorCount b ≤ divisorCount a)
    (fresh : ∀ p ∈ n.primeFactors, ¬ p ∣ t) : ¬ b ∣ n := by
  intro h
  obtain ⟨d,rfl⟩ := h
  have hb : b ≠ 0 := (ha.trans lt).ne'
  have hd : d ≠ 0 := right_ne_zero_of_mul hn.1.ne'
  have hdvd : d ∣ b*d := dvd_mul_left _ _
  have cmp := (Nat.factorization_le_iff_dvd ha.ne' (mul_ne_zero hb ht)).mpr cost
  have fac : ∀ p ∈ d.primeFactors, a.factorization p ≤ b.factorization p := by
    intro p hp
    have hpt := fresh p (Nat.primeFactors_mono hdvd hn.1.ne' hp)
    have step := Finsupp.le_def.mp cmp p
    simpa [Nat.factorization_mul hb ht, Nat.factorization_eq_zero_of_not_dvd hpt] using step
  have dec := diminishingReturns ha.ne' hb hd fac
  have small := hn.2 (a*d) (Nat.mul_lt_mul_of_pos_right lt (Nat.pos_of_ne_zero hd))
  exact (Nat.mul_lt_mul_of_pos_right small (tau_pos (ha.trans lt))).not_ge
    ((Nat.mul_le_mul_left _ gain).trans dec)

theorem squareCube {p q t n : ℕ} (hn : IsHCN n) (hp : p.Prime) (hq : q.Prime)
    (ht : t.Prime) (pq : p ≠ q) (pt : p ≠ t) (qt : q ≠ t)
    (fresh : ¬ t ∣ n) (cost : t < p*q) : ¬ p^3 ∣ n ∨ ¬ q^2 ∣ n := by
  have hp0 := hp.ne_zero
  have hq0 := hq.ne_zero
  have ht0 := ht.ne_zero
  have f : ∀ i ∈ n.primeFactors, ¬ i ∣ t := by
    intro i hi hit
    have hip := Nat.prime_of_mem_primeFactors hi
    have eq := (Nat.prime_dvd_prime_iff_eq hip ht).mp hit
    exact fresh (eq ▸ Nat.dvd_of_mem_primeFactors hi)
  have a : 0 < p^2*q*t := by positivity
  have b : 0 < p^3*q^2 := by positivity
  have lt : p^2*q*t < p^3*q^2 := by
    convert Nat.mul_lt_mul_of_pos_left cost (show 0 < p^2*q by positivity) using 1
    ring
  have div : p^2*q*t ∣ p^3*q^2*t := ⟨p*q, by ring⟩
  have gain : divisorCount (p^3*q^2) ≤ divisorCount (p^2*q*t) := by
    have sub : ∀ z : ℕ, z ∣ p^3*q^2*t → z ≠ 0 → z.primeFactors ⊆ {p,q,t} := by
      intro z hz _ i hi
      have h := (Nat.dvd_of_mem_primeFactors hi).trans hz
      have ip := Nat.prime_of_mem_primeFactors hi
      rw [show p^3 = p*p*p by ring, sq] at h
      simpa [ip.dvd_mul, Nat.prime_dvd_prime_iff_eq ip hp,
        Nat.prime_dvd_prime_iff_eq ip hq, Nat.prime_dvd_prime_iff_eq ip ht, or_assoc] using h
    rw [divisorCount_eq_prod_of_primeFactors_subset b.ne' (sub _ (dvd_mul_right _ _) b.ne'),
        divisorCount_eq_prod_of_primeFactors_subset a.ne' (sub _ div a.ne')]
    simp [pq,pt,qt,Ne.symm pq,Ne.symm pt,Ne.symm qt,Nat.factorization_mul,
      hp0,hq0,ht0,hp.factorization_pow,hq.factorization_pow,
      hq.factorization,ht.factorization,Finsupp.single_apply]
  by_contra! h
  exact sale hn a lt ht0 div gain f (((hp.coprime_iff_not_dvd.mpr
    (fun z => pq ((Nat.prime_dvd_prime_iff_eq hp hq).mp z))).pow_left 3 |>.pow_right 2).mul_dvd_of_dvd_of_dvd h.1 h.2)

#print axioms sale
#print axioms squareCube

/-- Frequent powers may be witnessed by two different sets of HCN. -/
theorem frequentPair {p q t n B r a s : ℕ} (hp : p.Prime) (hq : q.Prime)
    (ht : t.Prime) (pq : p ≠ q) (pt : p ≠ t) (qt : q ≠ t)
    (fresh : ¬ t ∣ n) (cost : t < p*q)
    (hb : n ≤ B) (hr : n.primeFactors.card ≤ r) (early : a ≤ r)
    (size : (layers B s).lcm id < n)
    (cube : (layers B r).card ≤ (layers B s).card +
      ((layers B a).filter (fun x => p^3 ∣ x)).card)
    (square : (layers B r).card ≤ (layers B s).card +
      ((layers B a).filter (fun x => q^2 ∣ x)).card) : ¬ IsHUN n := by
  intro hn
  rcases squareCube hn.1 hp hq ht pq pt qt fresh cost with h | h
  · exact layerTest hb hr early h size cube hn
  · exact layerTest hb hr early h size square hn

#print axioms frequentPair

end HUN.Stalk

end
