import Mathlib
import Hunlean.HunV2

/-!
# Highly composite numbers that are records of ordered factorizations

`H n` is the number of ordered factorizations of `n` (OEIS A074206): `H 1 = 1` and
`H n = ∑_{d ∣ n, d < n} H d`. A *rank record* is a number with a larger `H` than every
smaller positive number.

This file proves the two counting lemmas and the swap test used in
`C:\nat\personal\20_Areas\learning\highly_useful_numbers\rank_proof\README.md`.
-/

namespace RankRecords

open Finset

/-- Number of ordered factorizations, `H 1 = 1`, `H n = ∑ over proper divisors`. (`H 0 = 0`.) -/
def H : ℕ → ℕ
  | n => if n = 1 then 1 else ∑ x ∈ n.properDivisors.attach, H x.1
decreasing_by exact (Nat.mem_properDivisors.mp x.2).2

theorem H_one : H 1 = 1 := by
  rw [H]; simp

theorem H_eq {n : ℕ} (hn : n ≠ 1) : H n = ∑ d ∈ n.properDivisors, H d := by
  rw [H, if_neg hn]
  exact Finset.sum_attach n.properDivisors H

theorem H_pos {n : ℕ} (hn : 0 < n) : 0 < H n := by
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    by_cases h1 : n = 1
    · subst h1; rw [H_one]; exact Nat.one_pos
    · rw [H_eq h1]
      have h1mem : 1 ∈ n.properDivisors :=
        Nat.mem_properDivisors.mpr ⟨one_dvd n, by omega⟩
      have : H 1 ≤ ∑ d ∈ n.properDivisors, H d :=
        Finset.single_le_sum (f := H) (fun _ _ => Nat.zero_le _) h1mem
      rw [H_one] at this; omega

/-- For `m > 1`, the sum of `H` over all divisors of `m` is `2 H m`. -/
theorem sum_divisors_H {m : ℕ} (hm : 1 < m) : ∑ d ∈ m.divisors, H d = 2 * H m := by
  rw [← Nat.cons_self_properDivisors (by omega), Finset.sum_cons, ← H_eq (by omega)]
  ring

/-- Lemma A: multiplying by any `p ≥ 2` at least doubles `H`, for `m > 1`. -/
theorem lemmaA {p m : ℕ} (hp : 2 ≤ p) (hm : 1 < m) : 2 * H m ≤ H (p * m) := by
  rw [← sum_divisors_H hm, H_eq (by nlinarith)]
  apply Finset.sum_le_sum_of_subset
  intro d hd
  rw [Nat.mem_divisors] at hd
  rw [Nat.mem_properDivisors]
  refine ⟨Dvd.dvd.mul_left hd.1 p, ?_⟩
  have := Nat.le_of_dvd (by omega) hd.1
  nlinarith

theorem lemmaA_pow {m : ℕ} (hm : 1 < m) (s : ℕ) : 2 ^ s * H m ≤ H (2 ^ s * m) := by
  induction s with
  | zero => simp
  | succ s ih =>
    have h1 : 1 < 2 ^ s * m := by
      have := Nat.one_le_two_pow (n := s); nlinarith
    have := lemmaA (p := 2) le_rfl h1
    rw [pow_succ, mul_comm (2 ^ s) 2, mul_assoc, mul_assoc]
    calc 2 * (2 ^ s * H m) ≤ 2 * H (2 ^ s * m) := by omega
      _ ≤ H (2 * (2 ^ s * m)) := this

/-- `Ω`, the number of prime factors counted with multiplicity. -/
abbrev Ω (n : ℕ) : ℕ := n.primeFactorsList.length

theorem Ω_mul {a b : ℕ} (ha : a ≠ 0) (hb : b ≠ 0) : Ω (a * b) = Ω a + Ω b := by
  simp only [Ω]
  rw [(Nat.perm_primeFactorsList_mul ha hb).length_eq, List.length_append]

theorem Ω_pos {k : ℕ} (hk : 1 < k) : 0 < Ω k := by
  simp only [Ω]
  apply List.length_pos_of_ne_nil
  intro h
  rw [Nat.primeFactorsList_eq_nil] at h
  omega

theorem Ω_lt_of_properDivisor {b m : ℕ} (hb : b ∈ m.properDivisors) : Ω b + 1 ≤ Ω m := by
  rw [Nat.mem_properDivisors] at hb
  obtain ⟨⟨k, rfl⟩, hlt⟩ := hb
  have hb0 : b ≠ 0 := by rintro rfl; simp at hlt
  have hk : 1 < k := by
    rcases Nat.lt_or_ge k 2 with h | h
    · interval_cases k <;> simp_all
    · omega
  rw [Ω_mul hb0 (by omega)]
  have := Ω_pos hk
  omega

/-- The divisors of `q * m` for a prime `q` not dividing `m`. -/
theorem sum_divisors_prime_mul {q m : ℕ} (hq : q.Prime) (hqm : ¬ q ∣ m) (hm : m ≠ 0)
    (f : ℕ → ℕ) :
    ∑ d ∈ (q * m).divisors, f d = ∑ b ∈ m.divisors, f b + ∑ b ∈ m.divisors, f (q * b) := by
  have hq0 : q ≠ 0 := hq.ne_zero
  have hset : (q * m).divisors = m.divisors ∪ m.divisors.image (q * ·) := by
    ext d
    simp only [Finset.mem_union, Finset.mem_image, Nat.mem_divisors]
    constructor
    · rintro ⟨hd, -⟩
      by_cases hqd : q ∣ d
      · obtain ⟨b, rfl⟩ := hqd
        exact Or.inr ⟨b, ⟨(Nat.mul_dvd_mul_iff_left hq.pos).mp hd, hm⟩, rfl⟩
      · have hc : d.Coprime q := ((Nat.Prime.coprime_iff_not_dvd hq).mpr hqd).symm
        exact Or.inl ⟨(Nat.Coprime.dvd_mul_left hc).mp hd, hm⟩
    · rintro (⟨hd, -⟩ | ⟨b, ⟨hb, -⟩, rfl⟩)
      · exact ⟨hd.mul_left q, mul_ne_zero hq0 hm⟩
      · exact ⟨Nat.mul_dvd_mul_left q hb, mul_ne_zero hq0 hm⟩
  have hdisj : Disjoint m.divisors (m.divisors.image (q * ·)) := by
    rw [Finset.disjoint_left]
    rintro d hd hd'
    obtain ⟨b, -, rfl⟩ := Finset.mem_image.mp hd'
    exact hqm ((dvd_mul_right q b).trans (Nat.mem_divisors.mp hd).1)
  rw [hset, Finset.sum_union hdisj, Finset.sum_image]
  intro x _ y _ hxy
  exact Nat.eq_of_mul_eq_mul_left hq.pos hxy

/-- Lemma B: a new prime multiplies `H` by at most `2 Ω(m) + 1`. -/
theorem lemmaB {q : ℕ} (hq : q.Prime) :
    ∀ m : ℕ, 0 < m → ¬ q ∣ m → H (q * m) ≤ (2 * Ω m + 1) * H m := by
  intro m
  induction m using Nat.strong_induction_on with
  | _ m ih =>
    intro hm hqm
    by_cases h1 : m = 1
    · subst h1
      have hq1 : q ≠ 1 := hq.ne_one
      rw [mul_one, H_eq hq1, Nat.Prime.properDivisors hq, Finset.sum_singleton, H_one]
      simp
    · have hm1 : 1 < m := by omega
      have hqm1 : 1 < q * m := by have := hq.two_le; nlinarith
      -- 2 H(qm) = ∑_{d ∣ qm} H d = ∑_{b ∣ m} H b + ∑_{b ∣ m} H (q b)
      have key := sum_divisors_prime_mul hq hqm (by omega) H
      rw [sum_divisors_H hqm1, sum_divisors_H hm1,
        ← Nat.cons_self_properDivisors (show m ≠ 0 by omega), Finset.sum_cons] at key
      -- so H(qm) = 2 H m + ∑_{b ∈ properDivisors m} H (q b)
      have hrest : ∑ b ∈ m.properDivisors, H (q * b) ≤ (2 * Ω m - 1) * H m := by
        rw [H_eq h1, Finset.mul_sum]
        apply Finset.sum_le_sum
        intro b hb
        have hbpos : 0 < b := Nat.pos_of_mem_properDivisors hb
        have hbm := Nat.mem_properDivisors.mp hb
        have hqb : ¬ q ∣ b := fun h => hqm (h.trans hbm.1)
        have := ih b hbm.2 hbpos hqb
        have hΩ := Ω_lt_of_properDivisor hb
        calc H (q * b) ≤ (2 * Ω b + 1) * H b := this
          _ ≤ (2 * Ω m - 1) * H b := by
            apply Nat.mul_le_mul_right; omega
      have hΩm := Ω_pos hm1
      have : (2 * Ω m - 1) * H m + 2 * H m = (2 * Ω m + 1) * H m := by
        have : 2 * Ω m - 1 + 2 = 2 * Ω m + 1 := by omega
        rw [← this, add_mul]
      omega

/-- A rank record: larger `H` than every smaller positive number. -/
def IsRankRecord (n : ℕ) : Prop := ∀ m, 0 < m → m < n → H m < H n

/-- The swap test: remove the largest prime `q` (exponent 1) and put in a power of two `2^s`
with `2 Ω(n) - 1 < 2^s < q`. The result is smaller and has a larger `H`. -/
theorem swap_test {q m s : ℕ} (hq : q.Prime) (hqm : ¬ q ∣ m) (hm : 1 < m)
    (hs1 : 2 ^ s < q) (hs2 : 2 * Ω m + 1 < 2 ^ s) :
    2 ^ s * m < q * m ∧ H (q * m) < H (2 ^ s * m) := by
  refine ⟨Nat.mul_lt_mul_of_pos_right hs1 (by omega), ?_⟩
  have hB := lemmaB hq m (by omega) hqm
  have hA := lemmaA_pow hm s
  have hH := H_pos (show 0 < m by omega)
  calc H (q * m) ≤ (2 * Ω m + 1) * H m := hB
    _ < 2 ^ s * H m := Nat.mul_lt_mul_of_pos_right hs2 hH
    _ ≤ H (2 ^ s * m) := hA

theorem not_rankRecord_of_swap {q m s : ℕ} (hq : q.Prime) (hqm : ¬ q ∣ m) (hm : 1 < m)
    (hs1 : 2 ^ s < q) (hs2 : 2 * Ω m + 1 < 2 ^ s) : ¬ IsRankRecord (q * m) := by
  intro h
  obtain ⟨hlt, hH⟩ := swap_test hq hqm hm hs1 hs2
  have := h (2 ^ s * m) (by positivity) hlt
  omega

theorem Ω_prime {q : ℕ} (hq : q.Prime) : Ω q = 1 := by
  simp [Ω, Nat.primeFactorsList_prime hq]

theorem Ω_list_prod_mul {m : ℕ} (hm : m ≠ 0) :
    ∀ L : List ℕ, (∀ q ∈ L, q.Prime) → Ω (L.prod * m) = L.length + Ω m
  | [], _ => by simp
  | q :: L, hL => by
    have hq : q.Prime := hL q (by simp)
    have hL' : ∀ r ∈ L, r.Prime := fun r hr => hL r (by simp [hr])
    have hP : L.prod * m ≠ 0 := by
      exact mul_ne_zero (List.prod_pos (fun r hr => (hL' r hr).pos)).ne' hm
    rw [List.prod_cons, mul_assoc, Ω_mul hq.ne_zero hP, Ω_prime hq, Ω_list_prod_mul hm L hL',
      List.length_cons]
    ring

/-- Lemma B applied `t` times: adding `t` distinct new primes multiplies `H` by at most
`∏_{j < t} (2 (Ω(m) + j) + 1)`. -/
theorem lemmaB_list {m : ℕ} (hm : 0 < m) :
    ∀ L : List ℕ, (∀ q ∈ L, q.Prime) → L.Nodup → (∀ q ∈ L, ¬ q ∣ m) →
      H (L.prod * m) ≤ (∏ j ∈ Finset.range L.length, (2 * (Ω m + j) + 1)) * H m
  | [], _, _, _ => by simp
  | q :: L, hL, hnd, hdiv => by
    have hq : q.Prime := hL q (by simp)
    have hL' : ∀ r ∈ L, r.Prime := fun r hr => hL r (by simp [hr])
    have hqL : q ∉ L := (List.nodup_cons.mp hnd).1
    have hnd' : L.Nodup := (List.nodup_cons.mp hnd).2
    have hdiv' : ∀ r ∈ L, ¬ r ∣ m := fun r hr => hdiv r (by simp [hr])
    have hqm : ¬ q ∣ m := hdiv q (by simp)
    have hP0 : 0 < L.prod * m := by
      exact Nat.mul_pos (List.prod_pos (fun r hr => (hL' r hr).pos)) hm
    have hqP : ¬ q ∣ L.prod * m := by
      intro h
      rcases (Nat.Prime.dvd_mul hq).mp h with h1 | h1
      · obtain ⟨r, hr, hqr⟩ := (Prime.dvd_prod_iff hq.prime).mp h1
        have := (Nat.prime_dvd_prime_iff_eq hq (hL' r hr)).mp hqr
        exact hqL (this ▸ hr)
      · exact hqm h1
    have hB := lemmaB hq (L.prod * m) hP0 hqP
    have ih := lemmaB_list hm L hL' hnd' hdiv'
    rw [Ω_list_prod_mul hm.ne' L hL'] at hB
    rw [List.prod_cons, mul_assoc, List.length_cons, Finset.prod_range_succ]
    calc H (q * (L.prod * m)) ≤ (2 * (L.length + Ω m) + 1) * H (L.prod * m) := hB
      _ ≤ (2 * (L.length + Ω m) + 1) *
          ((∏ j ∈ Finset.range L.length, (2 * (Ω m + j) + 1)) * H m) :=
          Nat.mul_le_mul_left _ ih
      _ = (∏ j ∈ Finset.range L.length, (2 * (Ω m + j) + 1)) * (2 * (Ω m + L.length) + 1) *
          H m := by ring

/-- The multi-prime swap test: remove distinct primes `L` (none dividing `m`) and put in `2^s`
with `∏_{j<t} (2(Ω m + j)+1) < 2^s < ∏ L`. Then `n = ∏L · m` is not a rank record. -/
theorem not_rankRecord_of_multiswap {m s : ℕ} (hm : 1 < m) (L : List ℕ)
    (hL : ∀ q ∈ L, q.Prime) (hnd : L.Nodup) (hdiv : ∀ q ∈ L, ¬ q ∣ m)
    (hs1 : 2 ^ s < L.prod) (hs2 : ∏ j ∈ Finset.range L.length, (2 * (Ω m + j) + 1) < 2 ^ s) :
    ¬ IsRankRecord (L.prod * m) := by
  intro h
  have hlt : 2 ^ s * m < L.prod * m := Nat.mul_lt_mul_of_pos_right hs1 (by omega)
  have hB := lemmaB_list (by omega : 0 < m) L hL hnd hdiv
  have hA := lemmaA_pow hm s
  have hH := H_pos (show 0 < m by omega)
  have := h (2 ^ s * m) (by positivity) hlt
  have : (∏ j ∈ Finset.range L.length, (2 * (Ω m + j) + 1)) * H m < 2 ^ s * H m :=
    Nat.mul_lt_mul_of_pos_right hs2 hH
  omega

/-! ## Swaps inside a highly composite number -/

open HUN in
/-- Every swap in the proof is a case of this: in a highly composite `n = u * v` (coprime),
replacing `u` by a smaller `u'` that is also coprime to `v` gives fewer divisors. -/
theorem hcn_replace {n u v u' : ℕ} (hn : HUN.IsHCN n) (huv : n = u * v)
    (hcop : u.Coprime v) (hcop' : u'.Coprime v) (hlt : u' < u) :
    u'.divisors.card < u.divisors.card := by
  have hv : 0 < v := by
    rcases Nat.eq_zero_or_pos v with h | h
    · subst h; simp at huv; exact absurd huv hn.1.ne'
    · exact h
  have hm : u' * v < n := by rw [huv]; exact Nat.mul_lt_mul_of_pos_right hlt hv
  have := hn.2 (u' * v) hm
  simp only [HUN.divisorCount] at this
  rw [huv, Nat.Coprime.card_divisors_mul hcop', Nat.Coprime.card_divisors_mul hcop] at this
  have hdv : 0 < v.divisors.card := Finset.card_pos.mpr ⟨1, Nat.one_mem_divisors.mpr hv.ne'⟩
  exact Nat.lt_of_mul_lt_mul_right this

theorem card_divisors_prime_pow {p k : ℕ} (hp : p.Prime) : (p ^ k).divisors.card = k + 1 := by
  rw [Nat.divisors_prime_pow hp, Finset.card_map, Finset.card_range]

/-- Upper bound from a new prime: if `p^a ∥ n` (n highly composite), `q'` is a prime not dividing
`n`, `k ≤ a` and `q' < p^k`, then `2 (a - k + 1) < a + 1`. Used as `p^⌊(a+1)/2⌋ < q'`. -/
theorem hcn_newprime_bound {n p q' a k : ℕ} (hn : HUN.IsHCN n) (hp : p.Prime) (hq' : q'.Prime)
    (hq'n : ¬ q' ∣ n) (ha : n.factorization p = a) (hk : k ≤ a) (hlt : q' < p ^ k) :
    2 * (a - k + 1) < a + 1 := by
  have hn0 : n ≠ 0 := hn.1.ne'
  -- n = p^a * v with p ∤ v
  set v := n / p ^ a with hv
  have hpa : p ^ a ∣ n := by rw [← ha]; exact Nat.ordProj_dvd n p
  have hnv : n = p ^ a * v := (Nat.mul_div_cancel' hpa).symm
  have hpv : ¬ p ∣ v := by rw [hv, ← ha]; exact Nat.not_dvd_ordCompl hp hn0
  have hcop : (p ^ a).Coprime v :=
    Nat.Coprime.pow_left a ((Nat.Prime.coprime_iff_not_dvd hp).mpr hpv)
  have hqp : q' ≠ p := by
    rintro rfl
    have : 0 < k := by
      rcases Nat.eq_zero_or_pos k with h | h
      · subst h; simp at hlt; have := hq'.two_le; omega
      · exact h
    exact hq'n ((dvd_pow_self q' (by omega : a ≠ 0)).trans hpa)
  have hqv : ¬ q' ∣ v := fun h => hq'n (h.trans ⟨p ^ a, by rw [hnv, mul_comm]⟩)
  have hcop' : (p ^ (a - k) * q').Coprime v := by
    exact Nat.coprime_mul_iff_left.mpr
      ⟨Nat.Coprime.pow_left _ ((Nat.Prime.coprime_iff_not_dvd hp).mpr hpv),
        (Nat.Prime.coprime_iff_not_dvd hq').mpr hqv⟩
  have hlt' : p ^ (a - k) * q' < p ^ a := by
    calc p ^ (a - k) * q' < p ^ (a - k) * p ^ k :=
          Nat.mul_lt_mul_of_pos_left hlt (pow_pos hp.pos _)
      _ = p ^ a := by rw [← pow_add]; congr 1; omega
  have key := hcn_replace hn hnv hcop hcop' hlt'
  have hpq : (p ^ (a - k)).Coprime q' :=
    Nat.Coprime.pow_left _ ((Nat.coprime_primes hp hq').mpr (Ne.symm hqp))
  rw [Nat.Coprime.card_divisors_mul hpq, card_divisors_prime_pow hp, card_divisors_prime_pow hp,
    Nat.Prime.divisors hq'] at key
  have : ({1, q'} : Finset ℕ).card = 2 := Finset.card_pair (Ne.symm hq'.ne_one)
  rw [this] at key
  linarith [key]

theorem card_divisors_prod_prime_pow (S : Finset ℕ) (hS : ∀ p ∈ S, p.Prime) (g : ℕ → ℕ) :
    (∏ p ∈ S, p ^ (g p)).divisors.card = ∏ p ∈ S, (g p + 1) := by
  classical
  induction S using Finset.induction_on with
  | empty => simp
  | @insert a S ha ih =>
    have haP := hS a (Finset.mem_insert_self a S)
    have hSP : ∀ p ∈ S, p.Prime := fun p hp => hS p (Finset.mem_insert_of_mem hp)
    rw [Finset.prod_insert ha, Finset.prod_insert ha]
    have hcop : (a ^ (g a)).Coprime (∏ p ∈ S, p ^ (g p)) := by
      apply Nat.Coprime.prod_right
      intro p hp
      apply Nat.Coprime.pow
      exact (Nat.coprime_primes haP (hSP p hp)).mpr (fun h => ha (h ▸ hp))
    rw [Nat.Coprime.card_divisors_mul hcop, card_divisors_prime_pow haP, ih hSP]

theorem prod_prime_pow_dvd {n : ℕ} (S : Finset ℕ) (hS : ∀ p ∈ S, p.Prime) (e : ℕ → ℕ)
    (he : ∀ p ∈ S, n.factorization p = e p) : (∏ p ∈ S, p ^ (e p)) ∣ n := by
  classical
  induction S using Finset.induction_on with
  | empty => simp
  | @insert a S ha ih =>
    have haP := hS a (Finset.mem_insert_self a S)
    have hSP : ∀ p ∈ S, p.Prime := fun p hp => hS p (Finset.mem_insert_of_mem hp)
    rw [Finset.prod_insert ha]
    have hcop : (a ^ (e a)).Coprime (∏ p ∈ S, p ^ (e p)) := by
      apply Nat.Coprime.prod_right
      intro p hp
      apply Nat.Coprime.pow
      exact (Nat.coprime_primes haP (hSP p hp)).mpr (fun h => ha (h ▸ hp))
    apply Nat.Coprime.mul_dvd_of_dvd_of_dvd hcop
    · rw [← he a (Finset.mem_insert_self a S)]; exact Nat.ordProj_dvd n a
    · exact ih hSP (fun p hp => he p (Finset.mem_insert_of_mem hp))

/-- The universal swap, in exponent form. `S` is a finite set of primes (it may contain primes
not dividing `n`, with `e p = 0`), `e` gives `n`'s exponents on `S`. Replacing them by `f`, if
that makes the number smaller, gives fewer divisors. Every swap in the bound scripts is a case. -/
theorem hcn_swap_exponents {n : ℕ} (hn : HUN.IsHCN n) (S : Finset ℕ) (hS : ∀ p ∈ S, p.Prime)
    (e f : ℕ → ℕ) (he : ∀ p ∈ S, n.factorization p = e p)
    (hlt : ∏ p ∈ S, p ^ (f p) < ∏ p ∈ S, p ^ (e p)) :
    ∏ p ∈ S, (f p + 1) < ∏ p ∈ S, (e p + 1) := by
  have hn0 : n ≠ 0 := hn.1.ne'
  set u := ∏ p ∈ S, p ^ (e p)
  set v := n / u
  have hu : u ∣ n := prod_prime_pow_dvd S hS e he
  have hnuv : n = u * v := (Nat.mul_div_cancel' hu).symm
  have hpv : ∀ p ∈ S, ¬ p ∣ v := by
    intro p hp hdv
    have h1 : p ^ (e p) ∣ u := Finset.dvd_prod_of_mem (fun p => p ^ (e p)) hp
    have h2 : p ^ (e p) * p ∣ n := by rw [hnuv]; exact Nat.mul_dvd_mul h1 hdv
    rw [← pow_succ, ← he p hp] at h2
    exact Nat.pow_succ_factorization_not_dvd hn0 (hS p hp) h2
  have hcop_of (g : ℕ → ℕ) : (∏ p ∈ S, p ^ (g p)).Coprime v := by
    apply Nat.Coprime.prod_left
    intro p hp
    exact Nat.Coprime.pow_left _ ((Nat.Prime.coprime_iff_not_dvd (hS p hp)).mpr (hpv p hp))
  have key := hcn_replace hn hnuv (hcop_of e) (hcop_of f) hlt
  rwa [card_divisors_prod_prime_pow S hS, card_divisors_prod_prime_pow S hS] at key

/-- Lower bound: if a prime `q` appears exactly once in a highly composite `n`, every other
prime `p` with exponent `b` has `p^(b+1) > q` (else swap `q` for `p^(b+1)`). -/
theorem hcn_lower_bound {n p q b : ℕ} (hn : HUN.IsHCN n) (hp : p.Prime) (hq : q.Prime)
    (hpq : p ≠ q) (hqe : n.factorization q = 1) (hpe : n.factorization p = b) :
    ¬ p ^ (b + 1) < q := by
  intro hlt
  have hS : ∀ r ∈ ({p, q} : Finset ℕ), r.Prime := by
    intro r hr; simp only [Finset.mem_insert, Finset.mem_singleton] at hr
    rcases hr with rfl | rfl <;> assumption
  let e : ℕ → ℕ := fun r => if r = p then b else 1
  let f : ℕ → ℕ := fun r => if r = p then 2 * b + 1 else 0
  have he : ∀ r ∈ ({p, q} : Finset ℕ), n.factorization r = e r := by
    intro r hr; simp only [Finset.mem_insert, Finset.mem_singleton] at hr
    rcases hr with rfl | rfl
    · simp [e, hpe]
    · simp [e, Ne.symm hpq, hqe]
  have key := hcn_swap_exponents hn {p, q} hS e f he (by
    rw [Finset.prod_pair hpq, Finset.prod_pair hpq]
    simp only [e, f, if_pos rfl, if_neg (Ne.symm hpq), pow_zero, mul_one, pow_one]
    calc p ^ (2 * b + 1) = p ^ b * p ^ (b + 1) := by rw [← pow_add]; congr 1; ring
      _ < p ^ b * q := Nat.mul_lt_mul_of_pos_left hlt (pow_pos hp.pos _))
  rw [Finset.prod_pair hpq, Finset.prod_pair hpq] at key
  simp only [e, f, if_pos rfl, if_neg (Ne.symm hpq)] at key
  omega

/-- The threshold swap: lower the exponent `a ≥ 1` of a prime `p` by one and multiply by
`∏ r^(t r)` over a set `T` of other primes (with exponents `e r` in `n`). If that is smaller
(`∏ r^(t r) < p`), it must lose divisors: `a ∏ (e r + t r + 1) < (a + 1) ∏ (e r + 1)`. -/
theorem hcn_threshold {n p a : ℕ} (hn : HUN.IsHCN n) (hp : p.Prime) (hpa : n.factorization p = a)
    (ha : 1 ≤ a) (T : Finset ℕ) (hT : ∀ r ∈ T, r.Prime) (hpT : p ∉ T) (e t : ℕ → ℕ)
    (he : ∀ r ∈ T, n.factorization r = e r) (hlt : ∏ r ∈ T, r ^ (t r) < p) :
    a * ∏ r ∈ T, (e r + t r + 1) < (a + 1) * ∏ r ∈ T, (e r + 1) := by
  classical
  have hS : ∀ r ∈ insert p T, r.Prime := by
    intro r hr; rcases Finset.mem_insert.mp hr with rfl | hr
    · exact hp
    · exact hT r hr
  let E : ℕ → ℕ := fun r => if r = p then a else e r
  let F : ℕ → ℕ := fun r => if r = p then a - 1 else e r + t r
  have hE : ∀ r ∈ insert p T, n.factorization r = E r := by
    intro r hr; rcases Finset.mem_insert.mp hr with rfl | hr
    · simp [E, hpa]
    · have : r ≠ p := fun h => hpT (h ▸ hr)
      simp [E, this, he r hr]
  have hEq : ∀ r ∈ T, E r = e r := fun r hr => by
    have : r ≠ p := fun h => hpT (h ▸ hr); simp [E, this]
  have hFq : ∀ r ∈ T, F r = e r + t r := fun r hr => by
    have : r ≠ p := fun h => hpT (h ▸ hr); simp [F, this]
  have hFp : F p = a - 1 := if_pos rfl
  have hEp : E p = a := if_pos rfl
  have hF1 : ∏ r ∈ T, r ^ F r = ∏ r ∈ T, r ^ (e r + t r) :=
    Finset.prod_congr rfl fun r hr => by rw [hFq r hr]
  have hE1 : ∏ r ∈ T, r ^ E r = ∏ r ∈ T, r ^ e r :=
    Finset.prod_congr rfl fun r hr => by rw [hEq r hr]
  have hF2 : ∏ r ∈ T, (F r + 1) = ∏ r ∈ T, (e r + t r + 1) :=
    Finset.prod_congr rfl fun r hr => by rw [hFq r hr]
  have hE2 : ∏ r ∈ T, (E r + 1) = ∏ r ∈ T, (e r + 1) :=
    Finset.prod_congr rfl fun r hr => by rw [hEq r hr]
  have key := hcn_swap_exponents hn (insert p T) hS E F hE (by
    rw [Finset.prod_insert hpT, Finset.prod_insert hpT, hF1, hE1, hFp, hEp]
    simp only [pow_add, Finset.prod_mul_distrib]
    have hpos : 0 < ∏ r ∈ T, r ^ (e r) :=
      Finset.prod_pos (fun r hr => pow_pos (hT r hr).pos _)
    have hpow : p ^ a = p ^ (a - 1) * p := by
      rw [← pow_succ]; congr 1; omega
    rw [hpow]
    have h1 : 0 < p ^ (a - 1) := pow_pos hp.pos _
    calc p ^ (a - 1) * ((∏ r ∈ T, r ^ (e r)) * ∏ r ∈ T, r ^ (t r))
        < p ^ (a - 1) * ((∏ r ∈ T, r ^ (e r)) * p) := by
          apply Nat.mul_lt_mul_of_pos_left _ h1
          exact Nat.mul_lt_mul_of_pos_left hlt hpos
      _ = p ^ (a - 1) * p * ∏ r ∈ T, r ^ (e r) := by ring)
  rw [Finset.prod_insert hpT, Finset.prod_insert hpT, hF2, hE2, hFp, hEp] at key
  have : a - 1 + 1 = a := by omega
  rw [this] at key
  exact key

/-! ## Computing `H` with a table, proved equal to `H` -/

/-- One step of the table: `H n` from the values below `n`. -/
def hstep (t : Array ℕ) (n : ℕ) : ℕ :=
  if n = 1 then 1 else ∑ d ∈ Finset.range n, if d ≠ 0 ∧ n % d = 0 then t.getD d 0 else 0

/-- `htab k = #[H 0, H 1, ..., H k]`. -/
def htab : ℕ → Array ℕ
  | 0 => #[0]
  | k + 1 => (htab k).push (hstep (htab k) (k + 1))

theorem htab_size : ∀ k, (htab k).size = k + 1
  | 0 => rfl
  | k + 1 => by simp [htab, htab_size k]

theorem H_zero : H 0 = 0 := by rw [H_eq (by norm_num)]; simp

theorem hstep_eq {t : Array ℕ} {n : ℕ} (ht : ∀ d, d < n → t.getD d 0 = H d) :
    hstep t n = H n := by
  unfold hstep
  by_cases h1 : n = 1
  · rw [if_pos h1, h1, H_one]
  rw [if_neg h1, H_eq h1, ← Finset.sum_filter]
  have hset : (Finset.range n).filter (fun d => d ≠ 0 ∧ n % d = 0) = n.properDivisors := by
    ext d
    simp only [Finset.mem_filter, Finset.mem_range, Nat.mem_properDivisors]
    constructor
    · rintro ⟨hd, -, hm⟩; exact ⟨Nat.dvd_of_mod_eq_zero hm, hd⟩
    · rintro ⟨hdv, hd⟩
      refine ⟨hd, ?_, Nat.mod_eq_zero_of_dvd hdv⟩
      rintro rfl; rw [zero_dvd_iff] at hdv; omega
  rw [hset]
  exact Finset.sum_congr rfl fun d hd => ht d (Nat.mem_properDivisors.mp hd).2

theorem htab_getD : ∀ k i, i ≤ k → (htab k).getD i 0 = H i
  | 0, i, hi => by
    have : i = 0 := by omega
    subst this; simp [htab, H_zero]
  | k + 1, i, hi => by
    have ih := htab_getD k
    have hs := htab_size k
    simp only [htab, Array.getD_eq_getD_getElem?, Array.getElem?_push, hs]
    by_cases hik : i = k + 1
    · subst hik
      simp only [if_true, Option.getD_some]
      exact hstep_eq (fun d hd => ih d (by omega))
    · rw [if_neg hik]
      have := ih i (by omega)
      rwa [Array.getD_eq_getD_getElem?] at this

/-- A Boolean check that `N` is a rank record. -/
def recCheck (N : ℕ) : Bool :=
  (List.range N).all (fun m => m == 0 || decide ((htab N).getD m 0 < (htab N).getD N 0))

theorem isRankRecord_of_check {N : ℕ} (h : recCheck N = true) : IsRankRecord N := by
  intro m hm hmN
  unfold recCheck at h
  rw [List.all_eq_true] at h
  have := h m (List.mem_range.mpr hmN)
  simp only [Bool.or_eq_true, beq_iff_eq, decide_eq_true_eq] at this
  rcases this with h0 | hlt
  · omega
  · rwa [htab_getD N m hmN.le, htab_getD N N le_rfl] at hlt

set_option maxRecDepth 100000 in
set_option maxHeartbeats 0 in
/-- The 11 numbers are rank records (kernel computation). -/
theorem rankRecords_eleven : ∀ n ∈ ({1, 4, 6, 12, 24, 36, 48, 120, 240, 360, 720} : Finset ℕ),
    IsRankRecord n := by
  intro n hn
  apply isRankRecord_of_check
  simp only [Finset.mem_insert, Finset.mem_singleton] at hn
  rcases hn with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> decide +kernel

set_option maxRecDepth 100000 in
set_option maxHeartbeats 0 in
/-- The 11 numbers are highly composite (kernel computation). -/
theorem hcn_eleven : ∀ n ∈ ({1, 4, 6, 12, 24, 36, 48, 120, 240, 360, 720} : Finset ℕ),
    HUN.IsHCN n := by
  intro n hn
  simp only [Finset.mem_insert, Finset.mem_singleton] at hn
  unfold HUN.IsHCN HUN.divisorCount
  rcases hn with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> decide +kernel

/-! ## The classification, from the two remaining steps

The two steps below are what the Python scripts in `rank_proof\` establish (and two adversarial
reviews checked). They are hypotheses here, not axioms: the classification is proved from them. -/

/-- The eleven numbers. -/
def eleven : Finset ℕ := {1, 4, 6, 12, 24, 36, 48, 120, 240, 360, 720}

/-- Step 1 (`crude_bound.py`, `omega_bound*.py`): a highly composite number whose largest prime
`q` is above 509 has `q` exactly once, and a power of two between `2 Ω(n/q) + 1` and `q`. -/
def BigCase : Prop :=
  ∀ n q, HUN.IsHCN n → q.Prime → q ∣ n → (∀ r, r.Prime → r ∣ n → r ≤ q) → 509 < q →
    n.factorization q = 1 ∧ ∃ s, 2 ^ s < q ∧ 2 * Ω (n / q) + 1 < 2 ^ s

/-- Step 2 (OEIS b002182, the swap test on it, `small.py`, the sieve): a highly composite rank
record whose primes are all at most 509 is one of the eleven. -/
def SmallCase : Prop :=
  ∀ n, HUN.IsHCN n → IsRankRecord n → (∀ r, r.Prime → r ∣ n → r ≤ 509) → n ∈ eleven

theorem classification (hbig : BigCase) (hsmall : SmallCase) (n : ℕ) :
    HUN.IsHCN n ∧ IsRankRecord n ↔ n ∈ eleven := by
  constructor
  · rintro ⟨hn, hrec⟩
    by_cases hsm : ∀ r, r.Prime → r ∣ n → r ≤ 509
    · exact hsmall n hn hrec hsm
    exfalso
    push_neg at hsm
    obtain ⟨r, hr, hrn, hr509⟩ := hsm
    have hn0 : n ≠ 0 := hn.1.ne'
    have hne : n.primeFactors.Nonempty := ⟨r, Nat.mem_primeFactors.mpr ⟨hr, hrn, hn0⟩⟩
    set q := n.primeFactors.max' hne
    have hqmem : q ∈ n.primeFactors := Finset.max'_mem _ hne
    obtain ⟨hq, hqn, -⟩ := Nat.mem_primeFactors.mp hqmem
    have hmax : ∀ r, r.Prime → r ∣ n → r ≤ q := fun r hr hrn =>
      Finset.le_max' _ r (Nat.mem_primeFactors.mpr ⟨hr, hrn, hn0⟩)
    have hq509 : 509 < q := lt_of_lt_of_le hr509 (hmax r hr hrn)
    obtain ⟨hfac, s, hs1, hs2⟩ := hbig n q hn hq hqn hmax hq509
    set m := n / q
    have hnm : n = q * m := (Nat.mul_div_cancel' hqn).symm
    have hqm : ¬ q ∣ m := by
      intro h
      have h1 : (n / q).factorization q = n.factorization q - 1 := by
        rw [Nat.factorization_div hqn, Finsupp.tsub_apply, hq.factorization_self]
      have hm0 : m ≠ 0 := by
        intro h0; rw [h0, mul_zero] at hnm; exact hn0 hnm
      have := (Nat.Prime.dvd_iff_one_le_factorization hq hm0).mp h
      change 1 ≤ (n / q).factorization q at this
      omega
    have h2n : 2 ∣ n := HUN.ramanujan_no_skipped_prime hn Nat.prime_two hq (by omega) hqn
    have h2m : 2 ∣ m := by
      rw [hnm] at h2n
      have hc : Nat.Coprime 2 q := (Nat.coprime_primes Nat.prime_two hq).mpr (by omega)
      exact (Nat.Coprime.dvd_mul_left hc).mp h2n
    have hm1 : 1 < m := by
      have hm0 : m ≠ 0 := by intro h0; rw [h0, mul_zero] at hnm; exact hn0 hnm
      have := Nat.le_of_dvd (Nat.pos_of_ne_zero hm0) h2m
      omega
    have := not_rankRecord_of_swap hq hqm hm1 hs1 hs2
    rw [← hnm] at this
    exact this hrec
  · intro h
    exact ⟨hcn_eleven n h, rankRecords_eleven n h⟩

end RankRecords
