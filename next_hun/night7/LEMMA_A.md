# Lemma A: the ceiling stays thin

*31 December 2026. Step (A) of the lcm route (FAMILIES.md, section 12). Revised after one adversarial review
(verdict: sound with small fixes; all fixes applied, see the end).*

**Lemma A.** Let γ < 0.41 be an exponent for which Nicolas's Theorem 1 holds (his unconditional one is about
0.03). There are constants A₁ and c such that for every HCN n ≥ A₁, with preceding SHCN N_ε and x = 2^{1/ε},

  log lcm{HCN m ≤ n} − log n ≤ c · x^{(1−γ)/2} · (log x)^{3/2}.

Since log n = x(1 + o(1)), this says lcm{HCN m ≤ n} ≤ n · exp((log n)^{(1−γ)/2 + o(1)}): the ceiling sits
above n by much less than √(log n) in log scale.

## Setting and inputs (Nicolas 1971; notation as in `../plan3/teamA_round3.md`, Lemma F)

- For 0 < ε < 1, N_ε is the SHCN with v_λ(N_ε) = a_λ(ε) = ⌊1/(λ^ε − 1)⌋, and x = 2^{1/ε}. Put
  x_k = (1 + 1/k)^{1/ε} = x^{θ_k}, θ_k = log(1 + 1/k)/log 2 ∈ (0, 1]. Then a_λ(ε) ≥ k ⇔ λ ≤ x_k, so the k-th
  level of N_ε is T_k(ε) := #{λ : a_λ(ε) ≥ k} = π(x_k). T_k is constant on the interval I(N) of ε belonging
  to an SHCN N, and T_k(ε) is non-increasing in ε.
- For an integer A, c_k(A) := #{λ : v_λ(A) ≥ k}, its k-th level. For HCN (exponents non-increasing) the
  primes counted by c_k(A) are the first c_k(A) primes, so log A = Σ_k ϑ(p_{c_k(A)}) and the lcm of a set of
  HCN has levels max c_k.
- **(T1)** There are C, γ > 0 such that every HCN A with preceding SHCN N = N_ε has ben A ≤ C·x^{−γ}. Nicolas
  does not fix ε inside I(N); the statement holds for every ε in the closure of I(N) after adjusting C (his
  comparison numbers depend only on N, x moves by a factor 1 + o(1) across I(N), and ben moves by about
  Δε·log x, which is much smaller than x^{−γ}).
- **(P5)** (Nicolas's Proposition 5) For A large, A = (r/s)·N_ε with gcd(r, s) = 1 and r, s squarefree; that is,
  |v_λ(A) − a_λ(ε)| ≤ 1 for every prime λ.
- **(11)** Under (P5), Nicolas's formula (11) reads: ben A is the sum over primes λ with v_λ(A) ≠ a_λ(ε) of
  non-negative terms, ε·log λ − log(1 + 1/(a + 1)) when v = a + 1, and log(1 + 1/a) − ε·log λ when v = a − 1.

Let A₀ be large enough for (T1) and (P5); A₁ ≥ A₀ is fixed in Step 2.

## Step 1: one HCN deviates little from its own SHCN, level by level

Let A ≥ A₀ be an HCN with preceding SHCN N_ε. By (P5), c_k(A) − T_k(ε) = r_k − s_k, where r_k counts the
**raised** primes at level k (a_λ = k − 1, v_λ = k, so λ > x_k) and s_k the **lowered** ones (a_λ = k,
v_λ = k − 1, so λ ≤ x_k).

*Raised.* These are r_k distinct primes above x_k, with (11)-terms ε·log(λ/x_k), increasing in λ, so their sum
is at least that of the r_k smallest primes q_1 < q_2 < … above x_k. Distinct integers above x_k give
q_i > x_k + (i − 1). For i − 1 ≤ x_k, log(q_i/x_k) ≥ log(1 + (i − 1)/x_k) ≥ (i − 1)/(2x_k). If r_k ≤ x_k + 1 this
gives Σ ≥ ε·r_k(r_k − 1)/(4x_k); if r_k > x_k + 1, the terms with i − 1 > x_k are each ≥ ε·log 2, so
ben A ≥ ε·log 2 ≫ C x^{−γ} for large A, which is impossible. With (T1):

  r_k(r_k − 1) ≤ 4C·x^{−γ}·x_k/ε, so r_k ≤ 1 + 2·√(C · x^{−γ} · x_k / ε).

*Lowered.* These are s_k distinct primes ≤ x_k, with terms ε·log(x_k/λ), decreasing in λ; the sum is at least
that of the s_k largest primes p′_1 > p′_2 > … not above x_k, and p′_i ≤ x_k − (i − 1). Since
log(x_k/p) ≥ (x_k − p)/x_k, Σ ≥ ε·Σ_i (i − 1)/x_k = ε s_k(s_k − 1)/(2x_k), and

  s_k ≤ 1 + √2·√(C · x^{−γ} · x_k / ε).

Since |r_k − s_k| ≤ max(r_k, s_k), with D_k(ε) := 1 + 2√(C · x^{θ_k − γ} / ε):

  **|c_k(A) − T_k(ε)| ≤ D_k(ε)** for every level k, and c_k(A) = 0 for k > a_2(ε) + 1.

## Step 2: the ceiling at n

Fix an HCN n ≥ A₀ with preceding SHCN N_{ε_n}, x_n = 2^{1/ε_n}. Let m ≤ n be an HCN.

- *Large m* (m ≥ A₀). Its preceding SHCN N_{ε_m} ≤ N_{ε_n}, so ε_m ≥ ε_n, x_m ≤ x_n and T_k(ε_m) ≤ T_k(ε_n).
  By Step 1, c_k(m) ≤ T_k(ε_n) + D_k(ε_m). And D_k(ε_m) ≤ D̄_k := 1 + 2√(C · x_n^{max(θ_k − γ, 0)} / ε_n):
  the factor x_m^{θ_k − γ} grows with x_m when θ_k ≥ γ and is ≤ 1 otherwise, and 1/ε_m ≤ 1/ε_n.
- *Small m* (m < A₀): finitely many, with bounded exponents and bounded largest prime. Choose A₁ ≥ A₀ so that
  for n ≥ A₁, T_k(ε_n) exceeds their levels at every level where they are non-zero (T_k(ε_n) → ∞ for each
  fixed k, and only finitely many k are involved).

So for n ≥ A₁ the ceiling C_k := max over HCN m ≤ n of c_k(m) satisfies C_k ≤ T_k(ε_n) + D̄_k, while by Step 1
for n itself c_k(n) ≥ T_k(ε_n) − D̄_k. Hence C_k − c_k(n) ≤ 2D̄_k at every level, and only the levels
k ≤ K := a_2(ε_n) + 1 = O(log x_n) are non-zero (by (P5) at the prime 2 for every large m ≤ n, with
a_2(ε_m) ≤ a_2(ε_n), and exponents non-increasing).

## Step 3: summing

log lcm − log n = Σ_k [ϑ(p_{C_k}) − ϑ(p_{c_k(n)})] ≤ Σ_{k ≤ K} (C_k − c_k(n)) · log p_{C_k}.
Every C_k ≤ C_1 ≤ π(x_n) + D̄_1 = π(x_n) + O(x_n^{(1−γ)/2} √(log x_n)), so p_{C_k} ≤ 2x_n for large n, and

  log lcm − log n ≤ 2 log(2x_n) · Σ_{k ≤ K} D̄_k.

Here D̄_1 = O(x_n^{(1−γ)/2} √(log x_n)) (using 1/ε_n = log x_n / log 2), while for k ≥ 2, θ_k ≤ θ_2 ≈ 0.585, so
Σ_{2 ≤ k ≤ K} D̄_k = O(x_n^{0.2925} (log x_n)^{3/2}). For γ < 0.41, (1 − γ)/2 > 0.2925, so the sum is
O(D̄_1) and

  log lcm − log n = O(x_n^{(1−γ)/2} (log x_n)^{3/2}). ∎

## Remarks

- Only (T1), (P5) and (11) are used; no RH, no prime-gap hypothesis. With Nicolas's unconditional γ ≈ 0.03
  the exponent is about 0.485. *Caveat added 31 December (review of LEMMA_B.md):* the value 0.03 is not in
  Nicolas 1971, whose γ comes from Ingham's exponent and Feldman's irrationality measure for log(3/2)/log 2 with
  a constant left implicit; it needs a modern source. The lemma holds for whatever γ > 0 his Theorem 1 gives.
  LEMMA_B.md (Lemma A′) sharpens the exponent to (θ₂ − γ)/2.
- **The lemma is asymptotic and has not kicked in within the data.** (P5) needs C·x^{−γ} < (ε log 2)²; at
  x ≈ 2·10⁵ (96,000 digits) the two sides are about 0.010 and 0.0015, and (P5) fails for about 15% of HCN at
  60,000–96,000 digits (for example the exponent of 2 at 23 against a = 25). Even so, the conclusion
  |c_k − T_k| ≤ D_k holds for every HCN in the data with the fitted envelope (γ ≈ 0.215, C ≈ 0.14, which
  bounds every benefit above 1,000 digits): 0 violations at both ends of each ε-interval. The data are far
  tighter than the lemma: level-1 deviation at most 5 against D_1 ≈ 400; ceiling width about 38 digits at
  96,000 digits, 100 at 4.3 million, 131 at 43 million.
- What this does not give: step (B), a lower bound on how many HCN below n fail to divide n, at least the
  number of HCN within X log-units below n. With (A) as proved, X can be as large as x^{0.49}, so (B) would
  have to beat the number of HCN in a stretch of that length.

## Review log

Adversarial review, 31 December (one round, against the paper, `C:\nat\personal\30_Resources\papers\hcn\`):
verdict *sound, with small fixes*. Fixed: (1) the raised-prime spacing (q_i > x_k + (i − 1), not x_k + i; the
bound gains a "+1"), (2) the lowered-prime spacing (1, not 2, so the prime 2 is covered), (3) separate
thresholds A₀ (inputs) and A₁ (statement), (4) (11) quoted in its (P5) form, (5) (T1)'s ε made explicit, and
(6) the exponent of log x improved from 5/2 to 3/2. Checked correct: levels of an lcm, the monotonicity of D̄_k,
the small-m argument, K = O(log x), p_{C_k} ≤ 2x_n, the final exponent.
