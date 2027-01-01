# Complete layers of Thomas's tree

The January extension is in [CHECKPOINT.md](CHECKPOINT.md).
See [LOCAL.md](LOCAL.md) for the local enumeration argument and
[FAREY.md](FAREY.md) for the sharper universal exponent. The rest
of this file records the earlier calculation through 8,000,000.

Hail · Computational and analytic notes

* [RESULTS.md](RESULTS.md) describes the earlier checked range. The table
  cutoff is a number of distinct primes. The guaranteed digit limit is
  a conservative consequence and excludes no positive integer below it.
* [SEPARATION.md](SEPARATION.md) derives an elementary offset for which
  the complete-layer LCM is smaller. It also bounds the number of support
  sizes at which a HUN can miss a specified fraction of the table.
  The remaining frequency inequality is open.
* [LayerExchange.lean](LayerExchange.lean) contains general proofs, including
  the comparison of two separated supports under explicit bundle hypotheses.
  The numerical searches and their completeness are distinct from the Lean
  statements. The parent [MILLION.md](../MILLION.md) covers the original
  double records, including the search against rivals that are not HCN.

## What the computation establishes

An HCN sets a strict record for its number of divisors. A HUN is also a
strict record for h, the number of HCN that fit inside it as divisors.
A tie at a smaller integer prevents the second record. Include 1 in the
total HCN and double-record counts. It cancels out of all layer tests.

For the first 9,999 support sizes the generator reproduces the complete
earlier intervals. By the calculation in the parent directory these
contain 107 HUN, the last having 961 digits. All larger support sizes
through each completed K are covered by certificates of smaller rivals.
Every HCN with more than K distinct prime factors is at least the product
of the first K+1 primes, R_(K+1). For blocks of 512 primes we add the
integer floors of the binary logarithms of their exact products. This
gives a lower bound on log₂ R_(K+1). The integer inequality
2^100000 > 10^30102 converts it to a safe decimal limit. The verifier
uses longer blocks and a tighter independently checked decimal factor.

## Reproduction

Run in this directory with Python and NumPy. Keep assertions enabled.
The scripts import alternate.py and million.py from the parent directory
and check their overlap with intervals_1000000.npz. No external service
is needed. For a small complete example run

    python -I -B fast.py 20000
    python -I -B scan.py 20000
    python -I -B verify.py 20000

Replace 20000 throughout by another support limit K ≥ 10000.
For a slower comparison run `python -I -B support.py 20000`. To compute
the recursive version using full integer costs at every step, add
`--full` after the support limit in the fast.py command.
Existing interval files are checked for exact equality.
The optional batch.py controller runs these stages with a supplied
ISO timestamp and UTC offset as its first argument, followed by one or
more support limits. It uses saved stages and publishes only audited
limits with no uncovered stalks. Run the individual commands above
to recheck an existing stage. Do not mix files generated from different
versions without rerunning the checks.

## Exact support enumeration

For prime p let v_p denote its exponent. Define

    T_k(x) = ∏_p (1 + v_p(x)/k).

Here T_1 is the divisor count. This notation is local to the enumeration.
The LCM denoted by T(s) in SEPARATION.md is a different object.
For any s and H,

    T_k(R_s H) ≥ ((k+1)/k)^s T_(k+1)(H).

Equality holds if all primes of H are among the first s. Outside the
first s primes the denominator on the left is smaller. Consequently,
if a cheaper tail matches or beats the score of a tail of an HCN, it
still does so after all lower levels of the target are reattached.
This would contradict the original record. The replacement needs no
shape or support restriction.

### Finite rectangle

We need the true HCN with r ≤ K and also possible earlier competitors.
Choose a margin M and let Q = p_(K+M+64). The exchange in §2 of
SEPARATION.md limits the height at 2 to 2 floor(log₂ Q). When a level
k ≥ 2 has width s, deleting the last j copies, one each at j primes,
costs a factor at most ((k+1)/k)^j in the divisor count. For every
j ≤ min(64,s), use the smallest g restoring the count by 2^g. Then
g ≤ j, so the first g unused primes are at most Q. The deleted product
cannot exceed Q^g. This gives an upper bound on s by monotonicity of the
last-j product. Widths are also bounded by earlier widths. Thus all HCN
with at most K+M primes lie in the computed rectangle.

Let B be the product of the primorials at the resulting width bounds
for levels k ≥ 2. Increase M and repeat if bit_length(B) > M.
Every candidate R_r F in the rectangle with r ≤ K has F ≤ B < 2^M.
An HCN with more than K+M primes cannot be cheaper. Thus the same
rectangle covers the smallest witness against any failed candidate.
This is why a support cutoff alone is safe even though numeric order
can go backwards in support.

### Recursive endpoint comparisons

Start with just 1 above the highest repeated level. At k ≥ 2 use the
retained tails F in increasing cost, with strictly increasing
T_(k+1) score. For each F allow s from its support size through the
width bound m at level k. Compare the candidate R_s F with R_(s±d) G,
always choosing the cheapest retained G whose score multiplied by
((k+1)/k)^(±d) reaches F's score. Include shifts within 0 through m.
At level 1 require 1 ≤ s ≤ K for targets, allowing positive shifts
past K for competitors. Once G is 1, all larger positive shifts cost
more. Negative shifts stop at zero or when the score is unattainable.

For fixed d > 0, the positive test removes a prefix in s and the
negative test removes a suffix, because a product of d consecutive primes
increases with its starting point. Equality of costs is safe. A zero
shift gives no cheaper eligible tail. At every level a discarded tail
has a valid cheaper witness by the displayed score inequality. Among
the retained candidates no two can be unordered in cost and score,
since the cheaper one would be detected by the other one's shift.
The code checks these strict orders.

The induction need only preserve all tails of genuine HCN. At the final
level every failed candidate has a cheapest earlier witness with at least
its divisor count. This witness is itself an HCN, falls in the rectangle
by the margin argument, and its repeated part was retained. Hence the
final comparisons are exhaustive.

### Why the two sweeps can stop early

Suppose the first tail reaching the shifted target score is G. Let J be
its immediate predecessor. Its score is below the shifted target. If
R_(s±d) J already costs at least R_s F and J passes all further tests in
the same direction at s±d, every later shift is safe. Indeed a cheaper
witness at a later shift would also defeat J, since the score required
by J is lower. The positive sweep visits F in increasing score order
and the negative sweep in decreasing order. Only already computed
one-sided endpoints are used. A test remains true in the favourable
direction by monotonicity. For a positive shift beyond K at level 1,
a successful comparison at K also holds at the larger support. The
total positive shift needed is bounded by the score's binary length
relative to the unit, which the code checks against M.

### Exact comparisons using less memory

For the final sweep a cost x is stored as m and e with
m·2^e ≤ x < (m+1)·2^e. The 112 leading bits are computed from the
leading bits of two factors only when both rigorous bounds truncate
to the same value. Otherwise the product is formed exactly. Products
with consecutive primes are compared by disjoint integer bounds.
Any overlap triggers reconstruction from the stored primorial index
and exact tail, including possible ties. No floating point logarithm
is involved in a decision.

### Certificates

scan.py uses the one-prime-power condition proved in [TIP_LCM.md](../TIP_LCM.md).
For a stalk with repeated part F and clipped interval [a,b], let C(s)
be the repeated part of the LCM through tip s. Choose the smallest
positive d with C(b−d) < F times the last d primes of R_a.
This suffices at every tip in the interval. Let W be the maximum
layer size on [a−d+1,b]. Count the HCN with tip at most a exceeding
the target at one repeated level k. If at least d W do, they are all
missing for the whole stalk. Then the LCM through tip r−d at each r
is a smaller rival with at least the required score.

Each row of cert_K.npz is [family, d, k, missing_count, W]. Family
indices are zero-based. The levels and support sizes are one-based.
verify.py checks coverage of the target rows and recomputes the selected
counts by sums of clipped intervals, the ceiling by coordinatewise
prefix maxima, and layer sizes by sorted starts and ends. It does not
reuse the selection algorithm. It shares the generated HCN intervals.
This is a computer-assisted calculation, open to independent review.
