import Mathlib
import Hunlean.RankLemmaC
import Hunlean.RankSmall

/-!
# The finite check for largest prime at most 31

`search` runs through every non-increasing exponent vector over the primes up to 31 (with
`2`'s exponent at most 10), pruned by two-prime swaps (`pairOK`). Each leaf needs a certificate:

* `eleven`: the number is one of the eleven;
* `lemC L j i`: Lemma C applies (`Q L` appears once, `2^j Q i < Q L`, `v_{Q i} + 1 ≤ 2^j`);
* `top2 L`: the largest prime `Q L` appears at least twice (so the number is 4 or 36);
* `hcn g`: a smaller number with at least as many divisors (so it is not highly composite);
* `exact g`: a smaller number with at least as many ordered factorizations (checked with `Hc`).
-/

namespace RankShort
open RankRecords Finset

/-- The primes up to 37. -/
def pr12 : List ℕ := [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]

abbrev Q (i : ℕ) : ℕ := pr12.getD i 0

theorem pr12_prime : ∀ q ∈ pr12, q.Prime := by
  intro q hq
  simp only [pr12, List.mem_cons, List.not_mem_nil, or_false] at hq
  rcases hq with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> norm_num

theorem pr12_nodup : pr12.Nodup := by decide

theorem pr12_length : pr12.length = 12 := rfl

theorem Q_prime {i : ℕ} (hi : i < 12) : (Q i).Prime :=
  pr12_prime _ (by simp only [Q, List.getD_eq_getElem?_getD]; rw [List.getElem?_eq_getElem (by
    rw [pr12_length]; exact hi)]; simp)

theorem Q_strict : ∀ i, i < 12 → ∀ j, j < 12 → i < j → Q i < Q j := by decide

theorem Q_inj {i j : ℕ} (hi : i < 12) (hj : j < 12) (h : Q i = Q j) : i = j := by
  rcases lt_trichotomy i j with hij | hij | hij
  · have := Q_strict i hi j hj hij; omega
  · exact hij
  · have := Q_strict j hj i hi hij; omega

theorem prime_le_31_mem : ∀ r, r ≤ 31 → r.Prime → r ∈ pr12 := by
  intro r hr hp
  interval_cases r <;> first | decide | (exfalso; norm_num at hp)

theorem idx_of_mem : ∀ r, r < 32 → r ∈ pr12 → ∃ k, k < 11 ∧ Q k = r := by decide

/-! ## The search -/

def localOK (pre : List ℕ) (a : ℕ) : Bool :=
  (List.range pre.length).all fun k =>
    pairOK (Q k) (pre.getD k 0) (Q pre.length) a && pairOK (Q pre.length) a (Q k) (pre.getD k 0)

inductive Cert
  | hcn (g : List ℕ)
  | eleven
  | exact (g : List ℕ)
  | lemC (L j i : ℕ)
  | top2 (L : ℕ)

def leafCheck (v : List ℕ) : Cert → Bool
  | .hcn g => decide (g.length ≤ prc.length) && decide (valL prc g < valL pr12 v) &&
      decide (Tv v 2 ≤ Tv g 2)
  | .eleven => decide (valL pr12 v ∈ eleven)
  | .exact g => decide (g.length ≤ prc.length) && decide (valL prc g < valL pr12 v) &&
      decide (Hc v ≤ Hc g)
  | .lemC L j i => decide (L < 11) && decide (i < 11) && decide (v.getD L 0 = 1) &&
      decide (2 ^ j * Q i < Q L) && decide (v.getD i 0 + 1 ≤ 2 ^ j)
  | .top2 L => decide (L < 11) && decide (2 ≤ v.getD L 0) &&
      (List.range 11).all (fun k => decide (L < k → v.getD k 0 = 0))

def search : ℕ → List ℕ → ℕ → List Cert → Option (List Cert)
  | 0, pre, _, cs => match cs with
    | [] => none
    | c :: cs' => if leafCheck (pre ++ [0]) c then some cs' else none
  | k + 1, pre, prev, cs => (List.range (prev + 1)).foldl
      (fun acc a => acc.bind fun cs => if localOK pre a then search k (pre ++ [a]) a cs else some cs)
      (some cs)

theorem search_sound (e : ℕ → ℕ) (hanti : ∀ i, e (i + 1) ≤ e i)
    (hpair : ∀ i j, i < 11 → j < 11 → i ≠ j → pairOK (Q i) (e i) (Q j) (e j) = true) :
    ∀ k m prev cs cs', m + k = 11 → (0 < k → e m ≤ prev) →
      search k ((List.range m).map e) prev cs = some cs' →
      ∃ c, leafCheck ((List.range 11).map e ++ [0]) c = true := by
  intro k
  induction k with
  | zero =>
    intro m prev cs cs' hm _ h
    simp only [Nat.add_zero] at hm
    subst hm
    unfold search at h
    match cs, h with
    | c :: _, h =>
      refine ⟨c, ?_⟩
      by_contra hc
      simp [hc] at h
  | succ k ih =>
    intro m prev cs cs' hm hprev h
    unfold search at h
    have hmem : e m ∈ List.range (prev + 1) :=
      List.mem_range.mpr (by have := hprev (by omega); omega)
    obtain ⟨c, c', hstep⟩ := foldl_bind_some _ _ cs cs' h (e m) hmem
    have hloc : localOK ((List.range m).map e) (e m) = true := by
      unfold localOK
      simp only [List.length_map, List.length_range, List.all_eq_true, List.mem_range,
        Bool.and_eq_true]
      intro j hj
      rw [getD_range_map e hj]
      exact ⟨hpair j m (by omega) (by omega) (by omega), hpair m j (by omega) (by omega) (by omega)⟩
    simp only [hloc, if_true] at hstep
    have hpre : (List.range m).map e ++ [e m] = (List.range (m + 1)).map e := by
      simp [List.range_succ]
    rw [hpre] at hstep
    exact ih (m + 1) (e m) c c' (by omega) (fun _ => hanti m) hstep

/-! ## From the search to the small case -/

theorem eq_valL_pr12 {n : ℕ} (hn : n ≠ 0) (hsub : n.primeFactors ⊆ pr12.toFinset) :
    valL pr12 (pr12.map n.factorization) = n := by
  rw [valL_map, ← List.prod_toFinset _ pr12_nodup]
  exact prod_pow_factorization_of_subset hn hsub

theorem pr12_map_eq (f : ℕ → ℕ) :
    pr12.map f = (List.range 11).map (fun i => f (Q i)) ++ [f 37] := by
  simp [pr12, Q, List.range_succ]

theorem getD_v (e : ℕ → ℕ) {k : ℕ} (hk : k < 11) :
    ((List.range 11).map e ++ [0]).getD k 0 = e k := by
  rw [List.getD_append _ _ _ _ (by simpa using hk)]
  exact getD_range_map e hk

end RankShort
