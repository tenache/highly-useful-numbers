
### Lemma D in Lean (sketch; not compiled)
```lean
theorem gain_needs_lead {n : ℕ} (C : LevelSwapCertificate n) {d : ℕ} (hd : d ∈ gainDivisors C) :
    d < n ∧ ∃ k ∈ C.S, c n k < c d k := sorry
-- proof: gain_divides_swapped_number gives d ∣ C.m, so d ≤ C.m < n (swapNumber_lt); the level comes from LevelBoxCondition.
def IsFrontier (n : ℕ) : Prop := ∀ h, IsHCN h → h < n → ∀ k, 2 ≤ k → c h k ≤ c n k
theorem frontier_never_ruled_out {n : ℕ} (C : LevelSwapCertificate n) (hf : IsFrontier n) :
    (gainDivisors C).card = 0 := sorry
-- Hence UniformLevelBoxConjecture → every HCN record past 10^961 is not a frontier record (n ∈ lossDivisors gives card ≥ 1).
```

### The counting step: status
**Open lemma (pure-step counting).** Let n → n′ = nP′ be a pure step between HCN records past 10^961. Then some
admissible S with Δ_S(n) ≥ 0 has |E(n′)| ≤ |A_S(n)| + |F(n)|.
- Equivalently, by (A4), Δ_S(n′) ≥ Δ_S(n).
- Summed over a run of pure steps it reads: L(n) grows no faster than |Box(n, S)|, which only grows.

```lean
def PureStepCounting : Prop :=
  ∀ n n', 10 ^ 961 ≤ n → IsHCNRecord n → IsHCNRecord n' → PureStep n n' →
    ∃ D : LevelSwapData n,
      (lossDivisors (buildLevelSwapCertificate (IsHCNRecord.1 ‹_›) D)).card ≤
        (gainDivisors (buildLevelSwapCertificate (IsHCNRecord.1 ‹_›) D)).card ∧
      (ESet n' (Nat.nth Nat.Prime (c n 1))).ncard ≤
        (ASet n D.S).ncard + (FSet n (Nat.nth Nat.Prime (c n 1))).ncard
```

**Measured, every pure step between records from 962 to 22,001 digits** (`efcheck.py`, `inheritL.py`):
- Pure steps: 4,795 from 290 digits (4,629 past 962).
  - The loss identity |Loss(n′)| − |Loss(n)| = |E| − |F| holds on all 4,795. It is a theorem; this checks the code.
- **The E-bound:**
  - E is nonempty in 249 steps (5.2%); 717 elements in all.
  - Largest |E| per step by band: 9 (290–5,200), 21 (5,200–9,000), 15 (9,000–15,000), 13 (15,000–22,000).
  - Mean |E| per step is 0.10–0.21, with no upward trend.
  - Median |Loss| is 87, 99, 106 and 133 in the same bands.
- **Lemma T:** 0 violations. E* has 830 elements against 717 in E, so the necessary condition is tight to 14%.
- **Where L grows:** 204 steps past 962 digits. At all 204, the best S at n (≤ 3 single levels) has
  |A_S| ≥ ΔL, i.e. Δ_S does not drop.
  - Minimum margin |A_S| − ΔL by band: 6, 18, 24, 26.
  - Minimum Δ_S(n) at those steps: 66, 2,125, 3,845, 5,427.
- **What would close it.** An injection from E(n′) into A_S(n) ⊔ F(n).
  - Lemma T places each d ∈ E within a factor 4 of an HCN below d/P′², which is itself divisible by P′. That is the
    natural handle.
  - I did not find the injection tonight.
  - An easier target, since Δ_S(n) is large: |E| ≤ Δ_S(n) + |A_S| + |F|. The data has slack of at least 64 here, and
    ≥ 2,000 past 5,200 digits. Proving it needs a lower bound on Δ_S, which is the original problem.

### A complete structural certificate from 962 to 22,001 digits
**Induction schema (a theorem).** Let n_0 < n_1 < … be the consecutive HCN records past 10^961. Suppose:
- (i) at n_0, some admissible S has Δ_S ≥ 0;
- (ii) at every pure step n_i → n_{i+1}, `PureStepCounting` holds;
- (iii) at every non-pure step, some admissible S has Δ_S(n_{i+1}) ≥ 0.

Then the uniform level-box conjecture holds at every n_i.
- Proof: induction. At pure steps, (A4) and (A5) carry S forward. If L does not grow, Δ_S cannot drop, because A_S
  and F are ≥ 0.

**Checked on the exact data** (`inheritL.py`, `nonpure.py`):
- 5,104 records from 962 to 22,001 digits.
- 4,629 pure steps:
  - Where L does not grow (4,425 steps), (A4) settles them with no computation.
  - Where L grows (204 steps), checked as above.
- 475 direct checks: the first record, 88 level-2 resets, 90 resets at levels 3–24, and 297 flickers.
  - All 475 are ruled out by one prime at each of ≤ 3 levels: 437 with 3 levels, 38 with 2. Minimum gain 10.
- **So every HCN record from 962 to 22,001 digits is ruled out by a level swap with |S| ≤ 3, one prime per level.**
  - Verifying the certificate needs only 679 explicit swap evaluations (204 + 475), not 5,104.
  - This extends the 5,200-digit certification in `certify\`.
  - It is the empirical form of steps (i)–(iii): the open content of the conjecture now sits in exactly two
    statements, `PureStepCounting` and (iii).

## Files
In `C:\Users\thibbard\AppData\Local\Temp\claude\s\477360607333\scratchpad\plan\agentB\`:
- Scripts: `gaptest.py`, `gapstats.py`, `leadtab.py`, `frontier_rec.py`, `resetfull.py`, `efcheck.py`,
  `inheritL.py`, `nonpure.py`.
- Data in `far\`:
  - `lev22000.npy`, `h22000.npy`;
  - `gap22000.pkl`, `resetfull.pkl`, `ef22000.pkl`, `inh962.pkl`, `inh15k.pkl`, `nonpure.pkl`;
  - the log `gen22000.log`.
- Widened Rust copy: `rust_b\` (`src\main.rs`: `KL = 32`, 28 columns, `hcount2`). The repo is untouched.

## Weakest point
The certificate to 22,001 digits is finite evidence. Both open statements are about size growth, not combinatorics.
- `PureStepCounting` holds with margins that grow (6 → 26). But I have no injection E → A_S ⊔ F, only Lemma T's
  factor-4 confinement.
- (iii) is checked case by case. Its proof would need the lead lemma made quantitative: an earlier HCN leading by
  enough at some level ≤ 7. Tonight's data says that this, not prime gaps, is what decides the resets.
