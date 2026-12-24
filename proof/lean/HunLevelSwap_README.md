# Lean skeleton: HCN / HNN / HUN level swaps

File: `HunLevelSwap.lean`

## What is formalized

- `IsHCN`, `h`, `IsHNN`, `IsHUN`, and `IsHCNRecord` are defined from `Nat.divisors`.
- `RamanujanShape` expresses prime support and non-increasing prime exponents.
- Lemma 1 is proved for two profiles with `RamanujanShape`.
- Lemma 2 and the implication `HUN -> HCN h-record` are proved.
- The full level-box is represented as a `Set`; its finiteness follows from the certificate's profile-domination field and Lemma 1. This is important: the gain finset is **not** defined by pre-filtering to divisors of the swapped integer.
- Lemma 3's finite-set accounting is proved, yielding
  `h n + gain.card <= h m + loss.card`.
- The conditional theorem proves every HUN is below `10^961`, and hence the set of HUNs is finite, assuming the uniform certified level-box conjecture and Ramanujan's shape theorem.

## The one `sorry`

The only actual `sorry` is the theorem `uniform_level_box_conjecture`.

## Explicit formalization dependencies

Mathlib supplies `Nat.factorization`, `Nat.factorization_le_iff_dvd`, `Finsupp.le_def`, and finite divisor sets. It does **not** supply an HCN predicate or Ramanujan's theorem about the shape of HCN exponents. Thus `RamanujanShapeTheorem` is an explicit parameter to the main theorems, not a second `sorry` or an axiom silently introduced into the file.

The `LevelSwapCertificate` is proof-carrying. In addition to the raw data `P`, `S`, `q`, and `m`, it contains three arithmetic proof fields that still need to be constructed from the stated swap hypotheses:

1. `m_shape`: the swapped integer's prime exponents remain non-increasing;
2. `gain_level_domination`: every HCN in the level-box is coordinatewise dominated by the swapped profile (the plateau argument);
3. `loss_complete`: an HCN divisor of `n` that ceases to divide `m` must contain `P`.

The uniform conjecture is stated for witnesses carrying these proofs. Once these three obligations are derived from `q_boundary`, `product_lt_P`, and `m_eq`, the formal conjecture is equivalent to the unbundled level-swap statement in the research notes. Until then, it is more precise to call this the **uniform certified level-box conjecture**.

## Compilation status

This source was not compiler-checked in the authoring environment: `lean`, `lake`, and `elan` were not installed. The declarations were written against the current Mathlib documentation, but small API or elaboration fixes may be needed when run in the project's pinned Lean/Mathlib toolchain. The `sorry` count is one by source inspection; this does not mean the file has been successfully compiled.

Recommended first check in the target project:

```bash
lake env lean HunLevelSwap.lean
```

## Compiled (2026-12-24, on Thomi's computer)
Lean 4.37.1, current Mathlib (project: hunlean/, `lake env lean Hunlean/HunLevelSwap.lean`).
The original file had 8 small errors (Mathlib API, no mathematical issue); fixed in HunLevelSwap.lean,
original kept as HunLevelSwap_original.lean. Fixes: a card-positivity step in Lemma 1, the support
membership in levelCount_mono_of_dvd, the card_balance proof (now via Finset.card_sdiff_add_card_inter),
and `classical` in Lemma 3. Result: 0 errors, one `sorry` (uniform_level_box_conjecture).
`#print axioms`: hun_finite_of_uniform_level_box, lemma3_level_swap_inequality and
lemma1_divisibility_iff_levels use only propext, Classical.choice, Quot.sound; only the conjecture uses sorryAx.

## v2 compiled (2026-12-24)
The strong model's v2 (`HunLevelSwap_v2.lean`) had 33 compile errors. Fixed version: `HunLevelSwap_v2_compiled.lean`.
- Ramanujan's shape theorem: replaced by a proof adapted from TWildberger/jsp-000315-erdos381
  (Erdos381/Basic.lean, `factorization_anti_of_isHighlyComposite`, Apache-2.0, Palomar PALOMAR-2026-12-21-000089).
- Same small fixes as v1 for Lemma 1 and Lemma 3's counting.
- Swap lemmas: Mathlib renames (`Finset.notMem_empty`, `Finsupp.finsetSum_apply`), a missing hypothesis
  in `swap_loss_complete`, and `addedAt_le_exponent_gap` now takes `hn : IsHCN n` (it needs exponent monotonicity
  when no selected level has that boundary prime).
Result: 0 errors, two `sorry`s: `swapNumber_gain_level_domination` (the plateau argument) and the conjecture.
`#print axioms`: ramanujan_shape_of_hcn, swap_loss_complete, swapNumber_ramanujanShape and
lemma3_level_swap_inequality use only the standard axioms; the finiteness theorems use sorryAx through the plateau lemma.

## v2, plateau lemma proved (2026-12-24)
`swapNumber_gain_level_domination` is now proved in `HunLevelSwap_v2_compiled.lean` (same file as `hunlean/Hunlean/HunV2.lean`),
with three helper lemmas: `levelSet_subset_erase`, `levelBox_factorization_P` and `levelBox_plateau`.
Result: 0 errors, one `sorry`, the conjecture. `#print axioms`: both finiteness theorems use only propext, Classical.choice, Quot.sound.
