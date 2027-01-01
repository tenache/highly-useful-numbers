# A million decimal digits and seventeen exceptions

31 December 2026 · A finite calculation for Thomas

Let τ count positive divisors. A highly composite number (HCN) sets a strict
record for τ. Let h(n) count the HCN dividing n, including 1. A highly useful
number (HUN) sets strict records for both τ and h among **all** positive
integers. A tie with a smaller integer defeats a record.

## Finite result

For 1 ≤ n < 10^1000000, the calculation gives **95,080,218 HCN** and
**107 HUN**, both totals including 1. The last HUN in the interval has
961 digits and h = 25,209. Its full decimal expansion is in double_records.tsv.

For an HCN n > 1 with largest prime P, consider the question

    Does some integer u with 1 ≤ u < P satisfy h((n/P)u) ≥ h(n)?

The counts partition the entire HCN list.

| Outcome | Through 961 digits | 962 to 1,000,000 digits | Total |
| --- | ---: | ---: | ---: |
| Yes | 25,232 | 95,054,862 | 95,080,094 |
| No, yet another smaller integer defeats n | 17 | 0 | 17 |
| Double record, including 1 by convention | 107 | 0 | 107 |

The 17 exceptions have explicit rivals in seventeen.tsv. Only six of them
are strict h-records among HCN. For all six one can remove one copy of the
largest prime whose square divides n. In increasing order the successful
changes (removed, inserted) are (3,2), (11,4), (47,3), (47,3), (47,3), (47,6).
At the last exception, a 289-digit HCN, replacing 619 can score at most
5,950. Replacing 47 by 6 ties the required 5,967. This also supplies an
example where the choice of deletion matters even after testing every
smaller multiplier.

Consequently, **within the computed range** one may recognize double
records among HCN by eliminating successful P replacements and deleting
the 17 explicit exceptions. Equivalently, on HCN that set an h-record
among HCN, just the two deletions above suffice (skip absent primes).
These are finite observations. No eventual bound on exceptions or HUN
is proved. In particular, even a proof of finitely many exceptions to
the P rule would still have to address the HUN that pass that rule.

## Reproduction and scope

With Python (3.10 or later) and NumPy, run in this directory, in order.

    python -I -B million.py
    python -I -B cover.py
    python -I -B audit_million.py
    python -I -B lcm_bridge.py

The first command takes several minutes on the machine used for this work.
It regenerates the intervals directly from the cutoff. The other three
commands may also be run on the supplied data. Leave assertions enabled.
Existing products are compared with the results. For a clean reconstruction
in a separate folder, copy the Python files, double_records.tsv and no
binary tables. The archived double records are used to compare results in
cover.py. The independent classification in audit_million.py uses the list
after the P test, so rely on cover.py for the positive HUN certificates.
No network service is required. The HTML pages need only a modern browser.

The earlier phases [PROOF.md](PROOF.md) and [GENERATE.md](GENERATE.md)
describe the 96,000 and 100,000 digit checks. With generated.tsv from
generate.py present, alternate.py also compares the two generators at
100,000 digits. All 24,481 intervals agreed in the development run.
Small divisor sieves in alternate.py test the generator up to 200,000.

## Reconstructing the first records

Write p_i for the i-th prime and R_s for the product of the first s primes,
R_0 = 1. The prime exponents of an HCN decrease weakly. Write n = R_r F.
For each k let c_k count primes of exponent at least k, so c_1 = r and
F is the product of R_(c_k) for k ≥ 2. A stalk fixes F and varies r.
The compact table intervals_1000000.npz stores 116,153 rows of the form
[lo, hi, c_2, ..., c_42], zero-padded and sorted by F. Each row represents
all integer r from lo through hi, inclusive. The HCN 1 is separate.
Row references are zero-based. Prime positions r are one-based.

### A bound for the repeated levels

Set N = 10^1000000 − 1 and choose K with R_K ≤ N < R_(K+1). Put Q = p_(K+1).
Let b be the bit length of Q. If the exponent a of 2 were at least 2b−1,
replacing b copies of 2 by the next unused prime would make n smaller
while multiplying τ by 2(a−b+1)/(a+1) ≥ 1. Thus a ≤ 2b−2.

For k ≥ 2 delete one copy of each of the last j primes at that level.
Call their product D. The support stays unchanged and τ drops by a factor
at most ((k+1)/k)^j. Choose the least g with 2^g ≥ ((k+1)/k)^j.
Then D ≤ Q^g. Indeed, otherwise if r+g ≤ K+1, the next g primes restore
the divisor count at smaller cost. If r+g > K+1, the first K+1−r fresh
primes already give a multiple of R_(K+1) smaller than n, impossible.

For j from 1 to 64 whenever possible, binary search the largest level
width allowed by D ≤ Q^g. Widths below j satisfy this particular test
vacuously. Each width is also bounded by its predecessor. The product
of the primorials at the resulting widths is a 9,428-bit bound on F.

### Pruning the repeated parts from the top down

Define T_k(z) = ∏ (1 + v_p(z)/k). In particular T_1 = τ. For any s and H,

    T_k(R_s H) ≥ ((k+1)/k)^s T_(k+1)(H),

with equality when the support of H fits inside the first s primes.
This follows prime by prime. Outside that support window the left-hand
factor uses denominator k and the right-hand one uses k+1.

Build the layers from highest to lowest, inserting every allowed R_s that
covers the current tail. At each level merge by increasing cost, keeping
strict increases of T_k only. A tail discarded at level k has a cheaper
witness with at least its score. Reattach all the original lower levels.
The target has equality at every step. Its cheaper witness satisfies the
inequality even if its support does not fit. The resulting integer would
defeat the full HCN. This proves that pruning cannot lose a required tail.
The final T_2 frontier contains 193,816 potential F, including 1.
Scores use integer numerators under one common denominator per level.

The shift tests of [GENERATE.md](GENERATE.md) now give both endpoints.
For s = r ± d use the cheapest G on the frontier with
2^s T_2(G) ≥ 2^r T_2(F). A cheaper R_s G is a genuine competitor by
the inequality just proved. Conversely any failure has an earlier HCN
witness whose repeated part survived, so one of these comparisons
detects it. The two signs cut off a prefix and a suffix respectively,
using the increasing product of d consecutive primes. The zero shift
cannot defeat a surviving F. The implementation searches these cuts
separately for each F, recomputing a product when an endpoint moves.

## Testing all positive integers as rivals

For the small range, cover.py expands all 25,356 HCN through 961 digits.
When n sets an h-record among HCN, it searches the least common multiples
of subsets of earlier HCN by the method in [PROOF.md](PROOF.md) §4.
Any rival m < n has such a divisor, namely the LCM of the HCN dividing m,
with the same h. Thus this search also covers rivals that are not HCN.
For each successful elimination the integer divisibility count is checked
again. Exactly 107 double records remain.

For the other 95,054,862 HCN, witness_1000000.txt has one line per
nonempty target stalk clipped to the range above 961 digits.

    f a b u loss gain g1 g2 ...

For r from a to b, replace p_r by the fixed u < p_a. Each lost divisor
has tip r and repeated part dividing F_f. Count these by maximum overlap
of all fitting stalk intervals over [a,b]. Each listed distinct g has
F_g dividing F_f u but not F_f, and lo_g < a. All its tips strictly below
a are new divisors. Their total is gain and is at least loss. Thus the same
choice works at each r. Of 115,080 lines, 114,946 use one winning stalk
and 134 use several. Five selected changes increase two levels. The longest
target interval runs from 159,600 through 163,918 (4,319 tips).

audit_million.py checks all large witnesses without using the search,
the bit masks or the difference arrays of cover.py. It compares level
vectors directly and counts overlaps at sorted starts against sorted ends.
It also checks the small P test for all replacements via the identity

    d | t u    iff    d/gcd(d,t) | u.

For n = R_r F with p_r absent from F take t = R_(r−1) F. Only HCN
with smaller tip can divide t u when 1 ≤ u < p_r. For such an HCN
d = R_s G, the residual factor is G/gcd(G,F). Each eligible tip of
the same stalk contributes once to this bucket. Sum the buckets over
divisors of u. When p_r is repeated the script uses full integers.
For the 17 exceptions it recomputes all scores with full-integer residuals
and checks the maximum and the alternative rival by ordinary division.

## Checking the prefix LCM proposal

This section follows the project's next_hun/night7/LEMMA_B.md, Lemma B0.
Here only, omit 1 both from the HCN list and from h, denoting that count
by j = h(n) − 1. Let L_j be the LCM of the first j HCN greater than 1.
If L_j < n it defeats n. Equality is inconclusive. The file
exceptions_1000000.tsv lists **every** inconclusive case other than 1.
Its h column excludes 1. The ones in its final column mark strict
h-records among HCN, a weaker test than being a HUN.

| Decimal digits | Tested HCN > 1 | L_j ≥ n | Of those, h-records among HCN |
| --- | ---: | ---: | ---: |
| 1 to 961 | 25,355 | 193 | 159 |
| 962 to 96,000 | 5,204,086 | 50 | 47 |
| 96,001 to 1,000,000 | 89,850,776 | 0 | 0 |

The 243 exceptions include the first 193 in the table. The last is the
190,925th HCN greater than 1, with 5,101 digits. All 94,889,292 subsequent
HCN through the cutoff satisfy the strict test. Throughout the last band
the exact comparison even gives n > 10^198 L_j. The smallest ratio in
that band occurs at tip 31,649 of row 35,716 (zero-based). This is a
ratio of integers, distinct from the ratio of counts in the window lemma.

How lcm_bridge.py avoids storing 95 million huge integers follows.

1. HCN order agrees with strict τ order. In a stalk τ = A 2^(r−c_2),
   where A = ∏ (k+1)^(c_k−c_(k+1)) for k ≥ 2. Compare bit length and
   normalized binary significand by exact shifts. Each stalk visits one
   position per consecutive bit length. Sweep births and deaths with a
   Fenwick tree over the significands to convert threshold events to global
   ordinals. The first occurrence of c_k ≥ i contributes p_i to the LCM.
   Simultaneous events are grouped. There are 170,289 increases in total.
2. Store each prefix LCM as R_Q B, separating first copies and repeats.
   For a target F, retain precisely the stalks G dividing F by intersecting
   masks on the repeated levels. Sum completed intervals using binary
   digits of their lengths, then accumulate first differences of the
   active intervals. This gives j for every tip r of the target.
3. Look up the last LCM event at or before j. Compare R_r F and R_Q B
   by cancelling the common primorial. For a block beginning at a with
   d = min(r−Q) ≥ 0, any l ≤ d gives the uniform lower bound
   F (p_(a−l+1) ... p_a) / B_end on the ratio, since B is nondecreasing.
   The bit-length shortcut is a weaker bound obtained by rounding the
   smallest of those primes down to a power of two, F down and B up.
   Skip a block only if it strictly beats 1 and cannot decrease the
   running minimum. Otherwise compare each quotient by cross multiplication.
   Direct integer division and ordinary LCM accumulation agree on all
   1,380 HCN greater than 1 through 100 digits.

## What is formal and what remains open

In the accompanying Mathlib project run `lake env lean LcmTest.lean`
from hunlean. This standalone file includes the earlier stalk results,
prime bundle bounds, the LCM tests and the residual identities. Its
22 printed axiom reports use only propext, Classical.choice and Quot.sound.
Compile earlier standalone versions separately because definitions overlap.

In particular recordIffMinLcm proves that for an HCN n, being a HUN is
equivalent to every selection of exactly h(n) distinct HCN having LCM at
least n, now counting 1 again. The initial segment is one selection.
It would suffice to prove that eventually this particular selection
always has smaller LCM, or that eventually every HCN admits a successful
largest-prime replacement. Neither step follows from the finite checks.

The numerical enumeration and its completeness argument are open to human
review. Lean checks the general implications and does not run the Python
calculation. This work builds on Thomas's project and the December notes,
with further calculations and formalization by OpenAI Codex. No registry
submission has been made.
