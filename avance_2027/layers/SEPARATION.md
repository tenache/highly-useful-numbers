# A size bound for complete layers, using only two prime exchanges

Hail, 31 December 2026. A self-contained argument for review.
This is the size half of a sufficient condition for finitely many HUN.
The frequency half in §5 is open. The bound here is weaker in exponent
than some conditional estimates for prefixes in size order. Its inputs
are elementary and the cutoff is an explicit integer.

## 1. Statement

Let p_i be prime number i, R_s the product of the first s primes and
R_0 = 1. Write c_k(x) for the number of primes with exponent at least k.
A highly composite number (HCN) is a strict record for the divisor count τ.
Its prime exponents decrease weakly with prime size, by interchanging
any inverted pair. Its path in the tree decomposes as

    x = R_r F,    r = c_1(x),    F = ∏_{k≥2} R_{c_k(x)}.

Let S_s contain **all** HCN with at most s distinct primes, including 1.
Set N(s) = |S_s| and T(s) = lcm S_s. These sets are finite, as proved below.
This order by number of different twigs on the path is independent of the
order by the integer itself. S_s includes every HCN divisor of a number
with s distinct primes.

Fix r ≥ 1 and P = p_r. Put L = bit length of P, so P < 2^L.
For each k from 2 through 2L−2 define the following positive integers.

    H_k = least h with (k+1)^L ≤ 2^h k^L
    Y_k = 2^H_k
    l_k = least l with L l² ≥ Y_k
    j_k = L l_k
    D(r) = 3 Σ_{k=2}^{2L−2} j_k.

**Theorem.** For every HCN n with r distinct primes,

    T(max(0,r−D(r))) < n.

In particular, one offset works for every stalk at that tip r. With
θ = log₂(3/2), the offset is O(P^(θ/2) sqrt(log P)) and hence
r^(θ/2+o(1)), with θ/2 about 0.29248. No result about primes in short
intervals or about irrationality measures is used.

## 2. Two exchanges across one separating prime

For m in S_s, a bound for the exponent of 2 also bounds the height of every
other prime. Let Q₀ be any bound on the next unused prime and b its bit
length. If the exponent a of 2 is at least 2b−1, delete b copies of 2 and
introduce the next unused prime. The number decreases strictly since
Q₀ < 2^b. The ratio of divisor counts is 2(a−b+1)/(a+1) ≥ 1, impossible.
Using Q₀ = p_(s+1) proves finiteness of S_s. For s < r we may use Q₀ = P.

Suppose D(r) < r and let s = r−D(r). For a level k in the displayed
range abbreviate j = j_k, l = l_k, H = H_k and Y = Y_k. Set

    a = c_k(n),  b = max_{m in S_s} c_k(m).

We claim b−a < 3j. If b−a < 2j this is immediate. Otherwise take m
attaining b and set A = p_(b−j+1), B = p_(a+j). In particular A > B.

Let h be the greatest integer with 2^h k^j ≤ (k+1)^j and g the least
integer with (k+1)^j ≤ 2^g k^j. We have h ≤ g ≤ h+1, g ≤ j and g ≤ lH.
Take the common separating prime Q = p_(r−h). Indeed s+g ≤ r−h,
since g+h ≤ 2j ≤ D(r). The following two comparisons are exact.

* At m remove one copy of each of the last j primes at level k. These
  are repeated primes, so the support is unchanged. The divisor count
  decreases by a factor at most ((k+1)/k)^j. The next g unused primes
  restore that count and are at most Q. The deleted product therefore
  cannot exceed Q^g, since a cheaper replacement contradicts the record.
  Each deleted prime is at least A, giving A^j ≤ Q^g.
* At n remove one copy of each of the largest h distinct primes. This
  costs a factor at most 2^h in divisor count. Insert one copy of each
  prime at positions a+1 through a+j. Their exponents before insertion
  are at most k−1. They restore a factor at least ((k+1)/k)^j. This
  argument still works if some prime was removed and put back. The
  removed product is at least Q^h and the inserted product is at most
  B^j. The record property yields Q^h ≤ B^j.

Consequently A^j ≤ Q B^j and also

    A^j ≤ Q^g ≤ (2^L)^(lH) = Y^j,    hence A ≤ Y ≤ l j.

This use of the same Q on both sides avoids estimating the distance
between successive primes.

## 3. Integer endpoint gap and total size

If A ≥ B+j then l j ≥ A > B. By the binomial theorem,

    (A/B)^l ≥ (1+j/B)^l ≥ 1+l j/B > 2.

Raising to L gives A^j > 2^L B^j > Q B^j, a contradiction. Thus A−B < j.
Distinct increasing integers at the indicated prime positions give

    b−a−2j+1 ≤ A−B < j,

proving the claim. The proof uses no approximation to a logarithm.

Write b_k = max_{m in S_s} c_k(m). The level-1 part of T(s) divides R_s,
and its repeated levels are exactly the maxima b_k because the profiles
are ordered. Relative to F in n = R_r F, at most
Σ_{k≥2} max(0,b_k−c_k(n)) ≤ D(r) extra prime copies occur. Each is at
most p_s. Even if none of the factors in the opposite direction are
cancelled, their product is strictly smaller than the product of the
D(r) primes at positions s+1 through r. Therefore T(s) < n.
When D(r) ≥ r simply use T(0) = 1 < n.

## 4. Asymptotic size and an exceptional-set consequence

Put θ_k = log₂(1+1/k). We have Y_k ≤ 2·2^(Lθ_k) ≤ 4 P^θ_k, and

    j_k ≤ L + 2 sqrt(L) P^(θ_k/2).

The sum for k ≥ 3 is O(L² + L^(3/2) P^(θ_3/2)), smaller than the
level-2 term. To see the conversion to r without a prime number theorem,
take m = floor(P/2). Each exponent of a prime p in binom(2m,m) is at most
floor(log_p(2m)), by subtracting the factorial valuations term by term.
Thus 2^(2m)/(2m+1) ≤ binom(2m,m) ≤ P^r, whence P = O(r log r).
Together with P ≥ r this gives the claimed exponent.

Here is a further unconditional restriction. Write h(n) for the number of
HCN dividing n, including 1. Put β = θ/2. For every fixed δ ≥ 0, the
number of distinct supports r in [X,2X] admitting a double record n with

    N(r) − h(n) ≥ X^(−δ) N(r)

is at most X^(β+δ+o(1)). In particular it is o(X) for δ < 1−β.
The count concerns support sizes, not individual HCN.

Indeed every such double record has h(n) > N(r−D(r)), since otherwise
the strictly smaller T(r−D(r)) ties it or beats it. Take M the largest
D(r) in this band, so M = X^(β+o(1)) < X for large X. For the indicated
supports the logarithmic increment log N(r) − log N(r−M) exceeds X^(−δ)
by log(v/u) ≥ (v−u)/v for v ≥ u > 0. Sum over the band. Each nonnegative
one-step increment is counted at most M times, giving a total at most
M log N(floor(2X)). The exponent-of-2 bound in §2 bounds the number of
levels by O(log X). Each width is at most 2X, hence log N(floor(2X))
is O((log X)²). This proves the restriction. It allows infinitely many
exceptional supports, and double records with fewer misses remain possible.

## 5. The missing inequality

For any d ≤ r with T(r−d) < n it is enough to exhibit a prime power
absent from n which divides at least N(r)−N(r−d) members of S_r.
These members cannot be HCN divisors of n. The remaining members number
at most N(r−d) and the smaller multiple defeats n.

The theorem supplies d = min(r,D(r)) without data. This choice is
deliberately conservative. The exact numerical test uses a **smaller**
offset determined by the actual stalk endpoints, not D(r). It does not
establish the frequency hypothesis for the analytic offset. Nor does it
show that the numerical offset stays bounded. A proof for all sufficiently
large n, with any valid choice of d, would imply finiteness.

The accompanying Lean file states the exchange and counting implications
in natural-number arithmetic. The passage to indexed primes, the summation
over the levels and the exceptional-set estimate above are written proofs
for review. The computations are separate from the formal statements.

## 6. How much improvement would the explicit bound need?

Run `python -I -B contrast.py` with the support and certificate tables
at K = 8,000,000. This compares two actual births using direct interval
counts, including 1. The maximum usable offset is the largest d for which
N(r−d) ≥ h(n). Larger offsets lose too many HCN. The local offset is a
successful choice verified by integer products. It need not be optimal.

| r | h(n) | Local d | Maximum usable d | Explicit D(r) | N(r−D(r)) − h(n) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 14,200 | 3,612,872 | 7 | 30 | 2,646 | −803,121 |
| 5,286,860 | 6,139,753,516 | 9 | 2,757 | 10,044 | −11,491,050 |

At the first birth N(r−30) exceeds h(n) by 309 and N(r−31) falls short
by 18. At the second, the corresponding differences at 2,757 and 2,758
are +798 and −805. This rules out simply substituting the conservative
bound into the frequency test at these two supports. It leaves eventual
success open. One target is to bound the actual size offset in terms of
the count budget, allowing it to vary with the stalk.
