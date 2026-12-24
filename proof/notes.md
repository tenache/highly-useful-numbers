# Proving there are finitely many HUN: notes

Goal: beyond some size, every HCN falls short of the HNN record by at least 1.
If the size is at most 45,798 digits, the 107 HUN in data/run1/hnn.txt are all of them.

## Step 1: what's known (2026-12-24)
- No proof either way found. A181806 has no "fini" keyword; OEIS lists it as plain data (153 terms).
- Model for the kind of proof: arXiv 2305.14350 proves only finitely many n with n and d(n) both HCN
  (OEIS A189394), using "large HCN have many primes with exponent 1" and Bertrand's postulate.
- Structure of HCN between consecutive ones: arXiv 2608.17045 (preprint, not checked).
- Background: Ramanujan 1915; Alaoglu & Erdős 1944; Nicolas 1988 survey.
- Related to "split again": Fink, Recursively divisible numbers, J. Number Theory 256 (2024), arXiv 1912.07979.

## Step 2: what we know for sure
- Every HNN is the lcm of the HCN that divide it. HNN are infinite.
- HCN shape (Ramanujan): exponents never go up as primes grow; the largest prime appears once.

## Step 4: data checks (up to 45,798 digits)
- HCN up to D digits grow like D^1.16.
- HCN missed by the record holder grow like D^0.40 (768 at 45,000 digits).
- HCN missed by the best HCN of that size, lowest values, grow roughly like D^0.6 to D^0.8 (it depends on how sizes are grouped).
- Both estimates (a) and (b) survive. The gap closes only at the dips: 28 at 4,861 digits.

## Why a big HCN misses what it misses (study/why_missed.py)
Best HCN near 2,000 digits misses 2,426 HCN: 1,942 of them have one extra 7, 360 one extra 2.
They lie up to about 600 digits back. Near 1,000 digits: extra 13 (128), extra 5 (121), extra 97 (67).
So the misses come from one or two primes whose exponent is changing: earlier HCN took the
higher exponent, this one didn't. Step 5 would have to count the HCN in such a window.

## The level swap (2026-12-24, study/level_gain.py, study/hcn_records.py)
Write n by levels c_k = number of primes with exponent >= k. Then h | n exactly when every level of h
is <= that of n. Swap: drop the largest prime P (c_1 - 1) and raise a set S of levels k >= 2 by one
(multiply by the prime p_{c_k+1}), with the product of the added primes < P, so m < n.
  gain(S) = #{HCN exceeding n by exactly 1 in a nonempty subset of S, nowhere else, not using P}
          - #{HCN dividing n that use P}          (formula checked against direct counts)
- Only "HCN records" matter (h(n) larger than every earlier HCN): any other HCN is beaten by an earlier HCN.
- 1,700 HCN records up to 5,200 digits. With |S| <= 4: every HUN survives (no gain), and every
  non-HUN record from 290 to 5,200 digits is ruled out. So from 290 digits on, the swap picks out
  exactly the HUN. Only 6 non-HUN records below 290 digits escape it (5, 27, 280-289 digits).
- Smallest margin per stretch: 1 (300-1,000), 172, 745, 1,882, then 28 at 4,861 digits (the near miss),
  where the best swap rebuilds the actual HNN record: add 2, 3 and one more copy of 239, drop P.
- The simple version (add one small prime) fails at 4,861; several levels at once are needed.

Reduction: if every HCN record past some size has a level swap with positive gain, HUN are finite.
That's a statement about HCN alone. Open: prove it (Lemma G), and bound the loss (Lemma L).
