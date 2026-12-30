# Team A (analytic): proposals

All numbers below were computed today from `study/hcn_table.npz`, `next_hun/certify/levels.npy` and `h.npy`
(194,763 HCN to 5,200 digits), with the scripts in this folder:
- `shcn.py`: builds the SHCN chain from the critical values log(1+1/k)/log p. Every step raised exactly one level by one, as the four exponentials theorem predicts. 1,522 HCN in the table are SHCN.
- `benefit.py`: Nicolas benefits.
- `freeze.py`: small-prime deviations.
- `active.py`, `shcn_active.py`, `shcn_swap.py`: restricted swaps.
- `witness.py`: SHCN witnesses.

Notation: δ(A) = c(A) − c(N), the level vector of HCN A minus that of its preceding SHCN N. w_k = log(1+1/k).

Two exact facts used throughout, both checked on all 194,763 HCN:
- **d(n) = ∏_k (1+1/k)^{c_k(n)}**, so log d(A)/d(N) = δ(A)·w.
- **Budget lemma (elementary).** If N < N⁺ are consecutive SHCN, N⁺ = N·ρ, and ρ raises level k*, then every HCN A in [N, N⁺) satisfies 0 ≤ δ(A)·w < w_{k*} ≤ log 2.
  - Proof: d(N) ≤ d(A) < d(N⁺). Since SHCN ratios are prime (four exponentials), d(N⁺)/d(N) = 1+1/k*.
  - Consequence (checked): no HCN is ahead of its SHCN at level 1 without being behind at some other level. 0 of 194,763 are.

---

## Proposal 1: the asymptotic freezing lemma. The swaps behind all current evidence provably die out.

### 1. Statement

**Lemma F.** Fix a prime λ. Call an HCN *λ-calm* if the SHCN interval it lies in is farther than C·x^{−γ}/log λ from every critical value ε_{λ,k} = log(1+1/k)/log λ. Here C and γ > 0 are the constants of Nicolas 1971, Theorem 1.
- (a) Let n be a large HCN record that is λ-calm. Then every level swap whose added primes all equal λ wins no HCN: won = 0, so gain = −L(n) ≤ −1. The same holds for any finite set F of added primes, provided n is λ-calm for every λ in F.
- (b) Among SHCN intervals up to x, the share that are not λ-calm is at most about 2C·x^{−γ}·a_λ², where a_λ ≈ log x/(log 2·log λ). This share tends to 0.
- (c) The same holds for the next-in-line prime at any level k with x_k = o(x^γ). Provably that covers levels k with θ_k = log(1+1/k)/log 2 < γ. Empirically (γ ≈ 0.29) it covers every level k ≥ 5.

**Proof sketch.**
- Nicolas Proposition 6: v_λ(A) = v_λ(N_A) + 1 is possible only if ε log λ − log(1+1/(a+1)) ≤ C·x^{−γ}. The reason: the benefit is a sum of non-negative contributions, one per prime, and Theorem 1 bounds the total.
- Take an HCN h that the swap wins. Then h < n, v_λ(h) = v_λ(n) + 1, and N_h ≤ N_n.
- Since n is calm, v_λ(n) = v_λ(N_n) = a. So h must be ahead at λ, and its ε lies at most C·x^{−γ}/log λ above ε_{λ,a+1}.
- But ε_h ≥ ε_n > ε_{λ,a+1}. So n's own interval is in that window too, which contradicts calmness.
- Part (b) is window length divided by the spacing of λ's critical values, which is about 1/(a² log λ).

**Why it is a step.** It is a proved statement about which swaps can carry a proof, and it changes the target.
- All current support for the level-box conjecture comes from swaps that add 2, 3, 5 or 7. This includes the narrow swap ("square the next prime in line, plus 2, 3, 5"), which never failed in the far probes from 9,000 to 65,800 digits. For almost all large records, those added primes win nothing.
- So the conjecture must eventually be carried by the levels whose windows grow (θ_k > γ_true). With the measured decay these are levels 1 to 4. Under Nicolas's heuristic γ ≈ ½(θ+θ′) ≈ 0.45, only levels 1 and 2 remain.
- That is a lower-dimensional problem, governed by θ = log(3/2)/log 2 and θ′ = log(5/4)/log 2. It is cleaner than the current 23-level box.

### 2. What I checked now

**Benefits.** I computed the benefit of every HCN relative to its preceding SHCN, exactly. All are ≥ 0 (the minimum is −3·10⁻¹³, rounding error).
- The maximum benefit falls from 4.6·10⁻² (50–100 digits) to 1.6·10⁻² (3,500–5,300 digits).
- Per SHCN interval it decays like x^{−0.24}. Its upper envelope is about 0.23·x^{−0.29}.

**No freezing yet in the data.** The exponent of 2 differs from its SHCN value in 59–69% of HCN in every size range from 100 to 5,300 digits. For 3 the figure is 49–55%.
- The predicted free share 2·B·a² is about 12 today, far above 1.
- Extrapolating from x ≤ 12,000, it falls below 1 near these sizes:

| Prime | x where 2·B·a² ≈ 1 | Digits |
|---|---|---|
| 2 | 10^10.5 | about 10^10 |
| 3 | 10^8.5 | |
| 5 | 10^6.5 | |
| 7 | 10^5.5 | |

**Where the kills come from.** I reran the best swap for all 1,216 HCN records from 961 to 5,200 digits, with two restricted sets of added primes:
- Only next-in-line primes at levels 2–4 (up to 3 per level, 4 in all): the swap fails on **214 of 1,216 records** (83 of 208 between 4,500 and 5,200 digits; worst gain −162).
- Only primes at levels ≥ 5 (the top exponents of 2, 3, 5, 7, …): it fails on 15.
- So today's kills rest on the small primes.
- Caveat: asymptotically, the HCN with extra small primes also disappear, and they are part of what records miss. The 17.6% failure rate is therefore not a forecast. It only means the data gives no support to the active-level version.

**Lean side.** Nicolas Proposition 5 is already in the Erdős 381 Lean repo (`nicolas_prop_5_of_benefit_bound`). Proposition 6 is a short extension of it.

### 3. First concrete step and cost
- Write Lemma F with its full proof and the density estimate (half a day).
- State precisely the **active-level box conjecture**: "for every large record that is calm at all frozen levels, some swap that drops the i largest primes and adds next-in-line primes at levels with θ_k > γ* has gain ≥ 0." This is Nicolas's M_h family (trading v squares for ⌊vθ⌋ primes), not single boxes.
- Then rewrite `UniformLevelBoxConjecture` in the Lean file so that it splits into the calm and non-calm cases (1–2 days).

### 4. What would kill it
- If Nicolas Proposition 6 did not hold uniformly for the ε chosen at the edge of the SHCN range. I checked the argument: it uses only the additivity of the benefit and Theorem 1, valid for any ε with N_ε = N.
- If won HCN could come from far back. I checked this too: v_λ(N_h) ≤ v_λ(N_n) rules that out.
- If the lead does not count a "this route cannot work" theorem as an advance.

### 5. Confidence
- 85% that Lemma F is correct and written up within a week.
- 55% that it counts as a real advance. It steers the proof and reduces its dimension; it does not prove finiteness of anything.

---

## Proposal 2: probe the regime that decides finiteness (x ≈ 10^7–10^10), in Nicolas's coordinates

### 1. Statement (computation and research question)
In the range where 5, 7 and 11 are mostly frozen and 2, 3 are partly frozen, do HCN records survive every swap that uses only the active levels? Answering this either:
- supports the active-level conjecture from Proposition 1, or
- reveals asymptotic HUN candidates. That would put finiteness in doubt, or call for different competitors.

**Method.**
- Represent every HCN as N·r/s. The sign patterns live on primes near the thresholds x_k.
- Exact d via δ·w. Sizes via sums of logs of the moved primes.
- Per SHCN interval, the HCN are the d-records among candidates with benefit ≤ B_cut. Take B_cut to be 10 times the fitted envelope 0.23·x^{−0.29}.
- Only local HCN matter for the swap gain:
  - Lost HCN lie in the P-era.
  - Won HCN at level 2 lie within the level-2 window (about W₂·x^{0.415} intervals), so they can be sampled as `probe.py` already does.

### 2. What I checked now
- **Size of the job.** At x = 10^8: about 15 level-2 window primes times 2,000 intervals, roughly 3·10⁶ HCN. At 10^10: about 4·10⁷, so sampling is needed.
- **Candidates per interval.** At 10^12 the benefit bound allows level-2 excursions of about 60 primes, level 3 about 5, level 4 about 2. The d-budget then fixes δ₁, which gives about 10⁴ candidates per interval. Cheap.
- **Existing code.** `search.py` carries 3,000,000 primes (x up to about 5·10⁷), so `probe.py` might already reach x ≈ 10^7 (about 4·10⁶ digits) as it stands.

### 3. First concrete step and cost
1. Run `probe.py` at 10⁶ digits (x ≈ 2.3·10⁶). Measure the share of HCN with v_7 ≠ SHCN value (predicted below 0.6) and the failure rate of the active-level-only swap. Cost: hours, if it scales.
2. If it does not scale, write a generator in relative coordinates and validate it exactly against `hcn_table.npz` at x ≈ 10⁴. Cost: 2–3 days.

### 4. What would kill it
- If B_cut can't be made safe: HCN found near the cutoff mean the lists are incomplete.
- If sampling noise exceeds the gains.

### 5. Confidence
60% that it gives a clear answer (support or warning) within a week. Not a proof.

---

## Proposal 3: only finitely many superior HCN are HNN (subfamily theorem)

### 1. Statement
**Target.** Only finitely many SHCN are HNN. The data suggests more: past 100 digits, no SHCN is even an HCN record.

This is a natural subfamily, it is clean because δ(N) = 0, and its loss is small. It is the lead's own example.

### 2. What I checked now
**Records and HUN.**
- Up to 100 digits: 10 SHCN are HCN records and 8 are HUN.
- From 100 to 5,300 digits: none of the 1,451 SHCN is an HCN record. The shortfall to the running record is at least 204, with median 12,326.
- The best earlier HCN is a median 64 HCN (1.8 digits) back.

**The swap 2N/P beats every one of these SHCN.**
- Gain is at least 69, with median 4,796. The minimum gain rises with size: 69, 278, 1,999, 3,177, 6,666.
- Loss has median 17 and maximum 72.

**Restricted swaps.**
- With added primes only at levels 2–4, 51 of 1,451 SHCN fail (worst −44). None fails between 2,500 and 4,000 digits.
- By Proposition 1, ×2 dies asymptotically, so a proof must use level 2.

**The SHCN chain alone cannot supply witnesses.** Within its won box, the chain gives 0–9 witnesses per record (`witness.py`). A proof needs non-SHCN HCN.

### 3. First concrete step and cost
- The missing tool is a **pattern-existence lemma**: between consecutive level-2 steps, at least L(N) HCN are ahead of N at level 2 by exactly one and behind it at level 1.
- No existing tool proves that an HCN with a prescribed δ exists. Erdős and Nicolas give HCN in every short interval, but with no control over their shape.
- Spend 1–2 days looking for such a construction: Mantovanelli's paths of unit exponent changes, and the HCN immediately before a level-2 SHCN step. Stop if nothing emerges.

### 4. What would kill it
- If pattern existence is as hard as the gain side of the level-box conjecture. I suspect it is.

### 5. Confidence
15% for a proof within a week. 95% that the statement is true.

---

## Weakest point of Proposal 1

Lemma F is a short corollary of a 1971 theorem, and it proves only what will not work.
- It shows that swaps adding small primes win nothing for almost every large record. It says nothing about whether swaps at levels 1–4 eventually win.
- Its practical bite starts only near 10^10 digits. That threshold is extrapolated from x ≤ 12,000, using a fitted benefit exponent of −0.29.
- The data test of the alternative is not faithful to the asymptotic HCN population.

So its value depends on the lead accepting "this is the regime and these are the coordinates a proof must work in" as progress. Proposition 2's probe is what turns it into evidence, either way.

---

# Round 2 (discussion): critique of Team B's Proposal 1, combined conjecture, play track

Scripts:
- `inherit_active.py`: active-swap inheritance along record steps; output `inherit_active.pkl`.
- `gaps.py`: the prime-gap test.
- `far/`: Rust probe output.

## 1. Does Lemma F break Team B's induction?

**Theorem A is an identity, so Lemma F cannot break it. But Lemma F empties the base of the induction.**
- For a calm record and an S made only of small primes, N_T = 0 and A_S = 0 at every step, so gain_S = −L(n) forever.
- Inheriting such an S is useless. The induction has to run on active-level S: next-in-line primes at levels 2–4.

**Check on exact data, 1,215 record transitions from 962 to 5,200 digits.** Each row takes the best active S at n and evaluates it at n′:

| Step type | Steps | Active S good at n | Still good at n′ | Change g(n′) − g(n) |
|---|---|---|---|---|
| Pure P-step | 1,013 | 861 | **861** | min −8, median +22 |
| Reset at level 2 | 30 | 30 | **10** | median −432, min −2,359 |
| Reset at level 3 or 4 | 5 | 5 | 4 | median −1,195 |
| Reset at level ≥ 5 (small-prime exponent) | 39 | 33 | 33 | min −26 |
| Flicker | 128 | 73 | 56 | |

- **12 of the 13 stretches where active swaps fail are born at a level-2 reset**; the other one at a flicker.
- After it is born, a stretch is carried along pure steps until the next square has been overdue long enough.
- Theorem B cannot cover this case. Its S must avoid the reset level, while the active S contains level 2, whose next-in-line prime q_2 changes at the reset.

**Conclusion.** Theorems A and B carry active swaps through everything except level-2 resets. Once small primes freeze, the whole difficulty sits at one kind of event: **the record squares a new prime.**

## 2. Combined conjecture (cleaner than the level-box one)

Definitions:
- A record n is **calm** if for every λ ≤ 7, its SHCN interval lies outside λ's windows (Lemma F).
- An **active** swap adds next-in-line primes at levels 2–4 only. Several per level are allowed; their product must be < P.

**Conjecture C.** There is an X such that for every pair of consecutive HCN records n → n′ with n′ > X:
- **(C1) Pure steps.** The active S that rules out n satisfies A_S ≥ L(n′) − L(n). This is Theorem A plus a bound on Team B's E-set (|E| ≤ 9 to 5,200 digits).
- **(C2) Resets at a level k ≠ 2, and flickers.** Some active S avoiding the changed levels satisfies gain_S(n) ≥ A_k^(r) (Theorem B).
- **(C3) Level-2 resets n′ = n·q.** Some active S has gain_S(n′) ≥ 0. In words: when the record squares q, the next square q′ (or a cube or fourth-power box) is already overdue enough that N ≥ L(n′).

A record that is not calm may also add small primes. Together with Lemma 3, C1 + C2 + C3 imply that HUN are finite.

**Why it is cleaner.** All the open content is in C3: one event type and one quantity. That quantity is the overdue age of the next square at a level-2 reset, which is exactly the Nicolas window question Team B asked for. C1 and C2 are Team B's theorems plus a measured error term.

**Honest status.** In the data, C3 fails at 12 of 30 level-2 resets when small primes are forbidden. Here small primes are free, so that is allowed: those records are not calm. Asymptotically C3 hinges on the width W₂ of the level-2 window.
- If W₂ grows (benefits ~ x^{−0.29} give W₂ ~ x^{0.15}), the next square is overdue by many P-steps at every reset, and C3 should hold.
- If W₂ stays at 1–2 primes, C3 fails a positive fraction of the time, and infinitely many HUN become plausible.
- **This is now the decisive analytic question:** a lower bound on W₂ (how many squares ahead of its SHCN an HCN can be) as x → ∞.

## 3. Play track

**Idea: large prime gaps breed HUN; small-gap clusters kill them.** This connects to the bounded-gaps question.
- At a level-2 reset the record squares q. The next square q′ enters HCN later the bigger the gap q′ − q is.
- So a large gap right after the last squared prime should leave nothing overdue and let a HUN be born.
- Clusters of nearby primes (the Maynard–Tao setting) should do the opposite.

**Test (ran, under 1 minute; `gaps.py`).** Normalized gap g = (q′ − q)/ln q:

| Sample | Result |
|---|---|
| 30 level-2 resets, 962–5,200 digits | failed resets: median g 1.13; successful resets: median g 0.79 |
| Resets with g ≥ 2 | 4 of 7 fail |
| Resets with g < 2 | 8 of 23 fail |
| HUN bursts (one row per squared prime) | g = 1.11, 0.54, 1.06, 1.56, 1.36, 1.78 |
| All consecutive primes in that range | median g 0.95 |

Verdict: a weak signal in the predicted direction, on too few cases to count.

**Second quick test: simultaneous records.** The analogy is Dvoretzky–Erdős: independent random walks are all at their maximum together infinitely often in 2 dimensions, only finitely often in 3. The variable B(n) counts the levels at which a record trails some earlier HCN.
- HUN have B from 0 to 5.
- Non-HUN records have median B = 5 at every size.
- No signal.

## 4. Far check of the active family (Rust `hun probe D 3000 30 4`)

Each run covers every HCN in one 30-digit zone, not only records. All results are certain: lost_edge = 0, touch = 0, unsure = 0.

| D (digits) | HCN in zone | Active fails | Active min gain | Full fails | Narrow fails | Share deviating from SHCN (2, 3, 5, 7, 11) |
|---|---|---|---|---|---|---|
| 5,000 | 1,172 | 228 (19.5%) | −99 | 0 | 0 | .58 .60 .33 .02 .29 |
| 20,000 | 1,626 | 103 (6.3%) | −40 | 0 | 6 | .66 .42 .34 .00 .34 |
| 40,000 | 1,525 | 134 (8.8%) | −71 | 0 | 12 | .67 .32 .22 .53 .00 |

- The active-only failure rate falls from 5,000 digits but is not monotone. Each figure comes from a single zone, so the trend is noisy.
- The exponent of 2 is still free in about two thirds of HCN at 40,000 digits. Freezing has not started, as Lemma F's estimate predicts.
- The full family never fails. The narrow family starts failing (12 at 40,000 digits), so "narrow" is not a safe conjecture either.
- Output: `far/p5000.*`, `far/p20000.*`, `far/p40000.*`.

---
**Correction (round 3).** The heuristic exponent from Nicolas 1971, Section 5, is γ = ¼(θ+θ′) ≈ 0.227, not ½(θ+θ′) ≈ 0.45. The extract is garbled; Nicolas's own "k′ = 5" fixes the value. So the active levels are 1–5, not "only 1–2". Details are in round3.md.
