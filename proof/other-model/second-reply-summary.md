# Other model, second reply (2026-12-24): what was useful

## Lemma 3: proof amendment (adopted)
Write n = ∏ p_i^{a_i}, a_1 >= ... >= a_r = 1, p_r = P. Let mu_i = #{k in S : q_k = p_i}.
Every q_k < P, so every added prime already divides n: v_{p_i}(m) = a_i + mu_i (i < r), v_P(m) = 0.
- **m has non-increasing exponents.** For i >= 2, q_k = p_i iff c_k(n) = i-1 iff a_i < k <= a_{i-1},
  so mu_i <= a_{i-1} - a_i, hence a_i + mu_i <= a_{i-1} <= a_{i-1} + mu_{i-1}. (p_1 = 2 can take any number.)
- **Plateau argument.** If h is counted with k in T and q_k = p_i, e = a_i, then c_j(n) = c_k(n) for all
  e < j <= k, and c_j(h) >= c_k(h) = c_k(n)+1, so h exceeds n at every level e+1..k. Hence {e+1..k} ⊆ T ⊆ S,
  so m carries at least k copies of p_i and dominates h at level k. With Lemma 1, h | m.
- G(n,S) >= L(n) already rules n out (ties count), matching the strict-record definition of HNN.
Confidence (theirs): very high.

## Ties (from their first reply)
A shortfall of 0 is a tie, not a HUN: an HNN must beat the previous record strictly (h(4) = h(6) = 3; 6 is HCN, not HNN).
In our data this happens once: 289 digits, shortfall 0, no HUN. The HUN list itself always used strict records.
Fix wording "at 0 it is a HUN" in bursts.html and the brief.

## Loss bound
Proved: L(n) <= Q(n) <= P^{1.71+o(1)} (Alaoglu–Erdős: P ~ log n for HCN; Nicolas 1988: limsup log Q / log log x <= 1.71,
via Rhin). Far too weak to use.
Their suggested target L <= P^{o(1)} looks false: our 1,700 records give L ~ P^0.38 (median 35 at P 500-1,500,
105 at P 6,000-12,500; max 184). Right target: exponent about 0.4, the same rate as the HNN record's misses (D^0.40).

## Literature
- Nicolas 1971, "Répartition des nombres hautement composés de Ramanujan": Q(N') - Q(N) = O((log N)^c) between
  consecutive superior HCN N, N', by counting exponent profiles near the transition points. Closest method to our gain side.
- Nicolas benefit bound: ben(n) <= C x^{-γ}, γ ≈ 0.0307 (x = 2^{1/ε}), so an HCN's exponents differ from its
  superior HCN's by at most one; also |π(x_k) - π(q_k)| < x_k^{1-γ} for levels k <= 46.
- Gaps between consecutive HCN: n_{i+1}/n_i <= 1 + (log n_i)^{-c} (Erdős); n_{i+1}/n_i - 1 > exp(-(log n_i)^{1/4}) (Nicolas,
  who asks whether (log n_i)^{-c'} holds: open).
- Lower exponent 1.13682 in Nicolas 1988; 1.1436 after Baker–Harman–Pintz. Conjectured limit ln 30/ln 16 ≈ 1.227
  (needs primes in intervals of length x^r for all r > 0, and Diophantine lower bounds for forms in log 2, log 3, log 5).
- Robin 1983, "Méthodes d'optimisation pour un problème de théorie des nombres": algorithms to list all HCN up to a bound
  and to build an interval of HCN; a route to independently check our generator.

## Conditional theorem (rigorous, given the two estimates)
If for all large HCN records n: L(n) <= P^{λ_L+o(1)}, and some admissible S (|S| <= 4, ∏ q_k < P) has
G(n,S) >= P^{λ_G+o(1)} with λ_G > λ_L, then HUN are finite (Lemma 3 + "HUN are HCN records").
Neither estimate follows from Nicolas's growth conjecture (a global count says nothing about local boxes), nor from
linear independence of the 1/log p (needs quantitative shrinking-target control along a sparse sequence; also the
frequencies are log(1+1/k)/log p).
Named target: **Uniform level-box conjecture**: for every large HCN record n, some admissible box with at most four raised
levels contains at least L(n) HCN.

## Probability model (heuristic)
Undecided transitions near level 2 dominate: μ(x) ≈ A x^{θ_2 - γ}, θ_2 = log(3/2)/log 2 ≈ 0.585, so μ grows like x^0.554.
Poisson(μ) with "at most 4 undecided" gives a summable Borel–Cantelli series, so finitely many HUN under the model.
Forecast depends on the unknown A: expected extra HUN between 961 and 5,200 digits from about 10 down to under 0.5.
Their warning: the model doesn't explain the three bursts (fit to the empty tail, it can't produce burst 3).

## Suggested next experiment (not run yet)
For each HCN record, the distances Δ_{p,k}(n) = |ε log p - log(1+1/k)| for the relevant primes: do the bursts sit
where many transitions are settled at once? Tests the model's core assumption directly.
