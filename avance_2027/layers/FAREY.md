# A smaller universal exponent for the layer offset

Hail, 1 January 2027. Proof for review. This argument concerns size.
It gives no positive lower bound on the number of missing HCN divisors.

Use the notation of SEPARATION.md. Write P = p_r and
θ_k = log₂(1+1/k). Set λ = 7.616 and

    β = θ_2 λ/(2λ+1) = 0.27446244489233…

**Claim.** There is an explicit prime-only integer D such that for every
HCN n of support r ≥ 1 we have T(max(0,r−D)) < n and

    D ≤ r^(β+o(1)).

The finite recipe uses integer arithmetic alone. Only its asymptotic
analysis uses an external Diophantine estimate.

## Finite construction

For each k from 2 through 2 bitlength(P) − 2 allow the following costs.

* The vertical cost is floor(P^(1/floor((k+1)/2))) − 1.
* For any bracket 0 ≤ a/b < θ_k < c/d ≤ 1 of positive denominators,
  the cost is

      b + d + floor(P^(c/d)) − floor(P^(a/b)).

Take the smallest available cost per level and sum. In farey.py the
brackets are the successive refinements by mediants starting from 0/1
and 1/1, up to denominator J = max(256, floor(P^(11/40))+1).
The initial pair can be omitted. Stopping when the denominator sum
already exceeds the best cost cannot lose an improvement. The test
uses (k+1)^q > 2^p k^q for p/q < θ_k. Equality is impossible by
coprimality since k ≥ 2. Floors of rational powers are integer roots.

If D ≥ r the claim is immediate. Otherwise put s = r−D. Let v be
the greatest level-k length among HCN of support ≤ s and u the
level-k length of n. The height bound of SEPARATION.md §2 applies.
For the vertical cost remove floor((k+1)/2) copies of the v-th prime
from a maximizer, when v > 0. Its divisor contribution is at least
halved in the sense that at least half remains. The next unused prime
restores the count and costs at most P. Thus p_v is at most the root
used above, so v is at most the vertical cost.

For a bracket, if v−u < b+d the result is immediate. Otherwise take
A = p_(v−d+1), B = p_(u+b), Q = p_(r−a). The definition ensures
D ≥ b+d ≥ a+c. At the maximizer, sell the last d level-k copies
and add c fresh primes, all at most Q. At n, sell one copy of each
of the last a distinct primes and add b copies, one each at indices
u+1 through u+b. Those indices are below the primes sold since
u+b ≤ v ≤ s. Both replacements preserve or raise the divisor count.
By the record property

    A^d ≤ Q^c,    B^b ≥ Q^a.

This also covers a = 0. Since t^(c/d) − t^(a/b) increases for t ≥ 1,

    v−u−d−b+1 ≤ A−B ≤ P^(c/d) − P^(a/b).

The right side is at most the difference of the floors plus one.
Thus v−u is at most the bracket cost. Summing and charging each extra
copy to one of the larger primes with indices s+1 through r proves
the strict size comparison exactly as in SEPARATION.md §3.

## Why the exponent improves

The sole Diophantine input is the lower bound of Georges Rhin, inequality
(8), as given in the [proof of Lemma 5.3 of Lagarias and Soundararajan,
Benford's law for the 3x+1 function](https://deepblue.lib.umich.edu/bitstream/handle/2027.42/135526/jlms0289.pdf?sequence=1#page=13).
For integers p,q with 0 ≤ p ≤ q and q positive it gives

    |q θ_2 − p| = |q log 3 − (q+p) log 2| / log 2 ≫ q^(−λ).

The implied constant absorbs the finitely many small q.

Let H = floor(P^β). At the final mediant bracket of order H around θ_2
the determinant bc−ad is 1 and b+d > H. Both facts follow directly
from the update. The interval length is 1/(bd). If b ≤ d then d > H/2
and |b θ_2 − a| < 1/d, hence b ≫ H^(1/λ). The case d ≤ b is symmetric.
Thus the gap is O(H^(−1−1/λ)). The mean value theorem bounds the
difference of powers by

    O(P^θ_2 log(P) H^(−1−1/λ)) = O(P^β log P).

Here P raised to the bracket gap tends to 1. Both denominators fit
within J. For k ≥ 3 we may instead take H = floor(P^(θ_3/2)).
A final bracket has gap ≤ 2/H even without Rhin, hence cost
O(P^(θ_3/2) log P) uniformly. Summing these O(log P) terms is lower
order because θ_3/2 ≈ 0.207519 < β. Finally P = O(r log r) as in
SEPARATION.md. This gives the claim.

The exceptional-support argument in SEPARATION.md §4 therefore also
works with this smaller β. In a dyadic band [X,2X], for any fixed
δ > 0 the number of supports of a double record missing at least an
X^(−δ) fraction of S_r is at most X^(β+δ+o(1)). Extremely small
missing fractions are still possible under this argument.

## Examples

Run `python -I -B farey.py 154111 91277231 141650939`. The offsets are
279, 804, 861 at supports 14200, 5286860 and 8000000. In the first
example 279 is still too large for the counting test. The finer block
bounds in PACKETS.md have a different role and perform better there.
