import Mathlib
import Hunlean.RankFormula

/-!
# The small case: a checked search over all exponent patterns with primes up to 113

`search` runs through every non-increasing exponent vector over the primes up to 113 (with
`2`'s exponent at most 12), pruning by two-prime swaps (`pairOK`, sound for highly composite
numbers). At each leaf it needs a certificate: the number is one of the eleven, or a smaller
number with at least as many divisors (so it is not highly composite), or a smaller number with
at least as many ordered factorizations (so it is not a rank record), checked with `Hc`.
-/

namespace RankRecords
open Finset

/-- The primes up to 127. -/
def pr : List ℕ := [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71,
  73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127]

abbrev P (i : ℕ) : ℕ := pr.getD i 0

/-- The primes below 400, for certificate witnesses. -/
def prc : List ℕ := [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229, 233, 239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293, 307, 311, 313, 317, 331, 337, 347, 349, 353, 359, 367, 373, 379, 383, 389, 397]

theorem prc_prime : ∀ q ∈ prc, q.Prime := by
  intro q hq
  simp only [prc, List.mem_cons, List.not_mem_nil, or_false] at hq
  rcases hq with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> norm_num

theorem prc_nodup : prc.Nodup := by decide


theorem pr_prime : ∀ q ∈ pr, q.Prime := by
  intro q hq
  simp only [pr, List.mem_cons, List.not_mem_nil, or_false] at hq
  rcases hq with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl |
    rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl |
    rfl | rfl <;> norm_num

theorem pr_nodup : pr.Nodup := by decide

theorem pr_length : pr.length = 31 := rfl

theorem P_prime {i : ℕ} (hi : i < 31) : (P i).Prime :=
  pr_prime _ (by simp only [P, List.getD_eq_getElem?_getD]; rw [List.getElem?_eq_getElem (by
    rw [pr_length]; exact hi)]; simp)

theorem P_lt_succ : ∀ i, i < 30 → P i < P (i + 1) := by decide

theorem P_inj {i j : ℕ} (hi : i < 31) (hj : j < 31) (h : P i = P j) : i = j := by
  simp only [P, List.getD_eq_getElem?_getD] at h
  rw [List.getElem?_eq_getElem (by rw [pr_length]; exact hi),
    List.getElem?_eq_getElem (by rw [pr_length]; exact hj)] at h
  simpa using (List.Nodup.getElem_inj_iff pr_nodup).mp h

/-! ## Two-prime swaps -/

/-- Lowering `p`'s exponent `a` by `x` and raising `r`'s exponent `b` by `y`, when that makes the
number smaller (`r^y < p^x`), must lose divisors. -/
def pairOK (p a r b : ℕ) : Bool :=
  (List.range a).all fun x1 => (List.range 6).all fun y1 =>
    decide (r ^ (y1 + 1) < p ^ (x1 + 1) →
      (a - (x1 + 1) + 1) * (b + (y1 + 1) + 1) < (a + 1) * (b + 1))

theorem pairOK_sound {n p r : ℕ} (hn : HUN.IsHCN n) (hp : p.Prime) (hr : r.Prime) (hpr : p ≠ r) :
    pairOK p (n.factorization p) r (n.factorization r) = true := by
  unfold pairOK
  simp only [List.all_eq_true, List.mem_range, decide_eq_true_eq]
  intro x1 hx1 y1 _ hlt
  set a := n.factorization p with ha
  set b := n.factorization r with hb
  set x := x1 + 1
  set y := y1 + 1
  have hS : ∀ q ∈ ({p, r} : Finset ℕ), q.Prime := by
    intro q hq; simp only [Finset.mem_insert, Finset.mem_singleton] at hq
    rcases hq with rfl | rfl <;> assumption
  let e : ℕ → ℕ := fun q => if q = p then a else b
  let f : ℕ → ℕ := fun q => if q = p then a - x else b + y
  have hep : e p = a := if_pos rfl
  have her : e r = b := if_neg (Ne.symm hpr)
  have hfp : f p = a - x := if_pos rfl
  have hfr : f r = b + y := if_neg (Ne.symm hpr)
  have he : ∀ q ∈ ({p, r} : Finset ℕ), n.factorization q = e q := by
    intro q hq; simp only [Finset.mem_insert, Finset.mem_singleton] at hq
    rcases hq with h | h <;> rw [h]
    · rw [hep]
    · rw [her]
  have key := hcn_swap_exponents hn {p, r} hS e f he (by
    rw [Finset.prod_pair hpr, Finset.prod_pair hpr, hep, her, hfp, hfr]
    have hxa : a - x + x = a := by omega
    have h1 : 0 < p ^ (a - x) := pow_pos hp.pos _
    have h2 : 0 < r ^ b := pow_pos hr.pos _
    calc p ^ (a - x) * r ^ (b + y) = p ^ (a - x) * r ^ b * r ^ y := by rw [pow_add]; ring
      _ < p ^ (a - x) * r ^ b * p ^ x := Nat.mul_lt_mul_of_pos_left hlt (Nat.mul_pos h1 h2)
      _ = p ^ a * r ^ b := by
        rw [show p ^ a = p ^ (a - x) * p ^ x by rw [← pow_add, hxa]]; ring)
  rw [Finset.prod_pair hpr, Finset.prod_pair hpr, hep, her, hfp, hfr] at key
  exact key

/-- The new exponent `a` (at index `pre.length`) passes the two-prime swaps with all earlier ones. -/
def localOK (pre : List ℕ) (a : ℕ) : Bool :=
  (List.range pre.length).all fun k =>
    pairOK (P k) (pre.getD k 0) (P pre.length) a && pairOK (P pre.length) a (P k) (pre.getD k 0)

/-! ## Certificates at the leaves -/

inductive Cert
  | hcn (g : List ℕ)
  | eleven
  | exact (g : List ℕ)

def leafCheck (v : List ℕ) : Cert → Bool
  | .hcn g => decide (g.length ≤ prc.length) && decide (valL prc g < valL pr v) &&
      decide (Tv v 2 ≤ Tv g 2)
  | .eleven => decide (valL pr v ∈ eleven)
  | .exact g => decide (g.length ≤ prc.length) && decide (valL prc g < valL pr v) &&
      decide (Hc v ≤ Hc g)

/-- The search: `k` more exponents to choose, each at most `prev`. Certificates are consumed in
order at the leaves. -/
def search : ℕ → List ℕ → ℕ → List Cert → Option (List Cert)
  | 0, pre, _, cs => match cs with
    | [] => none
    | c :: cs' => if leafCheck (pre ++ [0]) c then some cs' else none
  | k + 1, pre, prev, cs => (List.range (prev + 1)).foldl
      (fun acc a => acc.bind fun cs => if localOK pre a then search k (pre ++ [a]) a cs else some cs)
      (some cs)

theorem foldl_bind_none {α β : Type} (g : α → β → Option β) :
    ∀ l : List α, l.foldl (fun acc a => acc.bind (g a)) none = none
  | [] => rfl
  | _ :: l => by simp only [List.foldl, Option.bind_none]; exact foldl_bind_none g l

theorem foldl_bind_some {α β : Type} (g : α → β → Option β) :
    ∀ (l : List α) (c0 c1 : β), l.foldl (fun acc a => acc.bind (g a)) (some c0) = some c1 →
      ∀ a ∈ l, ∃ c c', g a c = some c'
  | [], _, _, _, a, ha => by simp at ha
  | x :: l, c0, c1, h, a, ha => by
    simp only [List.foldl, Option.bind_some] at h
    cases hx : g x c0 with
    | none => rw [hx, foldl_bind_none] at h; exact absurd h (by simp)
    | some c0' =>
      rw [hx] at h
      rcases List.mem_cons.mp ha with rfl | ha
      · exact ⟨c0, c0', hx⟩
      · exact foldl_bind_some g l c0' c1 h a ha

theorem getD_range_map (e : ℕ → ℕ) {m k : ℕ} (hk : k < m) :
    ((List.range m).map e).getD k 0 = e k := by
  simp [List.getD_eq_getElem?_getD, hk]

theorem search_sound (e : ℕ → ℕ) (hanti : ∀ i, e (i + 1) ≤ e i)
    (hpair : ∀ i j, i < 30 → j < 30 → i ≠ j → pairOK (P i) (e i) (P j) (e j) = true) :
    ∀ k m prev cs cs', m + k = 30 → (0 < k → e m ≤ prev) →
      search k ((List.range m).map e) prev cs = some cs' →
      ∃ c, leafCheck ((List.range 30).map e ++ [0]) c = true := by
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
    have hmem : e m ∈ List.range (prev + 1) := List.mem_range.mpr (by have := hprev (by omega); omega)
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

/-! ## From the search to the theorem -/

theorem T_two {n : ℕ} (hn : 0 < n) : T 2 n = n.divisors.card := by
  have h1 : ∀ d ∈ n.divisors, T 1 d = 1 := by
    intro d hd
    have hd0 : 0 < d := Nat.pos_of_mem_divisors hd
    simp only [T]
    rw [Finset.sum_ite_eq' d.divisors 1 (fun _ => 1)]
    simp [hd0.ne']
  rw [show (2 : ℕ) = 1 + 1 from rfl, T, Finset.sum_congr rfl h1, Finset.card_eq_sum_ones]

theorem divisorCount_valL (ps as : List ℕ) (hp : ∀ q ∈ ps, q.Prime) (hnd : ps.Nodup)
    (hlen : as.length ≤ ps.length) : HUN.divisorCount (valL ps as) = Tv as 2 := by
  rw [HUN.divisorCount, ← T_two (valL_pos ps as hp), T_valL 2 ps as hp hnd hlen]

theorem valL_map : ∀ (ps : List ℕ) (f : ℕ → ℕ), valL ps (ps.map f) = (ps.map fun p => p ^ f p).prod
  | [], _ => rfl
  | p :: ps, f => by simp [valL, valL_map ps f]

theorem eq_valL_pr {n : ℕ} (hn : n ≠ 0) (hsub : n.primeFactors ⊆ pr.toFinset) :
    valL pr (pr.map n.factorization) = n := by
  rw [valL_map, ← List.prod_toFinset _ pr_nodup]
  conv_rhs => rw [← Nat.prod_factorization_pow_eq_self hn]
  rw [Finsupp.prod, Nat.support_factorization]
  refine (Finset.prod_subset hsub fun x _ hx => ?_).symm
  have : n.factorization x = 0 :=
    Finsupp.notMem_support_iff.mp (by rwa [Nat.support_factorization])
  rw [this, pow_zero]

theorem pr_map_eq (f : ℕ → ℕ) :
    pr.map f = (List.range 30).map (fun i => f (P i)) ++ [f 127] := by
  simp [pr, P, List.range_succ]

end RankRecords
