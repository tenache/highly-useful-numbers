import Mathlib
import Hunlean.ShortCerts

/-!
# The classification, with no hypotheses

A number is both highly composite and a rank record (more ordered factorizations than every
smaller number) exactly when it is one of 1, 4, 6, 12, 24, 36, 48, 120, 240, 360, 720.

* Largest prime above 32: Lemma C and the next-prime bound (`big_case`, `RankLemmaC.lean`),
  after `top_exp` (the largest prime appears once, unless the number is 4 or 36).
* Largest prime at most 31: the checked search of `RankShort.lean` (certificates in
  `ShortCerts.lean`).
-/

namespace RankShort
open RankRecords Finset

theorem small_case (n : ℕ) (hn : HUN.IsHCN n) (hrec : IsRankRecord n)
    (hsm : ∀ r, r.Prime → r ∣ n → r ≤ 31) : n ∈ eleven := by
  have hn0 : n ≠ 0 := hn.1.ne'
  set e : ℕ → ℕ := fun i => n.factorization (Q i) with he
  have h37 : n.factorization 37 = 0 :=
    Nat.factorization_eq_zero_of_not_dvd fun h => by
      have := hsm 37 (by norm_num) h; omega
  have hsub : n.primeFactors ⊆ pr12.toFinset := by
    intro r hr
    have hrp := Nat.prime_of_mem_primeFactors hr
    exact List.mem_toFinset.mpr
      (prime_le_31_mem r (hsm r hrp (Nat.dvd_of_mem_primeFactors hr)) hrp)
  set v := (List.range 11).map e ++ [0] with hvdef
  have hv : pr12.map n.factorization = v := by rw [pr12_map_eq, h37]
  have hval : valL pr12 v = n := by rw [← hv]; exact eq_valL_pr12 hn0 hsub
  have hvlen : v.length = 12 := by simp [hvdef]
  have hanti : ∀ i, e (i + 1) ≤ e i := by
    intro i
    by_cases hi : i < 11
    · exact HUN.factorization_anti_of_hcn hn (Q_prime (by omega)) (Q_prime (by omega))
        (Q_strict i (by omega) (i + 1) (by omega) (by omega))
    · have hQ : Q (i + 1) = 0 := by
        simp only [Q, List.getD_eq_getElem?_getD]
        rw [List.getElem?_eq_none (by rw [pr12_length]; omega)]
        rfl
      simp only [he, hQ, Nat.factorization_zero_right]
      exact Nat.zero_le _
  have h2 : e 0 ≤ 10 := by
    by_contra hlt
    have hb := hcn_newprime_bound (n := n) (p := 2) (q' := 37) (k := 6) hn Nat.prime_two
      (by norm_num) (fun h => by have := hsm 37 (by norm_num) h; omega) rfl
      (by change 6 ≤ e 0; omega) (by norm_num)
    change 2 * (e 0 - 6 + 1) < e 0 + 1 at hb
    omega
  have hpair : ∀ i j, i < 11 → j < 11 → i ≠ j → pairOK (Q i) (e i) (Q j) (e j) = true :=
    fun i j hi hj hij => pairOK_sound hn (Q_prime (by omega)) (Q_prime (by omega))
      (fun h => hij (Q_inj (by omega) (by omega) h))
  obtain ⟨cs', hcs'⟩ := Option.isSome_iff_exists.mp allLeaves
  have hpre : (List.range 0).map e = [] := by simp
  obtain ⟨c, hc⟩ := search_sound e hanti hpair 11 0 10 certs cs' rfl (fun _ => h2)
    (by rw [hpre]; exact hcs')
  rw [← hvdef] at hc
  cases c with
  | hcn g =>
    simp only [leafCheck, Bool.and_eq_true, decide_eq_true_eq] at hc
    obtain ⟨⟨hlen, hlt⟩, hd⟩ := hc
    rw [hval] at hlt
    have h1 := divisorCount_valL prc g prc_prime prc_nodup hlen
    have h2 := divisorCount_valL pr12 v pr12_prime pr12_nodup (by rw [hvlen, pr12_length])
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
    have h2 := H_valL pr12 v pr12_prime pr12_nodup (by rw [hvlen, pr12_length])
    rw [hval] at h2
    have := hrec _ (valL_pos prc g prc_prime) hlt
    omega
  | lemC L j i =>
    simp only [leafCheck, Bool.and_eq_true, decide_eq_true_eq] at hc
    obtain ⟨⟨⟨⟨hL, hi⟩, h1⟩, hlt⟩, hj⟩ := hc
    rw [getD_v e hL] at h1
    rw [getD_v e hi] at hj
    exact absurd hrec (not_rankRecord_of_C hn0 (Q_prime (by omega)) (Q_prime (by omega)) h1 hlt hj)
  | top2 L =>
    simp only [leafCheck, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true,
      List.mem_range] at hc
    obtain ⟨⟨hL, h2L⟩, hzero⟩ := hc
    rw [getD_v e hL] at h2L
    have hP := Q_prime (show L < 12 by omega)
    have hPn : Q L ∣ n := (hP.dvd_iff_one_le_factorization hn0).mpr
      (le_trans (by norm_num : 1 ≤ 2) h2L)
    have hmax : ∀ r, r.Prime → r ∣ n → r ≤ Q L := by
      intro r hr hrn
      have hr31 := hsm r hr hrn
      obtain ⟨k, hk, rfl⟩ := idx_of_mem r (by omega) (prime_le_31_mem r hr31 hr)
      have hek : 1 ≤ e k := (hr.dvd_iff_one_le_factorization hn0).mp hrn
      have hkL : k ≤ L := by
        by_contra hlt
        have := hzero k hk (by omega)
        rw [getD_v e hk] at this
        omega
      rcases eq_or_lt_of_le hkL with h | h
      · rw [h]
      · exact (Q_strict k (by omega) L (by omega) h).le
    rcases top_exp hn hP hPn hmax with h1 | h4 | h36
    · change 2 ≤ e L at h2L
      simp only [he] at h2L
      omega
    · rw [h4]; decide
    · rw [h36]; decide

/-- **The classification.** A number is highly composite and a rank record exactly when it is
one of 1, 4, 6, 12, 24, 36, 48, 120, 240, 360, 720. -/
theorem classification (n : ℕ) : HUN.IsHCN n ∧ IsRankRecord n ↔ n ∈ eleven := by
  constructor
  · rintro ⟨hn, hrec⟩
    by_cases hsm : ∀ r, r.Prime → r ∣ n → r ≤ 31
    · exact small_case n hn hrec hsm
    push_neg at hsm
    obtain ⟨r, hr, hrn, hr31⟩ := hsm
    have hn0 : n ≠ 0 := hn.1.ne'
    have hne : n.primeFactors.Nonempty := ⟨r, Nat.mem_primeFactors.mpr ⟨hr, hrn, hn0⟩⟩
    set q := n.primeFactors.max' hne
    obtain ⟨hq, hqn, -⟩ := Nat.mem_primeFactors.mp (Finset.max'_mem _ hne)
    have hmax : ∀ r, r.Prime → r ∣ n → r ≤ q := fun r hr hrn =>
      Finset.le_max' _ r (Nat.mem_primeFactors.mpr ⟨hr, hrn, hn0⟩)
    have hr32 : r ≠ 32 := by rintro rfl; norm_num at hr
    have hq32 : 32 < q := by have := hmax r hr hrn; omega
    rcases top_exp hn hq hqn hmax with he | h4 | h36
    · exact absurd hrec (big_case hn hq hmax he hq32)
    · rw [h4]; decide
    · rw [h36]; decide
  · intro h
    exact ⟨hcn_eleven n h, rankRecords_eleven n h⟩

end RankShort

#print axioms RankShort.classification
