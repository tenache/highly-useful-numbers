# Other model's Palomar deep dive (2026-12-24): what's useful, checked here

Source: TWildberger/jsp-000315-erdos381 @ a601973 (Apache-2.0, Lean 4.36), Palomar PALOMAR-2026-12-21-000089.
All six cited theorem names exist (checked by grep): nicolas_prop_5_of_benefit_bound and
zeroBenefit_band_count_bound (UpperBound.lean), dual_swap_strict_divisor_gain and
exists_finset_primes_Ioc_of_shortInterval (LowerBound.lean), prod_mul_sigma_zero_div_prod_primes and
pow_factorization_le_two_mul_maxPrimeFac_sub_one_sq (Basic.lean).

## Worth using
- Nicolas Prop 5 (`nicolas_prop_5_of_benefit_bound`): an HCN's exponents are within 1 of the superior HCN's
  ideal ones. Turns our "settled / undecided primes" picture into a theorem; relevant to the gain side.
- Erdős lemmas in Basic.lean: exponent exactly 1 for primes in (P/2, P] (P >= 512); exactly 2 for primes in
  (2 sqrt P, 4 sqrt P) for large HCN. Fix the shape near the top; may simplify the plateau lemma and swap search.
- Prime-power ceiling q^(v_q(n)) <= (2P-1)^2; multi-prime divisor-count identities (for d(n), not h(n)).

## Not worth it (checked)
- The proposed loss bound via `zeroBenefit_band_count_bound`: its constant is
  C_band = k' + 4 log 3 + 1 with k' ~ 2/(gamma log 2), gamma ~ 0.03, so C_band ~ 100.
  That bounds L by roughly P^100 per band, far weaker than the P^1.71 we already have (and data says ~P^0.38).
  It also takes ShortIntervalPrimeHypothesis as an input (discharged elsewhere in the repo by Hoheisel).
- dual_swap_strict_divisor_gain, the log(3/2)/log 2 irrationality measure, the colossally abundant entry:
  about d(n) or other objectives, not h(n); techniques only.
