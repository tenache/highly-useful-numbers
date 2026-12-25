import Mathlib
import Hunlean.Small.A0
import Hunlean.Small.A1
import Hunlean.Small.A2
import Hunlean.Small.A3
import Hunlean.Small.A4
import Hunlean.Small.A5
import Hunlean.Small.A6
import Hunlean.Small.A7
import Hunlean.Small.A8
import Hunlean.Small.A9
import Hunlean.Small.A10
import Hunlean.Small.A11
import Hunlean.Small.A12

/-!
# The classification, with the small case proved

`small_case`: a highly composite rank record whose primes are all at most 113 is one of the
eleven. It is proved by the checked search of `RankSmall.lean` (certificates in `Small/`).
The only hypothesis left is `BigCase113`, the multi-prime swap for largest prime above 113.
-/

namespace RankRecords
open Finset

theorem prime_le_113_mem_pr : ∀ r, r ≤ 113 → r.Prime → r ∈ pr := by
  intro r hr hp
  interval_cases r <;> first | decide | (exfalso; norm_num at hp)

theorem P_eq_zero {i : ℕ} (hi : 31 ≤ i) : P i = 0 := by
  simp only [P, List.getD_eq_getElem?_getD]
  rw [List.getElem?_eq_none (by rw [pr_length]; exact hi)]
  rfl

theorem small_parts : ∀ a, a ≤ 12 → ∃ cs, (search 29 [a] a cs).isSome = true := by
  intro a ha
  interval_cases a
    · exact ⟨certs0, part0⟩
    · exact ⟨certs1, part1⟩
    · exact ⟨certs2, part2⟩
    · exact ⟨certs3, part3⟩
    · exact ⟨certs4, part4⟩
    · exact ⟨certs5, part5⟩
    · exact ⟨certs6, part6⟩
    · exact ⟨certs7, part7⟩
    · exact ⟨certs8, part8⟩
    · exact ⟨certs9, part9⟩
    · exact ⟨certs10, part10⟩
    · exact ⟨certs11, part11⟩
    · exact ⟨certs12, part12⟩

theorem small_case (n : ℕ) (hn : HUN.IsHCN n) (hrec : IsRankRecord n)
    (hsm : ∀ r, r.Prime → r ∣ n → r ≤ 113) : n ∈ eleven := by
  have hn0 : n ≠ 0 := hn.1.ne'
  set e : ℕ → ℕ := fun i => n.factorization (P i) with he
  have h127 : n.factorization 127 = 0 :=
    Nat.factorization_eq_zero_of_not_dvd fun h => by
      have := hsm 127 (by norm_num) h; omega
  have hsub : n.primeFactors ⊆ pr.toFinset := by
    intro r hr
    have hrp := Nat.prime_of_mem_primeFactors hr
    exact List.mem_toFinset.mpr
      (prime_le_113_mem_pr r (hsm r hrp (Nat.dvd_of_mem_primeFactors hr)) hrp)
  set v := (List.range 30).map e ++ [0] with hvdef
  have hv : pr.map n.factorization = v := by rw [pr_map_eq, h127]
  have hval : valL pr v = n := by rw [← hv]; exact eq_valL_pr hn0 hsub
  have hvlen : v.length = 31 := by simp [hvdef]
  have hanti : ∀ i, e (i + 1) ≤ e i := by
    intro i
    by_cases hi : i < 30
    · exact HUN.factorization_anti_of_hcn hn (P_prime (by omega)) (P_prime (by omega))
        (P_lt_succ i hi)
    · simp only [he, P_eq_zero (show 31 ≤ i + 1 by omega),
        Nat.factorization_zero_right]
      exact Nat.zero_le _
  have h2 : e 0 ≤ 12 := by
    by_contra hlt
    have hb := hcn_newprime_bound (n := n) (p := 2) (q' := 127) (k := 7) hn Nat.prime_two
      (by norm_num) (fun h => by have := hsm 127 (by norm_num) h; omega) rfl
      (by change 7 ≤ e 0; omega) (by norm_num)
    change 2 * (e 0 - 7 + 1) < e 0 + 1 at hb
    omega
  have hpair : ∀ i j, i < 30 → j < 30 → i ≠ j → pairOK (P i) (e i) (P j) (e j) = true :=
    fun i j hi hj hij => pairOK_sound hn (P_prime (by omega)) (P_prime (by omega))
      (fun h => hij (P_inj (by omega) (by omega) h))
  obtain ⟨cs, hcs⟩ := small_parts (e 0) h2
  obtain ⟨cs', hcs'⟩ := Option.isSome_iff_exists.mp hcs
  have hpre : (List.range 1).map e = [e 0] := by simp
  obtain ⟨c, hc⟩ := search_sound e hanti hpair 29 1 (e 0) cs cs' rfl (fun _ => hanti 0)
    (by rw [hpre]; exact hcs')
  rw [← hvdef] at hc
  cases c with
  | hcn g =>
    simp only [leafCheck, Bool.and_eq_true, decide_eq_true_eq] at hc
    obtain ⟨⟨hlen, hlt⟩, hd⟩ := hc
    rw [hval] at hlt
    have h1 := divisorCount_valL prc g prc_prime prc_nodup hlen
    have h2 := divisorCount_valL pr v pr_prime pr_nodup (by rw [hvlen, pr_length])
    rw [hval] at h2
    have := hn.2 _ hlt
    omega
  | eleven =>
    simp only [leafCheck, decide_eq_true_eq] at hc
    rwa [hval] at hc
  | exact g =>
    simp only [leafCheck, Bool.and_eq_true, decide_eq_true_eq] at hc
    obtain ⟨⟨hlen, hlt⟩, hH⟩ := hc
    rw [hval] at hlt
    have h1 := H_valL prc g prc_prime prc_nodup hlen
    have h2 := H_valL pr v pr_prime pr_nodup (by rw [hvlen, pr_length])
    rw [hval] at h2
    have := hrec _ (valL_pos prc g prc_prime) hlt
    omega

/-- The large case (largest prime above 113): the multi-prime swap applies. This is what
`omega_bound7.py` (113 < q ≤ 509) and the earlier scripts (q > 509, with `L = [q]`) show. -/
def BigCase113 : Prop :=
  ∀ n q, HUN.IsHCN n → q.Prime → q ∣ n → (∀ r, r.Prime → r ∣ n → r ≤ q) → 113 < q →
    ∃ (L : List ℕ) (m s : ℕ), n = L.prod * m ∧ 1 < m ∧ (∀ p ∈ L, p.Prime) ∧ L.Nodup ∧
      (∀ p ∈ L, ¬ p ∣ m) ∧ 2 ^ s < L.prod ∧
      ∏ j ∈ Finset.range L.length, (2 * (Ω m + j) + 1) < 2 ^ s

/-- **The classification**, from the one remaining hypothesis. -/
theorem classification113 (hbig : BigCase113) (n : ℕ) :
    HUN.IsHCN n ∧ IsRankRecord n ↔ n ∈ eleven := by
  constructor
  · rintro ⟨hn, hrec⟩
    by_cases hsm : ∀ r, r.Prime → r ∣ n → r ≤ 113
    · exact small_case n hn hrec hsm
    exfalso
    push_neg at hsm
    obtain ⟨r, hr, hrn, hr113⟩ := hsm
    have hn0 : n ≠ 0 := hn.1.ne'
    have hne : n.primeFactors.Nonempty := ⟨r, Nat.mem_primeFactors.mpr ⟨hr, hrn, hn0⟩⟩
    set q := n.primeFactors.max' hne
    obtain ⟨hq, hqn, -⟩ := Nat.mem_primeFactors.mp (Finset.max'_mem _ hne)
    have hmax : ∀ r, r.Prime → r ∣ n → r ≤ q := fun r hr hrn =>
      Finset.le_max' _ r (Nat.mem_primeFactors.mpr ⟨hr, hrn, hn0⟩)
    obtain ⟨L, m, s, hnm, hm1, hL, hnd, hdiv, hs1, hs2⟩ :=
      hbig n q hn hq hqn hmax (lt_of_lt_of_le hr113 (hmax r hr hrn))
    have := not_rankRecord_of_multiswap hm1 L hL hnd hdiv hs1 hs2
    rw [← hnm] at this
    exact this hrec
  · intro h
    exact ⟨hcn_eleven n h, rankRecords_eleven n h⟩

end RankRecords
