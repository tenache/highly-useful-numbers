# 107 double records below 10^96000

A reproducible finite calculation for Thomas, 31 December 2026.
The interval is **1 ≤ n < 10^96000**, including all positive integers
of at most 96,000 decimal digits. The claim is that there are precisely
107 highly useful numbers in this interval. The last has 961 digits and
25,209 highly composite divisors. See double_records.tsv for the list.

This project already had the numerical list. The contribution here is
an independent integer audit of the HCN enumeration, a fresh check of the
small double records, and a single witness per target stalk over the rest
of the range. The enumeration is a computer-assisted argument, open to
review. Lean checks the general stalk theorems, not this whole calculation.
There is no assertion about *all* larger integers.

## 1. What needs checking

Write τ(n) for the number of positive divisors. An HCN is a strict record
of τ. Write h(n) for the number of HCN dividing n. A HUN is a strict
record of both functions. All comparisons are against smaller positive
integers. A tie suffices to eliminate a candidate.

Let p_i be the i-th prime and R_r = p_1 ... p_r, with R_0 = 1. An HCN
has weakly decreasing prime exponents, since exchanging an inverted pair
reduces the number without changing τ. Its path in Thomas's tree thus
has the form R_r F, where r is the number of distinct primes and F is
the product of the repeated twigs, i.e. n/rad(n). Fixing F gives a stalk.
The vector c_k counts primes occurring at least k times. Then

    n = ∏ R_(c_k),   r = c_1,   F = ∏_{k≥2} R_(c_k).

For two such shapes, divisibility is componentwise comparison of c_k.
The input file stalks.npz encodes the proposed HCN list starting at 2.
It supplies each repeated shape, first and last step, and the proposed
order of the rows. The order and completeness must be checked. The
number 1 is restored explicitly in the small search.

## 2. Why it suffices to audit a short list of repeated patterns

For z = ∏ p^a define T_k(z) = ∏ (k+a)/k, taking one factor per distinct
prime. In particular T_1 = τ. For any positive integer V,

    τ(R_r V) ≥ 2^r T_2(V).

For primes in R_r there is equality factor by factor. Outside R_r we
use 1+a ≥ 1+a/2. When n = R_r F is an HCN there is equality for F, so
**F is itself a strict T_2 record**. A cheaper V with T_2(V) ≥ T_2(F)
would give a smaller integer R_r V with at least τ(n) divisors. No
support restriction on V is necessary.

### An integer ceiling for F

Let N = 10^96000. The first primorial exceeding N ends at prime 221567,
which is less than Z = 2^18. For m = 18,19 let U_m maximize T_2(z)^m/z.
The ratio from one more copy of a prime p at exponent a is

    ((a+3)/(a+2))^m / p.

It decreases in a. Multiply in that prime while (a+3)^m > p(a+2)^m,
stopping the prime loop at the first prime that fails already at a = 0.
This constructs a global maximizer with exact integer comparisons.

Put A = Z U_18 / T_2(U_18)^18 and C = T_2(U_19)^19 / U_19.
If F > U_18, choose j ≥ 0 so that Z^j U_18 ≤ F < Z^(j+1) U_18.
We can add j fresh primes after p_r, each smaller than Z. Indeed, if
r+j reached the first primorial exceeding N, even this primorial would
be at most R_r Z^j ≤ n, impossible. The integer R_(r+j) U_18 is
strictly smaller than n (strict also at j = 0). Hence

    2^r T_2(F) > τ(R_(r+j) U_18) ≥ 2^(r+j) T_2(U_18),
    F < A T_2(F)^18,           T_2(F)^19 ≤ C F.

Raise the first bound on F to power 19 and substitute the second one
to get F < A^19 C^18. Use B = max(U_18, floor(A^19 C^18)), also capped
at N/2 for n > 1. B has 3,332 bits, or 1,003 decimal digits. Thus
R_352 > B and the support of a repeated record ends by p_351.

### Building the frontier in exact.py

The function shifted builds candidates for T_k records up to B, here
k = 2. Such records have decreasing exponents by the exchange above.
Write Q for the prime at the end of the first primorial greater than B.
It is absent in every record considered. For a prime p let b be the
first positive integer with p^b > Q. An exponent a ≥ (k+1)b − k is
impossible. Replacing b copies by Q lowers the value and changes T_k
by the factor

    (k+a−b)(k+1) / ((k+a)k) ≥ 1.

Consequently the loop need only try a ≤ (k+1)(b−1).

Construct the exponents from the largest eligible prime downwards.
A tail with product z after p_i can receive e copies of p_i only if
z R_i^e ≤ B and e is at least the largest exponent of the tail.
Use an integer score, multiplying by k+e even when e = 0, so that
all tails at the same stage have a common denominator. Sort by product
and discard any tail whose score is matched or beaten by a cheaper
one. This is safe even if the cheaper tail would violate the ordering
of exponents at the join. Appending it to the same prefix still gives
an actual smaller integer of at least the same score. Hence a true
record cannot have a discarded tail. The final frontier has 53,353
patterns including F = 1.

## 3. Proving no HCN was omitted from the table

For each table row reconstruct r by counting prior occurrences of its
stalk. Check the pattern is legal, that its T_2 score matches the
frontier, and that n and τ(n) are both strictly increasing in row order.
Cancel the common primorial and common powers of 2 to keep the arithmetic
small. There are 5,229,441 such rows below N, excluding 1. The source
contains a few rows above the cutoff which are not claimed here.

For each frontier pattern F test the whole integer interval

    max(1, number of primes in F) ≤ r,   R_r F < N,

except for the rows explicitly present on its stalk. For an omitted
candidate n = R_r F, find a table row w = R_s G with w < n and
τ(w) ≥ τ(n). Search by exact binary length and normalized score and
then verify both inequalities directly using integers. **The witness
does not itself need to be an HCN.** Use Thomas's exchange argument
(FAMILIES.md, Lemma R) to cover whole subintervals.

* If s ≤ r then for any later step r+d multiply w by the next d new
  primes after p_s. The divisor count increases by 2^d and the cost
  is at most that of extending the target by d primes.
* If s ≥ r then at any earlier admissible step r−d remove one copy
  of each of the largest d primes of w. This divides its value by at
  least as much as for the target. Each removal retains at least half
  of the divisor count, which is enough.
* If s = r both directions apply.

Each witness therefore discards at least half of the interval when
chosen at its midpoint. The run checked 1,041,657 witnesses covering
1,032,381,230 omitted pairs out of 1,037,610,671 admissible pairs.
This proves completeness subject to the implementation. It also proves
soundness: if a listed row failed the record test, the smallest earlier
integer with enough divisors would itself be HCN and therefore listed,
contrary to strict increase. The exceptional row 1 is immediate.

## 4. The small range, 1 ≤ n < 10^961

small.py restores 1 and finds 25,356 HCN. For each, the earlier HCN
dividing it are counted by componentwise comparison. Only 485 are strict
h records among HCN. For each such candidate at zero-based index i
with H = h(n), a smaller integer must cover at least H of the i earlier
HCN to disqualify it. No HCN ≥ n can divide that integer.

It suffices to consider the least common multiple of the earlier HCN
covered by a rival. Taking it does not increase the rival or lose any
covered HCN. Its levels are the coordinatewise maxima of those of
the covered HCN. Thus at level k it suffices to try the observed widths
and zero, charging R_t for width t. A choice misses all earlier rows
whose k-th width exceeds t. Union the masks of missed rows. Prune
if more than i−H are missed, or if even the cheapest completion is
at least n. Ignore duplicate masks except for the cheapest width.
Unordered width choices are harmless: multiplying the corresponding
primorials still gives an integer divisible by every covered row.
Every reported rival is separately checked from its actual exponents.

There are 378 exclusions and 107 double records. early_cases.jsonl
contains [zero-based HCN index including 1, H, smaller witness or null,
visited search nodes]. The three groups have 70, 25 and 12 members.
The list matches the earlier project, including every h score.

## 5. The large range, 10^961 ≤ n < 10^96000

Here the test covers **every HCN**, even those that are not h records.
Let a..b be all target steps for one F in the specified range. Choose
a fixed integer 0 < u < p_a. At step r compare

    n_r = R_r F,           m_r = R_(r−1) F u < n_r.

The tip p_r occurs only once, checked at a. The lost HCN are precisely
the divisors using p_r. With exponents in decreasing order these
are one per stalk G dividing F and active at r. Compute the maximum
of this count from a through b. For the gain, find distinct stalks W
with W ∤ F and W | F u, and count only their nodes at steps below a.
Each such node divides every rival m_r and none of the n_r. The
support of W is in the first a−1 primes because the winning node
already existed there. In particular, even if the original tip is
later restored, the missing repeated prime is still missing.
A tie with the maximum loss suffices.

blocks.py selects witnesses and verify_blocks.py independently checks
the order, range boundaries, coverage, loss maxima and integer divisibility
of the repeated parts. Each line in blocks.jsonl is
[zero-based target family ID, a, b, u, maximum loss, certified gain,
list of winning family IDs] in the supplied NPZ order. The interval a..b
is inclusive. No family needed splitting.

* 5,204,086 target HCN in 22,946 stalks.
* 22,812 target stalks, containing 5,189,285 HCN, needed only one
  winning stalk in the saved certificates.
* The remaining 134 target stalks used at most nine winning stalks.
  No minimality is claimed.
* Target 20679 has 1,196 nodes, from step 14428 to 15623. The single
  graft u = 2 wins at least 842 nodes from stalk 19364 against a maximum
  loss of 40 at any one step.

## 6. Scope and reproducibility

Run the following inside the extracted archive with Python and NumPy.
Keep assertions enabled. No network or original repository is needed.

    python -I -B avance_2027/exact.py
    python -I -B avance_2027/small.py
    python -I -B avance_2027/verify_blocks.py
    python -I -B avance_2027/blocks.py

An optional negative test and a small brute-force cross-check are included.
Run `python -I -B avance_2027/tests.py`. This edits a copy in memory,
not the archive. It removes one real HCN while preserving strict order,
then confirms that the completeness audit rejects the damaged list.

The last command in the four-line block regenerates the selection and checks it against the
saved file. The first three suffice for verification. The wider project
also has endpoints.py, a previous, separate candidate-based check.

In a matching Lean 4.37.1 Mathlib environment, check hunlean/WholeStalk.lean
as an independent file. The lemmas oldGainPersists and wholeStalk extend
the earlier general tests. Also, extendBase and repeatRecord prove a
general version of the shifted record reduction: if F is a record when
scoring v by τ(A v), it stays a record after replacing A by A D for
any positive D coprime to F. Start with A F an HCN and take A to be
its primorial. Adjoining all remaining primes up to F once then gives
an anchor for which τ(A D v)/τ(A D) = T_2(v) for every v ≤ F.
This interpretation by a common denominator is a paper argument.
Their printed axioms are propext, Classical.choice
and Quot.sound. All statements in this file can be checked without importing
the open conjecture. The arithmetic enumeration and script execution
have **not** been formalized. The argument is a finite result only.

Thomas's original project supplied the data, the family viewpoint and
the exchange argument. The new audit and proof extensions were developed
with OpenAI Codex. The original source credits and license remain in the
archive. Nothing has been submitted to Palomar.
