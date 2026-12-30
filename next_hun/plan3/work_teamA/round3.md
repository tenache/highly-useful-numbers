# Round 3 (Team A): C3 and prime gaps; Lemma F

Scripts in this folder:
- `reach.py`: level-2 reach, and the 30 level-2 resets.
- The cost check is an inline command, recorded below.
- Earlier: `benefit.py`, `inherit_active.py`, `gaps.py`.

Notation:
- θ = log(3/2)/log 2 ≈ 0.585 and θ′ = log(5/4)/log 2 ≈ 0.322. More generally θ_k = log(1+1/k)/log 2.
- For an SHCN N = N_ε: x = 2^{1/ε}, x_k = (1+1/k)^{1/ε} = x^{θ_k}, and **y = x_2 = x^θ**, the level-2 threshold.
- ben(A) is Nicolas's benefit of A relative to its preceding SHCN.

## Correction first (it changes PLAN3, points 1 and 4)

**Nicolas's ideal-case exponent is γ = ¼(θ+θ′) − η ≈ 0.227, not ½(θ+θ′) ≈ 0.45.** I misread the garbled extract in rounds 1–2, and PLAN3 copied the error. Two checks:
- Nicolas says that with this γ, "k′ = 5" in Theorem 3. k′ is the last level whose windows still hold several primes, so θ_{k′} > γ > θ_{k′+1}. Indeed θ_5 = 0.263 > 0.227 > θ_6 = 0.222. With γ = 0.45 he would have k′ = 2.
- His conjectured counting exponent, Q(X) = (log X)^{1 + ¼(θ+θ′)}, comes from the same lattice heuristic (see "Which γ" below).

Consequences:
- The asymptotically **active levels are 1–5**: levels 2–5 have θ_k > 0.227, level 5 only barely.
- The γ that matters for C3 is about 0.227, which is good news (see below).

---

## C3 and gaps

### 1. The cost of being ahead at level 2

Squaring a prime λ > y adds ε·log λ − log(3/2) = ε·log(λ/y) ≈ ε(λ − y)/y to the benefit. This is Nicolas's formula (11) with U_λ = 1. Contributions of different primes add up, every term is ≥ 0, and ben(A) ≤ B(x) for every HCN A. Here B is the largest benefit an HCN can have: it fits ≈ 0.23·x^{−0.29} up to 5,300 digits, and Nicolas's Theorem 1 gives B ≤ C·x^{−γ_N}.

An HCN can be ahead at level 2 in two shapes, with two scales:
- **Run reach.** Squaring every prime in (y, y+R] costs about ε·R²/(2y·ln y). So R_run = (2·B·y·ln y/ε)^{1/2}, which is about y^{(1−γ/θ)/2}.
- **Jump reach.** One prime beyond a gap of size G costs ε·G/y, which is linear in G. So R_jump = B·y/ε = (B/ln 2)·y·ln x, which is about y^{1−γ/θ}·log y.

**Checked:**
- **Run reach fits the data.** The largest level-2 lead q_last − y is 9.2, 13.9, 13.3 and 12.7 in the bins 300–1k, 1–2k, 2–3.5k and 3.5–5.3k digits. The run scale gives 13–22 there, the jump scale 20–44, and RH's gap scale √y·ln y gives 37–79.
- **The level-2 cost never exceeds the benefit.** Over all 188,472 HCN past 300 digits, the level-2 part of the benefit is at most the total (largest ratio 1.00).
- The largest level-2 cost is 55–66% of the largest benefit in each size band. HCN that are ahead spend a median 19% of their benefit on the lead.
- So **the right benefit scale is the maximum B**, up to a constant of about 0.6. The typical benefit is about 0.43·B, which also differs by a constant only. Either way the exponent is the same.

### 2. C3 at one reset is a reachability inequality

At a level-2 reset, the record n′ squares q. Its lead is ℓ = q − y, and the next prime is q′ = q + g. An earlier HCN can be ahead of n′ at level 2 (carry q′²) only if its level-2 cost fits inside B:

  ε·(run cost up to q) + ε(ℓ + g)/y ≤ B, that is **g ≤ g_max := R_jump·(1 − ℓ²/R_run²) − ℓ.**   (★)

So the lead's formula (window y^{1−γ/θ}) is right for the gap, which lives on the jump scale. It must be discounted by the record's own lead ℓ.

**Counting comes for free asymptotically.** Suppose q′ becomes reachable a margin Δy before the reset. Since y = x^θ, the overdue age is Δx/ln x = Δy·x/(θ·y·ln x) P-steps. For Δy of order R_jump this is about x^{1−γ}/ln x P-steps, while the loss is L ≲ P^{0.38} (data, up to 5,200 digits). So once (★) holds with any polynomial margin, N_{q′} ≥ L follows. This needs HCN ahead by exactly one square to appear at a rate of at least x^{−(0.62−γ)} per P-step. Asymptotically, **C3 is a reachability statement, not a counting one.**

**Checked on the 30 level-2 resets from 962 to 5,200 digits** (`reach.py`; R = the largest lead among the 3,000 HCN before the reset):
- Whenever g > R − ℓ, q′² had never appeared in any earlier HCN: **8 of 8**. This explains 8 of the 10 resets where q′² had not appeared.
- ℓ/R has median about 0.45: records square q roughly halfway into the window, not at its front.
- Active swaps still fail at 7 of the 20 resets where q′² had appeared. At these sizes the counts still matter: overdue ages are 10–280 digits, against x^{1−γ}/ln x ≈ 80 P-steps predicted.

### 3. Which γ, which gap bound

**Gap bound needed.**
- **RH** (now proved) gives p_{n+1} − p_n = O(√p·log p) (Cramér 1920 under RH; Palomar entry PALOMAR-2026-12-10-000052).
- Assume ℓ ≤ (1−η)·R_run. Then g_max ≥ η′·R_jump, which is about y^{1−γ/θ}·log y. So **RH suffices if and only if γ < θ/2 ≈ 0.2925**, with strict inequality. At γ = θ/2 exactly, the constants lose: η′·0.228/(θ·ln 2) ≈ 0.56·η′ against RH's constant of about 1.
- **Cramér-type gaps** (g = y^{o(1)}) make every γ < θ suffice.

**Measured γ.** Fitting the largest benefit gives 0.236 per SHCN interval and 0.294 for the upper envelope. These straddle θ/2, so the data alone does not settle it.

**Asymptotic γ (lattice heuristic, matching Nicolas).** Once small primes freeze, log d(A/N) = Σ δ_k·log(1+1/k), and its independent directions are:
- log 2 (level 1; it absorbs everything else),
- log(3/2) (level 2),
- log(5/4) (level 4),
- log 7 (levels 6–7, marginal).

Levels 3 and 5 add cheaper representatives of existing d-values, not new ones: 4/3 = 2·(2/3) and 6/5 = (3/2)/(5/4). Moving V_k primes at level k costs about ε·V_k²·ln x_k/(2x_k), so V_k ≍ √(B·x_k). The d-values are then spaced about 1/(V_2·V_4), and that spacing must be about B (Nicolas's Proposition 2). This gives B ≍ (x_2·x_4)^{−1/4}, so **γ* = ¼(θ+θ′) ≈ 0.227**. That is Nicolas's own ideal-case exponent, and it matches his conjecture Q(X) = (log X)^{1.2267}, since there are about V_2·V_4 ≍ x^{¼(θ+θ′)} HCN per interval. The measured exponents (0.24–0.29) sit above γ*, consistent with small primes, still free in the data, adding extra fine d-moves.

**Result.** With γ* = 0.227, g_max ~ y^{1−0.227/0.585} = **y^{0.61}**. RH's √y·log y then fits with a margin of **y^{0.11}**. So C3's reach part follows from RH. It does not need Cramér, unless γ_true > θ/2, which neither the data nor the heuristic suggests.

### 4. Every reset, or only on average?

**Every reset.** C1–C3 must rule out each level-2 reset. Every prime q is squared at exactly one reset of the record sequence, and nothing averages over resets.
- Average results do not help. Suppose θ/2 < γ < θ. Selberg's RH bound Σ_{p_n≤Y} (p_{n+1}−p_n)² ≪ Y·log³Y still allows about Y^{2γ/θ−1}·log³Y dangerous gaps (gaps ≥ y^{1−γ/θ}) below Y: infinitely many.
- Each dangerous gap that meets a reset where cubes and fourth powers are not overdue would be a HUN candidate. So **a rare large gap could give a HUN**. Cramér (conjectural) excludes that for every γ < θ; RH excludes it when γ < θ/2.
- Levels 3–4 cannot be relied on to rescue. Their jump reach x_k^{1−γ/θ_k} is about x_3^{0.45} and x_4^{0.30}, both below RH's √x_k. **Level 2 must carry C3.**

### 5. Erdős 1944 and the existence half

Erdős compares two numbers built from the HCN n:
- n₁ = nV/u: unsquare the s largest squared primes and add t new top primes.
- n₂ = nU/v: square the next s primes and drop the t largest.

With s, t chosen by Dirichlet, d(n₁)·d(n₂) = d(n)² and both numbers lie within n(1 ± p^{−A}). One of them has d ≥ d(n), so an HCN lies in (n, n(1+(log n)^{−c})].

**This does not give the existence half.** The HCN produced is simply the least integer with more divisors than n, and its pattern is not controlled. The same d-values are reachable without new squares: 3/2 = 2·(3/4) (one new top prime plus one cube lowered to a square), or 3/2 = (5/4)·(6/5). So nothing forces an HCN to carry q′².

What Erdős does give is a sign: at every n, either squaring more or squaring fewer pays, at negligible cost. That is the mechanism that keeps HCN near the SHCN path. It is not a lower bound on how far ahead they go.

The existence half is a **lower bound on the reach**: HCN do use benefits of order B for level-2 jumps. Nicolas's Theorem 1 is an upper bound, which is what Lemma F needs. C3 needs the opposite direction.

### 6. Precise statement

**Proposition G (conditional).** Assume three things for all large x, with constants c, η, δ > 0 and some γ < θ/2:
- **(R1) Reach.** Let λ > y be a prime whose cost ε·Σ_{y<μ≤λ} log(μ/y) is at most c·x^{−γ}. Then at least one HCN per P-step, among those whose threshold lies within y^{1−γ/θ} of y, squares every prime up to λ and is otherwise at most the current record. That is, the largest benefit is at least of order x^{−γ}, and it is actually spent on level-2 jumps at a positive rate.
- **(R2) Records lag the front.** At each level-2 reset, the record's own level-2 cost is at most (1−η)·c·x^{−γ}.
- **(R3) Loss.** L(n) ≤ x^{1−γ−δ}. Data: L ≤ 184, about P^{0.38}. Heuristically L is about x^{0.23}.

Then RH implies C3 at every large level-2 reset, with S = {the next square}. With C1 and C2 (Team B's Theorems A and B, plus its E-bound), HUN are finite. If γ ≥ θ/2, replace RH by the gap bound p_{n+1} − p_n = o(p_n^{1−γ/θ}) for primes near y; Cramér's conjecture gives it for every γ < θ.

**Status.**
- (★) is elementary.
- The count conversion (overdue age about x^{1−γ}/ln x P-steps) is elementary.
- The gap step is RH (proved).
- **Open: R1–R3.** R1 is the genuine existence half: a lower bound on how much benefit HCN spend on level-2 jumps.
- Data supports R2 (median ℓ/R about 0.45) and R3.
- Heuristically R1 holds with γ = γ* ≈ 0.227 < θ/2.

**What this buys.** The finiteness question for C3 splits in two:
- a statement about primes, now a theorem (RH);
- a statement about HCN alone, R1: a lower bound on the HCN benefit spectrum.

No four-exponentials or Baker input is needed for C3 itself.

**Cheap tests (not run tonight).**
- Measure γ from probe zones far out (night3, 30k–200k digits). Fitting the largest benefit per SHCN interval should trend toward 0.227. The probes' tsv rows may need ben added; the Rust tool has the SHCN chain.
- Record ℓ/R at every level-2 reset in those zones.

---

## Lemma F (full statement and proof)

### Setting (Nicolas 1971)
- For 0 < ε < 1, let N_ε be the SHCN with v_λ(N_ε) = a_λ(ε) := ⌊1/(λ^ε − 1)⌋, and put x = 2^{1/ε}.
- a_λ(ε) = a exactly when log(1+1/(a+1)) < ε·log λ ≤ log(1+1/a). The values ε_{λ,k} = log(1+1/k)/log λ are the **critical values** of λ.
- By the four exponentials theorem, no two critical values coincide. So consecutive SHCN differ by one prime, and each SHCN N corresponds to an open interval I(N) of ε. In what follows, ε always lies in the open interval I(N).
- For M = N·r/s with gcd(r, s) = 1 and s | N, formula (12) reads ε·log(M/N) = log(d(M)/d(N)) + ben M. Formula (11) writes ben M as a sum of one non-negative term per prime of rs. For a prime λ with v_λ(r) = 1, that term is ε·log λ − log(1+1/(a_λ+1)). For v_λ(s) = 1 it is log(1+1/a_λ) − ε·log λ.

### Inputs (Nicolas 1971; A large means A ≥ A₀)
- **(T1) Theorem 1.** There are constants C, γ > 0 such that every HCN A with preceding SHCN N_ε has ben A ≤ C·x^{−γ}, where x = 2^{1/ε}.
  - With Ingham's exponent τ = 5/8 and an effective irrationality exponent μ of log 3/log 2 (finite by Baker–Feldman), γ = θ(1−τ)/μ. Nicolas 1988 records γ ≈ 0.0307.
  - With RH (τ = ½ + o(1)) this improves by the factor 4/3, to about 0.041. Baker–Harman–Pintz (τ = 0.525) gives about 0.039.
  - Lemma F only needs γ > 0.
  - To check in the write-up: that T1 holds for every ε in I(N), not just one. The proof builds its comparison numbers M_h from the given ε, so it should.
- **(P5) Proposition 5.** |v_λ(A) − a_λ(ε)| ≤ 1 for every prime λ.
- **(P6) Proposition 6.** If v_λ(A) = a_λ(ε) + 1, then ε·log λ − log(1+1/(a_λ(ε)+1)) ≤ ben A ≤ C·x^{−γ}. If v_λ(A) = a_λ(ε) − 1, then log(1+1/a_λ(ε)) − ε·log λ ≤ C·x^{−γ}. In both cases ben A is at least the λ-term of formula (11).

### Definitions
- Put γ₁ = γ·θ. Call the SHCN N = N_ε **λ-calm** if dist(ε·log λ, {log(1+1/k) : k ≥ 1}) > C·x^{−γ₁}, measured at the endpoints of I(N), so for every ε in I(N).
- An HCN is λ-calm if its preceding SHCN is.
- A **swap with added set F** is any m < n obtained from n by raising the exponents of some primes of F (any number of times each) and lowering others. The level swaps of Lemma 3 with added primes in F are examples; so are the generalized swaps that use minimum.accumulate.

### Lemma F
Let F be a finite set of primes.
- **(a) No wins.** There is A₁ such that every HCN n ≥ A₁ that is λ-calm for every λ in F satisfies the following. For every swap m < n whose raised primes all lie in F, no HCN divides m without dividing n. Hence h(m) − h(n) = −#{HCN dividing n but not m} ≤ 0. For Lemma 3's swaps it is ≤ −1, since n itself is lost.
- **(b) Density.** Fix λ. Among the SHCN with x ∈ [X, 2X], the share that are not λ-calm is at most 2C·X^{−γ₁}·a_λ(X)²·(1 + o(1)) + O(log X/X), where a_λ(X) ≈ log X/(log 2·log λ). It tends to 0.
- **(c) Levels.** The same holds for the next-in-line prime at a level k, taking λ ≈ x_k. The share of non-calm intervals is then at most 2C·x^{θ_k−γ₁}/(θ_k·log 2), which tends to 0 when θ_k < γ₁.
  - Provably that covers only very high levels.
  - With the measured γ (≈ 0.29), and with the heuristic γ* ≈ 0.227 in the large-a regime where the factor θ is not lost, it covers levels k ≥ 6.

### Proof of (a)
1. Let h be an HCN with h | m and h ∤ n. The quotient m/n is a ratio of primes whose numerator primes all lie in F. So v_λ(h) > v_λ(n) for some λ in F. Put a = v_λ(n).
2. Let N_n = N_{ε_n} precede n. Since n is λ-calm, (P6) excludes v_λ(n) ≠ a_λ(ε_n), so a = a_λ(ε_n).
3. Let N_h = N_{ε_h} precede h. Since h ≤ m < n, N_h ≤ N_n, so ε_h ≥ ε_n, and a_λ(ε_h) ≤ a_λ(ε_n) = a.
4. By (P5), v_λ(h) ≤ a_λ(ε_h) + 1 ≤ a + 1. So v_λ(h) = a + 1 and a_λ(ε_h) = a: h is one above its own SHCN at λ.
5. Is h large enough for (P5) and (P6)? Yes: v_λ(h) = a + 1, and h has non-increasing exponents, so log h ≥ (a+1)·ϑ(λ), which tends to ∞ with n because a = a_λ(ε_n) → ∞ for fixed λ.
6. Then (P6) gives ε_h·log λ − log(1+1/(a+1)) ≤ C·x_h^{−γ}.
7. Both ε_n and ε_h lie in λ's cell for a, (log(1+1/(a+1))/log λ, log(1+1/a)/log λ]. So ε_h/ε_n < log(1+1/a)/log(1+1/(a+1)) ≤ log 2/log(3/2) = 1/θ. Hence x_h = 2^{1/ε_h} > x_n^θ, and C·x_h^{−γ} < C·x_n^{−θγ} = C·x_n^{−γ₁}.
8. Since ε_n ≤ ε_h: 0 < ε_n·log λ − log(1+1/(a+1)) ≤ ε_h·log λ − log(1+1/(a+1)) < C·x_n^{−γ₁}. That contradicts λ-calmness. So no such h exists.
9. The formula for h(m) − h(n) follows. ∎

### Proof of (b)
1. Work in the ε-range E_X matching x ∈ [X, 2X]. It has length ≈ ε²·(1 + o(1)), with ε = log 2/log X.
2. **Windows.** The non-calm ε for λ form windows of length 2C·X^{−γ₁}/log λ around the critical values ε_{λ,k}. Near ε, consecutive critical values of λ are spaced ≈ ε²·log λ apart, so E_X meets about 1/log λ of them, which is O(1).
3. **Counting SHCN.** The SHCN in E_X are about π(2X) − π(X) ≈ X/log X; level-1 steps dominate. Their critical values have density ≍ (X/log X)/ε² per unit of ε, smooth across E_X. So the number of SHCN intervals meeting the windows is at most (density) × (total window length) + 2·(number of windows).
4. **Share.** Dividing by X/log X gives a share ≤ 2C·X^{−γ₁}·(1/(ε·log λ))² + O(log X/X) = 2C·X^{−γ₁}·a_λ(X)²·(1+o(1)) + O(log X/X).
5. Part (c) is the same count, with λ running over the primes near x_k. Their level-k critical values are spaced ≈ ε/x_k apart, so the window-to-spacing ratio is 2C·x^{−γ₁}·x_k/(ε·log x_k) = 2C·x^{θ_k−γ₁}/(θ_k·log 2). ∎

### Remarks
- **Where it bites.** With the provable γ₁ (about 0.024–0.04) the share 2C·X^{−γ₁}·a² drops below 1 only at astronomically large x: a theorem, but ineffective in practice. With the measured envelope (B ≈ 0.23·x^{−0.29}), the free share for 2 is about 12 today and crosses 1 near x ≈ 10^{10.5}. For 3 that happens near 10^{8.5}, for 5 near 10^{6.5}, for 7 near 10^{5.5}.
- **Probes agree.** The exponent of 2 still deviates in about two thirds of HCN at 5k, 20k and 40k digits.
- **Records versus intervals.** The share in (b) counts SHCN intervals. Records come about 1.1 per interval (1,700 records against 1,525 SHCN to 5,200 digits), so "almost all records are calm" needs records not to cluster in non-calm intervals. A refinement covers this: it suffices that the number of records per interval is x^{o(1)} on average, which is true by Nicolas's Theorem 3 in its weak form.
- **Lean route.** (P5) is in the Erdős 381 repo (`nicolas_prop_5_of_benefit_bound`). (P6) is the same benefit-additivity argument. Part (a) is then about 30 lines over that plus the SHCN order. Part (b) is measure-theoretic and can wait, since (a) is what the proof structure uses.

---

# Round 4 (Team A): R1, measuring γ far out and a route to proving it

*Written 30 December, about 03:00.*

**In short.**
- **γ far out is 0.229 ± 0.014.** That is Nicolas's γ* = 0.227, well below θ/2 = 0.2925. The upper envelope is 0.248 ± 0.013.
- **The largest benefit is spent on level 2 at a steady rate.** The share does not fall with size.
- **New theorem (R1a).** Under RH, every large SHCN interval has largest benefit B_i ≥ x^{−(θ+θ′)/3−o(1)}, where (θ+θ′)/3 = 0.302. The bound improves to x^{−0.227} where the primes near x_2 and x_4 are regular.
  - The proof is an elementary chain-counting lemma plus Erdős–Nicolas's construction.
  - 0.302 misses θ/2 by 0.01. That is sharp for RH alone, so Proposition G as written ("RH suffices") is too optimistic. Section 2.4 gives the corrected hypothesis: prime gaps ≤ p^0.487.
- **R1b (allocation) is still unproved, but the data now supports it.** Section 3 gives the obstacle. In worlds with synthetic prime gaps of up to 10 times the natural size, HCN jump the gap every time its cost is ≤ 0.2·B (section 4).

## 1. γ far out (data)

**How it was measured.**
- The lead's `sweep\b*_steps.tsv` files had not appeared yet: at 02:50 the first queue was still at 80,000 digits.
- So I added a `spectrum` command to a copy of the Rust tool, `C:\Users\thibbard\AppData\Local\Temp\claude\s\477360607333\scratchpad\plan\agentA\rustA\`. The repo is untouched.
- It uses the same benefit as the probe's `_steps.tsv`: at ε = ε_i, against S_i. For each SHCN step it records:
  - the largest and median benefit;
  - the largest level-2 "ahead" spend L2;
  - the level-2 reach;
  - the next prime past y;
  - how the largest-benefit HCN splits its spend.
- Runs, 2 cores in all, about 15 minutes:
  - 42 log-spaced sizes from 1,000 to 260,000 digits (x from 2,400 to 600,000), with 120-digit windows: 1,192 steps, files `...\agentA\agg\a*.agg`;
  - 16 sizes with 300-digit windows that list every HCN: files `...\agentA\spec\s*.txt`, 1,000 to 300,000 digits.

**γ fits** (`agg\analyse_agg.py`; log B against log x, one point per size):

| Statistic per size | From 1,000 digits | From 6,680 | From 17,260 |
|---|---|---|---|
| median over steps of B_i | **0.229 ± 0.014** | 0.231 ± 0.028 | 0.229 ± 0.050 |
| 90% quantile | 0.242 ± 0.014 | 0.237 ± 0.028 | 0.239 ± 0.050 |
| maximum (upper envelope) | 0.248 ± 0.013 | 0.240 ± 0.028 | 0.245 ± 0.050 |
| HCN per step (∝ x^μ) | μ = 0.261 ± 0.012 | 0.255 ± 0.023 | 0.294 ± 0.038 |

- **γ settles at 0.23–0.25.** It shows no drift up toward 0.29. Round 3's 0.294 came from fits stopping at 5,300 digits.
- **Single-size slopes are noise.** Size-to-size swings reach a factor of 2 (B = 3.8e−3 at 151k digits, 5.8e−3 at 173k). They come from small primes sitting near their thresholds or not. With 300-digit windows, local slopes ranged from −1.2 to +1.7. Only wide fits mean anything.
- **B·M is constant.** The HCN count per step grows like x^{0.26}, so B·M stays near constant. This is Nicolas's self-consistency.

**Chain check** (`spec\chain.py`, every HCN, 16 sizes from 1,000 to 300,000 digits). The quantities are the ones in Lemma B (section 2):

| Quantity | What it is | Median over sizes | Range |
|---|---|---|---|
| M_i·B_i | HCN count × largest benefit | 2.4 | 1.9–3.1 |
| Δv_max/B_i | largest d-jump between consecutive HCN, over B | 0.9 | 0.77–1.26 |
| Γ_i/B_i | largest size gap ε·log(A_{j+1}/A_j), over B | 0.95 | 0.83–1.28 |

So the largest d-jump, the largest size jump and the largest benefit are the same scale at every size. Lemma B's factor (Γ+B) loses only a constant.

**Is the maximum spent on level 2 at a positive rate?** Yes, at every size, with no decay (`agg\r1b.py`):
- **Level-2 spend.** L2/B per step has median 0.38, 0.34, 0.42, 0.62 and 0.45 in the bands 1k–3k, 3k–10k, 10k–30k, 30k–100k and 100k–300k digits. No step has L2 = 0.
- **Squaring the first prime q past y,** by its cost ε·ln(q/y):

| Cost of q² | Steps | Some HCN squares q |
|---|---|---|
| ≤ 0.1·B | 948 | 99% |
| 0.1–0.2·B | 171 | 89% |
| 0.2–0.3·B | 52 | 71% |
| 0.3–0.4·B | 17 | 53% |

  No step had a cost above 0.4·B.
- **The single-prime cost actually reached** (the last prime squared) has median 0.22·B (10–90%: 0.16–0.30). It drifts slowly, from 0.29 to 0.18 across the bands, because runs get longer. So the empirical allocation constant is c ≈ 0.2.
- **Caveat: these are runs, not jumps.** The level-2 reach is about 0.12·√y·ln y at every size, larger than any prime gap near y in this range. No gap here is big enough to test a jump.
- **Small primes still dominate the maximum.** The primes 2, 3, 5 and 7 carry a median of 65%, 26% and 57% of the largest-benefit HCN's spend in the bands 1k–10k, 10k–100k and 100k–260k digits. Lemma F says this must end asymptotically. At these sizes it has not.


## 2. A route to R1: the chain-counting lemma

R1 has two halves:
- **R1a (scale):** the largest benefit B_i in each SHCN interval is at least x^{−γ} with γ < θ/2.
- **R1b (allocation):** a positive share of that benefit is actually spent on level-2 jumps, in the stretch before each level-2 reset.

The route below proves a version of R1a. It is short of θ/2 by 0.01 for RH alone, and it reaches Nicolas's γ* = 0.227 wherever the primes near x_2 and x_4 are regular. R1b stays open; the obstacle is in 2.5.

### 2.1 Setting
- SHCN interval i: S_i < S_{i+1} = S_i·p, at ε = ε_i (its critical value), at level k, with w_k = log(1+1/k).
- The HCN in it: S_i = A_0 < A_1 < … < A_M = S_{i+1}.
- For each A_j: u_j = log(A_j/S_i), v_j = log(d(A_j)/d(S_i)), and benefit b_j = ε·u_j − v_j ∈ [0, B_i]. The endpoints have b_0 = b_M = 0.
- Γ_i := max_j ε·(u_{j+1} − u_j): the largest gap between consecutive HCN, in units of ε.
- F_i(b) := the number of distinct values log(d(n)/d(S_i)) in [0, w_k] over all n = S_i·r/s with benefit ≤ b.

### 2.2 Lemma B (chain counting): elementary
**(a)** M_i ≤ F_i(B_i). **(b)** M_i ≥ w_k/(Γ_i + B_i). Hence

  **F_i(B_i)·(Γ_i + B_i) ≥ w_k.**

Proof.
- (a) Consecutive HCN have strictly increasing d. Each A_j has benefit ≤ B_i and v_j ∈ [0, w_k].
- (b) v_{j+1} − v_j = ε(u_{j+1} − u_j) − b_{j+1} + b_j ≤ Γ_i + B_i. Summing over j gives v_M − v_0 = w_k. ∎

### 2.3 The two inputs
**(I1) Upper bound on F: unconditional (Montgomery–Vaughan's Brun–Titchmarsh).**
- **Distinct d-ratios.** A d-ratio is ∏_l ((l+1)/l)^{δ_l} = 2^{E_2}·3^{E_3}·5^{E_5}⋯, where E_q = Σ_l δ_l·(ν_q(l+1) − ν_q(l)). Given the odd coordinates, at most 2 values of E_2 put v in [0, w_k]. So F counts the odd vectors (E_3, E_5, E_7, …).
- **Range of each coordinate.** |E_3| ≤ V_2 + V_3 + (sporadic), and |E_5| ≤ V_4 + (sporadic). Here V_l is the largest net move at level l with cost ≤ b.
- **The cost lemma bounds V_l.** The cost of j one-sided moves at level l is at least ε·Σ_{i≤j} h_i/(2x_l). Brun–Titchmarsh puts the i-th prime past x_l at distance h_i ≥ i/2. So V_l ≤ (8·b·x_l·ln x/ln 2)^{1/2}.
- **Sporadic levels.** Levels l ≥ 5 (θ_l < 0.3) can hold at most one prime per level inside their window. Let Z_i count the levels that do. The prime 2, 3, 5 or 7 near its own threshold is such a level (Lemma F's non-calm case).
- Result: **F_i(b) ≤ C·(1+Z_i)²·3^{Z_i}·b·x^{(θ+θ′)/2}·ln x** for x^{−θ′} ≤ b ≤ 1.

**(I2) Upper bound on Γ: RH.** This is the construction of Erdős 1944 and Nicolas 1971 (Theorem 5).
- **Dirichlet step.** Among {uθ + vθ′} with |u| ≤ U and |v| ≤ V, two points lie within 1/(4UV). Their difference gives integers (u, v, w) with 0 < (uθ + vθ′ + w)·ln 2 ≤ ln 2/(4UV).
- **The comparison number.** A′ = A_j with u level-2 moves, v level-4 moves and w top-prime moves. Then d(A′) > d(A_j), so A_{j+1} ≤ A′.
- **Cost under RH.**
  - Primes lie in every [t, t + C√t·ln² t].
  - A_j's level-2 lead is O(√x_2·ln³ x), because b(A_j) ≤ 1.
  - So the moves cost at most C·ε·ln³x·(U·x_2^{−1/2} + V·x_4^{−1/2}).
- **Balancing.** Take U = x^{(2θ−θ′)/6} ≈ x^{0.141} and V = x^{(2θ′−θ)/6} ≈ x^{0.010}. This gives **Γ_i ≤ C·x^{−(θ+θ′)/6}·ln³ x**, with (θ+θ′)/6 = 0.151. This is Nicolas's c′ < (θ+θ′)(1−τ)/3 at τ = ½. His 0.113 used Ingham's τ = 5/8.
- **Unconditionally** (Baker–Harman–Pintz, τ = 0.525): Γ_i ≤ x^{−0.1436}.

### 2.4 Theorem B (lower bound on the benefit spectrum)
Assume RH (proved this year, per the survey). For every large SHCN interval,

  **B_i ≥ c·x^{−(θ+θ′)/3}·(ln x)^{−C}·(1+Z_i)^{−2}·3^{−Z_i}**, where (θ+θ′)/3 = 0.3023.

Unconditionally, the same holds with exponent 0.3099.

Proof.
- Put (I1) into Lemma B: K·B·x^{0.4535}·(Γ + B) ≥ w_k.
- So either B² ≳ x^{−0.4535}, giving B ≳ x^{−0.227}, or B·Γ ≳ x^{−0.4535}, giving B ≳ x^{−0.4535}/Γ ≥ x^{−0.302}.
- The (I1) formula needs B ≥ x^{−θ′}. If B < x^{−θ′}, the same argument with only V_2 gives B ≳ x^{−0.283}, a contradiction. ∎

**Regular case.** Suppose every interval of length (ln x)^C within x^{0.3} of x_2, and within x^{0.1} of x_4, contains a prime.
- Then the moves cost quadratically, the balance is U²/x_2 = V²/x_4 = 1/(UV), and Γ_i ≤ x^{−(θ+θ′)/4+o(1)}.
- So **B_i ≥ x^{−0.227−o(1)}**: exactly Nicolas's heuristic γ*, now as a lower bound.
- Under RH, Selberg's mean-square bound makes the regular case hold for all ε outside a set of small measure. C3 needs every reset, so this is not enough on its own.

**Sharpness for RH alone.** RH allows the following configuration near x_2:
- a normal-density run of about x^{0.14} primes,
- then a gap of order √x_2,
- and the same shape near x_4.

The chain is then self-consistent with B ≈ x^{−0.302}: d-values are spaced x^{−0.151}, consecutive HCN are Γ ≈ x^{−0.151} apart, and no candidate of cost below x^{−0.151} fills the gaps. So 0.302 is the best this method can extract from RH. In that configuration, q′ beyond the gap costs ε·y^{−1/2} ≈ x^{−0.2925}/ln x > B. **The reach half of C3 then needs a gap exponent beyond RH.**
- Put gaps ≤ y^τ near y into (I2), with RH near x_4. This gives γ ≤ 0.3998 − 0.195·(1−τ). C3's reach needs γ < θ(1−τ), which holds if and only if **τ < 0.487**.
- So the named hypothesis is: **p_{n+1} − p_n ≤ p_n^{0.487} for all large n.**
  - It is weaker than Cramér's conjecture by a mile.
  - It is beyond RH, and beyond RH plus pair correlation (both stop at exponent ½).
- This corrects round 3's "RH suffices if γ < θ/2": the γ that matters is local, and RH-extremal gaps raise it.


### 2.5 Where Z comes in, and what is still assumed
- **Z_i, the sporadic levels.** Z_i counts levels l ≥ 5 that have a prime inside the cost window: |ε·ln p − ln(1+1/l)| ≤ B_i. This includes 2, 3, 5 and 7 when they are not calm.
  - Its expected value tends to 0, of order x^{θ_5−0.302}·log x. So Z_i = 0 for all ε outside a sparse set: the averaging of Lemma F.
  - Bounding Z_i at every ε means bounding how many critical values e(p, l) can cluster within x^{−0.3} of one another. That is a quantitative four-exponentials question. It is not linear in logarithms, so Baker/Matveev do not apply.
  - Z_i makes B smaller, which is the harmful direction for C3, but only by the factor 3^{Z_i}.
- **Theorem B is R1a only.** It says nothing about where the benefit is spent.

## 3. R1b (allocation): the obstacle, and the candidate routes
**Counting cannot force allocation.**
- Suppose no HCN in a stretch carries q′². Their d-ratios then lie in a one-sided Kronecker set: u ≤ ℓ′ in the E_3 coordinate.
- Its count is at least half the two-sided count. So Lemma B holds just as well without q′. Nothing in counting makes the chain use the up side.
- R1b therefore needs an **equidistribution statement about which candidate the record chain picks.**
  - **First lemma to aim for.** In each SHCN interval, the HCN whose E_3 coordinate is ≥ t make up a positive proportion of the chain, whenever the cost of t is ≤ c·B_i.
  - **What it would need.** Discrepancy bounds for {uθ + vθ′} with an effective irrationality exponent near 2.
  - **Why Baker/Matveev don't suffice.** They give exponents around 10^{10}, which is useless here. Single-ratio measures, like those for log 3/log 2, are not enough for the 2D set.
  - **Verdict.** Not provable this week. A statement checkable on data is: "the chain uses d-ratios with E_3 ≥ t in proportion ≥ c whenever cost(t) ≤ c′·B". The table in section 1 is its run version, with c′ ≈ 0.2.

**The candidate routes the lead listed:**
- **Nicolas's lower-bound construction (Theorem 5).** Useful, and now used: it is input (I2) of Theorem B. It controls the gaps between HCN, not their shapes.
- **Mantovanelli's box reflection (Theorem 4.2).** For consecutive HCN H < H′, no state in their exponent box lies strictly between them in size, and z* = HH′/z has d(z)·d(z*) ≥ d(H)·d(H′).
  - It constrains how consecutive HCN connect, which is Γ-type information.
  - It cannot prescribe shapes: the box of two HCN that both lack q′² never contains q′². So it cannot give R1b.
  - It might sharpen (I2) by a constant, not by the exponent.
- **Pigeonhole over d-values with and without level-2 jumps.** That is the counting argument above: the two counts are within a factor of 2, so it fails for R1b. It works for R1a, as Lemma B.

**Left-field test, run (section 4).** Synthetic prime gaps: remove the primes in a chosen interval just past 271, and rerun the exact generator on this "Beurling" prime set. The HCN theory is unchanged for any increasing list of primes. The test asks whether HCN jump a real gap when its cost fits in B. 

## 4. Synthetic-gap test (R1b, jump form)
**Setup.**
- Remove the primes in [272, G] for four gap sizes. The next prime after 271 becomes q′ = 307, 331, 367 or 401: gaps of 36, 60, 96 and 130. Natural gaps near 300 are 2–14.
- Rerun the exact generator from 5,200 to 13,500 digits. In that range y = x^0.585 crosses 250–420. A control run uses the unmodified primes.
- Data: `...\agentA\gap\g_*.agg`; script: `gap\analyse_gap.py`.
- While y is inside the gap, all primes ≤ 271 are already squared, so carrying q′² costs exactly ε·ln(q′/y): a pure jump.

**Steps with some HCN carrying q′², by the jump's cost:**

| Cost of the jump | Gap 36 | Gap 60 | Gap 96 | Gap 130 | No gap (runs) |
|---|---|---|---|---|---|
| ≤ 0.1·B | 100% (51 steps) | 100% (67) | 100% (85) | 100% (95) | 98% (1,499) |
| 0.1–0.2·B | 100% (53) | 100% (56) | 100% (85) | 100% (72) | 89% (343) |
| 0.2–0.3·B | 71% (66) | 100% (44) | 61% (89) | 100% (108) | 88% (69) |
| 0.3–0.4·B | 31% (42) | 64% (61) | 1% (102) | 77% (108) | — |
| 0.4–0.6·B | 35% (109) | 13% (156) | 0% (63) | 19% (150) | — |
| ≥ 0.6·B | 0% | 0% | 0% | 0% | — |

**HCN jump a gap up to 10 times the natural size as soon as the jump costs at most 0.2·B, every time** (1,100+ steps). The first HCN carrying q′² appears at cost 0.30–0.52·B. This is R1b in jump form, with an allocation constant of about 0.2, the same as for runs. It is evidence that R1b is a structural fact about HCN, not a prime-regularity accident. It is also the shape to aim for in a proof: "the chain uses every jump of cost ≤ c·B".

**Does a HUN appear in the world with the gap?** Generator, `hcount` and `squares` were run on the gap-60 world, with all HCN from the start, against the unmodified control. Files: `gap\sq_gap.tsv` and `gap\sq_real.tsv`.

| | Gap-60 world | Real world |
|---|---|---|
| HCN to 9,300 digits | 359,928 | 377,355 |
| Records from 5,000 to 9,300 digits | 1,114 | 1,156 |
| Full family fails | 0 | 0 |
| Narrow swap fails | 0 | 0 |
| Narrow min gain while waiting to square 331 | 2,415 | 1,241 (around 331) |

- **The pure square swap (q′² alone)** fails for 83–100% of records while y crosses the gap (6,250–7,750 digits). It passes once the jump fits, from 7,750 digits on.
- **But it fails just as often in the real world here:** 44–100% of records at 6,500–8,000 digits.
- **So at this size the gap does not decide anything.** The small primes 2, 3, 5, still free here, rescue every record.
- **The asymptotic version of this test** (small primes frozen, which per the data needs far larger sizes) is the real check of C3's gap dependence.

## 5. What this changes in PLAN3, point 4
- **R1a is a theorem, with a gap of 0.01.** Data: γ = 0.229 ± 0.014. Theory: γ ≤ 0.302 for every interval under RH (up to the Z factor), and ≤ 0.227 in the regular case.
- **Proposition G needs a correction.** "RH suffices iff γ < θ/2" treated γ as a global constant. But RH-extremal gaps near y raise the local γ to 0.302 exactly where it hurts.
  - G should assume either the gap exponent τ < 0.487 (p_{n+1} − p_n ≤ p_n^{0.487}),
  - or "primes are regular near x_2 and x_4 at each level-2 reset" (true for almost all resets under RH).
  - With RH alone, this method cannot close C3.
- **Still open:** R1b (allocation), Z bounded at every interval, and R2, R3 (data support both).

## 6. Next steps and costs
1. **Write Lemma B and Theorem B in full** (half a day), then an adversarial check. Check these points first:
   - the A_j-lead estimate in (I2);
   - the E_q counting in (I1);
   - Nicolas's τ convention (his 0.113 must come out of (θ+θ′)(1−τ)/3 with τ = 5/8).
2. **Run the synthetic-gap test at larger sizes and gap shapes** (about an hour of 2-core runs). This is R1b's jump version on exact data.
3. **Test whether the data's γ is local.** Correlate B_i with the prime-gap structure near x_2 and x_4, using the 1,192 steps already in `agg\`. If large gaps near x_2 lower B, as Theorem B's sharpness argument predicts, Proposition G's correction is confirmed. About 30 minutes.

Confidence that Theorem B survives an adversarial review with the stated exponent: 70. Confidence that R1b gets proved within a week: 10.

**Weakest point.** The weakest point is input (I2), the size bound for A_j's level-2 lead. I bounded it by O(√x_2·ln³x) using b(A_j) ≤ 1 and RH. That is enough for the exponent, but the construction's moves must start from A_j's actual boundary, and I checked the cost bookkeeping only in outline. If the bookkeeping fails, Γ gets worse, and so does the exponent 0.302.
