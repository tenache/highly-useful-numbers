# HCN / HNN level-swap Lean formalization

File: `HunLevelSwap.lean`

## What the current source formalizes

- Defines `IsHCN`, `h`, `IsHNN`, `IsHUN`, and `IsHCNRecord` using `Nat.divisors`.
- Defines prime-exponent profiles and their level counts.
- Proves Ramanujan's exponent-shape statement needed here: prime exponents of
  an HCN are non-increasing as the prime increases. The proof exchanges an
  inverted pair of prime exponents, constructs a smaller integer, and proves
  its divisor count is unchanged.
- Derives the no-skipped-prime consequence: if a prime divides an HCN, every
  smaller prime divides it too.
- Proves Lemma 1 (divisibility iff level-count domination) for profiles with
  Ramanujan shape.
- Proves Lemma 2 and `HUN -> HCN h-record`.
- Defines raw `LevelSwapData` containing `P`, `S`, `q`, the boundary
  conditions, the size condition, and the fact that the exponent of `P` is one.
- Proves positivity and size properties of the raw swap, computes its
  factorization, proves that `P` no longer divides it, and proves
  `swap_loss_complete`: every old HCN divisor lost by the swap must contain
  `P`.
- Proves the exponent-shape certificate field for the raw swap. The key
  helper `addedAt_le_exponent_gap` bounds the number of selected levels with
  boundary prime `r` by the exponent gap to any earlier prime `p < r`.
- Provides `buildLevelSwapCertificate`, which constructs a proof-carrying
  certificate from raw swap data once the remaining gain-domination lemma is
  supplied.
- Proves Lemma 3's finite-set gain/loss accounting, in the form
  `h n + gain.card <= h m + loss.card`.
- States the uniform level-box conjecture on raw `LevelSwapData`, with the
  non-strict inequality `loss.card <= gain.card`.
- Proves both the fixed `10^961` consequence and a threshold-free eventual
  finiteness consequence, conditional on their respective level-box
  conjectures.

## Remaining `sorry`s

There are **two** `sorry`s in the present file. One is an unfinished Lean proof
of an elementary bridge lemma; the other is the actual research conjecture.
No `axiom` is introduced.

1. `swapNumber_gain_level_domination` — prove that every HCN in the level box
   divides the swapped number. The key step is the plateau argument: if a
   gain profile exceeds the old profile at level `k`, monotonicity forces every
   intermediate level between the old exponent of `q k` and `k` into `T`, and
   the boundary prime is unchanged throughout that plateau. The level-one
   count uses the fact that only the largest prime is removed from the support.
2. `uniform_level_box_conjecture` — the actual open conjecture: for every HCN
   record at or above `10^961`, there is raw swap data with at most four raised
   levels and `loss.card <= gain.card`.

The first is a proof-engineering gap, not an intended extra mathematical
assumption. It is a separately named theorem with a documented `sorry`, not a
hidden axiom. Once it is proved, the uniform level-box conjecture is the only
remaining `sorry`.

## The conjecture statements

`UniformLevelBoxConjecture` is the fixed-bound version, starting at
`10^961`. Its conditional theorem proves every HUN is below `10^961`, so it
would establish completeness of an exhaustive enumeration through 961-digit
integers.

`EventualUniformLevelBoxConjecture` allows any threshold `N`. Its conditional
theorem proves `{n | IsHUN n}.Finite` without specifying the cutoff.

Both use the non-strict inequality `loss <= gain`: equality already gives an
earlier integer with at least as many HCN divisors, which rules out an HNN.

## Mathlib and Ramanujan's theorem

Mathlib provides the factorization/divisibility infrastructure (`Nat.factorization`,
`Nat.factorization_le_iff_dvd`, and the `Finsupp` APIs) but does not provide the
HCN predicate or Ramanujan's HCN exponent-shape theorem. The latter is proved
inside this file by the exponent-exchange argument.

## Compilation status

**Update (2026-12-24):** this source had 33 compile errors. The fixed version, `HunLevelSwap_v2_compiled.lean`,
compiles, and its plateau lemma has since been proved, so one `sorry` is left: the conjecture (details in `HunLevelSwap_README.md`). The text below is the original author's note.

This source has **not** been compiler-checked in the authoring environment:
`lean`, `lake`, and `elan` were not available. In particular, the Mathlib API
names and tactic scripts still need validation in the requested Lean 4.37.1 /
current Mathlib project. Do not treat this artifact as compile-verified.

Run in the target project:

```bash
lake env lean HunLevelSwap.lean
```
