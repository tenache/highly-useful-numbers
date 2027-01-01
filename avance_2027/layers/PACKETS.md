# A prime-only offset that passes the single-power test through eight million primes

Hail, 1 January 2027. Research note for review. The calculation uses
the previously checked HCN table for frequencies. The size estimate is
independent of that table. There is still no proof of eventual frequency.

Use the notation of SEPARATION.md. Fix a support cap K and put J = 128.
The primes needed below extend through K + J. We construct bounds
L(r) dividing F and F dividing U(r) for every HCN R_r F, with U increasing
in divisibility order. They depend on primes alone.

## Independent exchanges

Write c for a proposed index at level k ≥ 2. If c_k ≥ c, for any
1 ≤ j ≤ min(c,J) delete one copy of each prime indexed c−j+1 through c.
To restore the divisor count, introduce g unused primes, where g is
the least integer satisfying 2^g k^j ≥ (k+1)^j. Consequently

    R_c / R_(c−j) ≤ R_(r+g) / R_r.

We may retain any subset of these tests. The code keeps record low g/j.
Deleting b < k copies of p_c instead gives the same inequality with
left side p_c^b and g least with 2^g (k−b+1) ≥ k+1.
Each right side increases with r. Binary search gives necessary birth
thresholds. Enforce all preceding c and k thresholds too. The product
of the admitted copies is U(r). The initial rectangle uses the height
argument in SEPARATION.md and the horizontal tests j ≤ 64 bounded by
p_(K+64)^g. These are safe upper bounds even for r below K.

Conversely, suppose c_k < c. Increase the exponents on primes indexed
c through c+j−1 and sell the largest h primes, one copy each, with
h greatest satisfying 2^h k^j ≤ (k+1)^j. Require c+j−1 ≤ r−h.
The increase in divisor count pays for the sale. Hence if

    R_(c+j−1) / R_(c−1) < R_r / R_(r−h),

then c_k ≥ c is forced. Also, adding k copies of p_c at once at least
doubles its divisor contribution under the same supposition. This forces
c_k ≥ c whenever c < r and p_c^k < p_r. Multiply all forced copies
to get L(r). Each threshold persists at larger r. For each constant
interval of L and U starting at x choose the least positive d with

    L(x) R_x / R_(x−d) > U(x).

This implies T(r−d) < R_r F throughout that interval, since T(r−d)
divides R_(r−d) U(r). The calculation checks d ≤ x. There is no claim
that this choice is bounded as K tends to infinity.

## Joint exchanges on a support interval [x,y]

For each k the possible lengths lie between forced lengths at x and
permitted lengths at y. Sorting lower lengths in decreasing order is
safe because the true lengths are decreasing. Process levels from 2
upwards, extending only weakly decreasing prefixes. With minima a_k
and maxima b_k, store the two integers

    f = ∏ R_(c_k) / R_(a_k)
    h = ∏ (k+1)^(c_k−a_k) k^(b_k−c_k).

For a fixed prefix depth these are proportional to cost and divisor
gain, respectively. Discard a prefix if another has strictly smaller
cost and at least its gain. For each 1 ≤ t ≤ 12 also discard if a
competitor (f',h') satisfies either pair of conditions

    f' R_(y+t)/R_y < f    and    2^t h' ≥ h
    f' < f R_x/R_(x−t)    and    h' ≥ 2^t h.

These are sufficient for a cheaper rival at every r in the interval
using t more or fewer distinct primes. Only the cheapest qualifying
competitor matters. Equal costs determine the same decreasing prefix
by prime factorization. The code checks x−12 ≥ b_2.

Why is pruning safe before seeing the suffix? Attach the original suffix
to the competitor. If the combined lengths are out of order, sort them
decreasingly. The cost is unchanged. For i < j the multiplier (i+1)/i
is greater than (j+1)/j, so sorting can only improve divisor gain.
Hence an actual HCN prefix survives every stage. No assumption that the
competitor itself is highly composite is needed.

The least surviving repeated part bounds all F below on this interval.
For the upper bound take the coordinatewise maximum over survivors and
all earlier intervals, initialized by U(x−1) at the start of a band.
Use the same strict product test as above and keep the smaller safe
offset. The three bands were chosen after examining failures of the
coarser test. They are [10001,16000], [27001,34000], [100001,120000],
with block lengths 100, 250 and 500 respectively.

## Finite frequency check

Run `python -I -B uniform.py` in this directory with the two 8000000
NPZ tables. The calculation imports packet.py and window.py. The optional
standalone packet.py experiment uses the actual F instead of L.
For each stalk on [a,b] clipped at 10000 use D = max d(r) on [a,b]
and W the largest layer width from a−D+1 through b. The certificate
table supplies M, the count through a containing one specific prime
power absent from this stalk. Then N(r)−h(n) ≥ M and
N(r)−N(r−d(r)) ≤ D W. Consequently M ≥ D W suffices.

The largest initial offset was 99. A global bound 99 × 2003 discharged
all but 1113 stalks immediately. All 1113 passed the local single-power
test, including M = 5360 against 14 × 356 = 4984 at 14200. The offsets
at 14200 and 5286860 were 14 and 87, compared with the earlier explicit
2646 and 10044. No additional HCN search range is asserted.

This proves a finite comparison conditional on the checked input tables
and the implementation. For an infinite result one still needs a lower
bound for missing frequencies relative to the cost of the last layers,
or a different rival. These new arguments have not been formalized in Lean.
