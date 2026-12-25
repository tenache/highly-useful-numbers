# Highly composite numbers that are records of ordered factorizations

`H(n)` = number of ordered factorizations of `n` (OEIS A074206). A *rank record* has a larger `H`
than every smaller positive number.

**Theorem.** The numbers that are both highly composite and rank records are exactly
1, 4, 6, 12, 24, 36, 48, 120, 240, 360, 720. With "highly nested" (A181806) as well:
1, 4, 12, 24, 48, 120, 240, 360, 720.

## Paper proof (scripts here)
1. Lemma A: `H(pm) ≥ 2H(m)` for `m > 1`. Lemma B: `H(qm) ≤ (2Ω(m)+1)H(m)` for a prime `q ∤ m`.
2. Swap test: largest prime `q` once, and `2Ω(n)-1 < 2^s < q`: then `2^s n/q < n` has larger `H`.
3. Divisor swaps (Ramanujan's shape theorem, Bertrand) show the test applies to every highly
   composite number with largest prime `q > 509`:
   `crude_bound.py` (q > 50461; Rosser-Schoenfeld above 10^6), `omega_bound.py` (q > 3137),
   `omega_bound2.py` (q > 1733), `omega_bound3.py` (q > 1021), `omega_bound6.py` (q > 509, joint swaps).
4. A highly composite number with `q ≤ 509` has at most 256 digits, so it is in OEIS b002182;
   the swap test leaves 1445 (`hcn_left_after_first_test.txt`), `small.py` (exact `H`) leaves 18
   numbers up to 50400, and a sieve up to 10^7 settles them.

Two adversarial reviews (2026-12-25): holds.

## Lean (`hunlean/Hunlean/RankRecords.lean`), no `sorry`, standard axioms only
Proved: Lemma A, Lemma B, the swap test and the multi-prime swap test (`not_rankRecord_of_multiswap`); the general swap lemma for highly composite numbers
(`hcn_swap_exponents`) and its cases `hcn_newprime_bound`, `hcn_lower_bound`, `hcn_threshold`;
`H` computed by a table proved equal to `H`; the eleven numbers are highly composite and rank
records (kernel computation, `decide +kernel`, no `native_decide`).

`classification`: the theorem, from two hypotheses that the scripts establish:
- `BigCase` (step 3): largest prime `q > 509` ⇒ `q` appears once and some `2^s` lies in `(2Ω(n/q)+1, q)`.
- `SmallCase` (step 4): a highly composite rank record with all primes ≤ 509 is one of the eleven.

## Overnight improvement (2026-12-25, not yet reviewed)
A stronger swap removes the `t` largest primes at once (Lemma B applied `t` times):
`H(n) ≤ ∏_{j=1..t} (2(Ω(n)-j)+1) · H(n/Q)`, so `2^s n/Q` wins when that product `< 2^s < Q`.
- `omega_bound7.py`: with the joint bounds, this rules out every highly composite number with
  largest prime above **113** (was 509). Those with largest prime ≤ 113 have at most **65 digits**.
- `count_patterns.py`, `check_patterns.py`: below 113 the swap bounds allow only **20,342** exponent
  patterns. Rank swaps rule out all but 19 numbers, all ≤ 907,200. A sieve settles them: none is
  both highly composite and a rank record (30240 and 60480 *are* rank records, but 27720 and 55440
  have as many divisors or more and are smaller, so they are not highly composite).
  Largest prime 2 (1, 2, 4) by hand: H(2) = H(1). The patterns fix the largest prime's exponent at 1,
  from Ramanujan's theorem (only 4 and 36 have it squared), taken as given.
  11,252 of the patterns need the exact-`H` swap; the rest fall to the multi-prime test.

Reviewed adversarially on 2026-12-25 (holds; the b-file's 10,000 numbers all fit the bounds).
The Lean hypotheses still split at 509: to use this step, `BigCase` should move down to 113 (the
multi-prime test, `not_rankRecord_of_multiswap`, is already proved), and then `SmallCase` becomes a
finite check of 20,342 patterns, with no certified list of highly
composite numbers needed: the patterns come from the swap lemmas already in Lean.

To finish: `BigCase` as a verified checker (a Lean function implementing the bounds, proved sound
with the swap lemmas, run by the kernel on every prime from 509 up to where an analytic bound takes
over; Chebyshev's `primorial ≤ 4^n` in Mathlib should replace Rosser-Schoenfeld). `SmallCase` needs
certified highly composite numbers up to 256 digits, or a sharper bound that leaves only small ones.
