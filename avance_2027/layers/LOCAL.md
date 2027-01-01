# Local HCN enumeration and frequent prime powers

Hail, 1 January 2027. Research notes for review. See the accompanying
CHECKPOINT.md for numerical results and reproduction commands. These
are finite computations. No claim of finiteness of the set of HUN follows.

## 1. Two different records

Write τ for the number of positive divisors, and call a positive integer
a champion (HCN) if it beats every smaller positive integer on τ. Write
h(n) for the number of champions dividing n, including 1. A HUN is a
champion that also strictly beats every smaller positive integer on h.
A rival for the second record can be any smaller positive integer.

Use the notation of SEPARATION.md. Let p_i be prime number i, R_s the
product of the first s primes and S_s all champions with at most s
distinct prime factors. Write N(s) for their count and T(s) for their
least common multiple. A champion has decreasing exponents in the weak
sense. At support r its form and divisor count are

    R_r F,    F = ∏ R_(v_k),    τ = 2^r ∏ ((k+1)/k)^v_k,

where k starts at 2 and v_k counts primes of exponent at least k.
A fixed vector v is called a profile. Its occurrences are represented
by inclusive intervals of support. See PACKETS.md for the prime-only
lower and upper profiles l(s), u(s) and the prefix pruning argument.
Every actual profile at s lies coordinatewise between these bounds.
The lower bound remains valid for larger supports, even beyond the
chosen cap. Upper bounds are only used through the cap.

## 2. A local enumeration theorem

For a target interval [x,y], choose a positive padding e and write
L = x−e and U = y+e. Run the joint prefix comparisons of PACKETS.md
on [L,U] with component limits l(L), u(U). All HCN of support in that
larger band survive. They need not be the only survivors. Sort survivors
by repeated cost f. Their divisor gains g are strictly increasing in
that order. Costs and gains can be normalized by factors common to every
profile, as in PACKETS.md. Let min and max refer to this surviving list.

Two exact inequalities suffice to localize all comparisons.

    2^(e+1) min g > g(u(L))
    max f < f(l(U)) R_(U+1) / R_y

The implementation asserts both inequalities. At support below L even
the upper gain is too small to challenge a survivor in [x,y].
Above U even the lower cost is too high. This reasoning only needs
to exclude HCN competitors. If a number fails the record test, the
least number attaining at least its divisor count is a smaller HCN.

At support r in [x,y] compare a survivor (f,g) with the cheapest profile
of gain at least 2^t g at support r−t, and the cheapest of gain at least
g/2^t at r+t, for positive t that can reach the padded band. The competitor
is found by binary search in the gain list. With f' its cost, the first
comparison rules the candidate out precisely when

    f R_r / R_(r−t) > f'.

The second rules it out when

    f > f' R_(r+t) / R_r.

The first excludes an upper interval and the second a lower one.
Equal support was dealt with by sorting and pruning. Every remaining
candidate is therefore an HCN and every HCN remains. Comparing to a
survivor that is not itself an HCN is safe, since a cheaper integer with
sufficient gain suffices. For comparisons beyond the padded interval the
code checks the smaller support can still hold the repeated profile.
The increasing fresh-prime product also lets the search stop as soon
as even the cheapest profile becomes too expensive.

The two extension runs use this same theorem and implementation with
different endpoints, widths, padding and prefix comparison depths.
They are a consistency check. The earlier global enumeration through
eight million primes used a different algorithm. The local algorithm
reconstructed all 10,594,293,059 occurrences from support 1,000 through
8,000,000 exactly, including each interval endpoint and exponent.

The additional check reverse.py visits the levels in reverse order,
pruning by same-support dominance alone during the construction. It
uses padding 384, retains a much larger list and computes the two
cutoffs separately. On the 55 initial blocks and 15 extension blocks
using triples below, the recomputed profiles and endpoints matched.
The same was true for the 2,051 champions at support 64,000,000.
This audit shares the initial prime bounds. It recomputes all witness
windows for the selected blocks, and checks the recorded frequencies
for the extension triples. reverse_check.txt lists the target endpoints,
the lower end of the witness window, the number of retained profiles,
the number of reconstructed intervals and the number compared.

## 3. Local frequency criterion

Take a block [x,y] and a positive d with T(r−d) < n for every champion n
at support r in this block. Let W bound the number of champions per
support from x−d+1 through y. A power is frequent if it divides at least
d W champions of support at most x. One can count only those in a
shorter interval ending at x. Suppose n lacks such a power. Then

    h(n) ≤ N(r) − d W ≤ N(r−d) ≤ h(T(r−d)).

Hence n cannot be a HUN. The frequency counts for different powers are
never added. Their witness sets can overlap arbitrarily.

For a prime-only way to exclude simultaneous possession of powers,
suppose n has p³ and q² as divisors for distinct primes p and q. If
a prime t absent from n satisfies t < pq, replace pq by t. The
divisor count is multiplied by at least (3/4)(2/3)2 = 1. This is
impossible for a champion. Therefore if both powers are frequent,
every candidate fails one of the two record tests. See the Lean
theorems sale, squareCube and frequentPair in LayerExchange.lean.

More generally, remove b_i copies from distinct primes of exponents
at least k_i, where 0 < b_i < k_i. Insert j fresh primes. It suffices
that the removed product exceeds the inserted product and that

    ∏ (k_i+1) ≤ 2^j ∏ (k_i+1−b_i).

Both checks use integers. In particular removing one copy at each
of levels k through 2k−1 has loss at most two by telescoping. If
a prime occurs at several of these levels, consecutive removals at
that prime obey the same telescoping bound. The search in sale.py
uses a floating-point order only to propose witnesses. The accepted
products are checked exactly in sale.py and replay.py.

## 4. The checked local window

For the blocks tested, count only the supports

    x − 5 floor(√x) + 1, …, x

and require at least max(d W, ceil(y/40)) occurrences of each chosen
power. The extra threshold probes how much margin is available. It is
not required for the theorem. Between 10,000 and eight million the
prime-only block calculation gives 5,385 test blocks. Of those, 5,345
have a one-prime replacement, 28 more have a two-prime replacement,
and the remaining 12 are excluded by testing all surviving profiles
against the frequent powers. In those 12 cases residual.py recomputes
the survivor list. replay.py separately checks the frequencies and
verifies the exchanges in the other blocks. There are 3,355 distinct
powers checked in all. These counts refer to witnesses found, not
minimum possible lengths.

For example, the last block [7,994,869,8,000,000] has d = 22 and
W ≤ 2,730 including the end of the preceding block. From 7,980,735
through 7,994,869, the powers 2417³ and 58733² occur 6,159,084 and
282,060 times. Their bases multiply to 141,957,661, greater than the
largest possible next prime 141,650,963. This certifies the whole block.

## 5. Beyond eight million

For the extension, use the actual local HCN rows. Refine both partitions
by their combined endpoints and check equality of the clipped rows.
For each block take the coordinatewise maximum through y, including the
old table. Its repeated product C is an upper bound on the repeated
part of T(r−d). Choose d by directed bit bounds so that

    C < F R_x / R_(x−d)

for all current profiles. A positive integer of bit length b lies in
[2^(b−1), 2^b). Summing those lower and upper exponents on the repeated
primorial factors and using p_(x−d+1) for every tail price suffices.
The second verifier uses the bit lengths of the squares and the actual
tail product. It also recomputes all support widths and missing counts.

For each level k choose the largest index i such that p_i^k is frequent
in the short window and the stronger threshold above holds. Select a
subset of these powers that leaves no current profile containing every
chosen power. Split the block if needed. The stored entries are
[x,y,d,W,threshold,[[k,i,observed count],…]]. This direct check does not
require a one-prime exchange. The second verification uses only the
second partition for the new rows.

To certify D decimal digits, bound the primorial R_(K+1) from below
by multiplying in chunks and summing the integer floors of their binary
logarithms. The two verifiers use different chunk lengths and rational
lower bounds on log₁₀(2), each justified by comparing integer powers.
Every integer with at most D digits then has at most K distinct primes.

## 6. How many different powers does a whole block need?

For each fixed block and threshold it suffices to consider the largest
frequent index at each level. Replacing a smaller index by this one
can only increase the set of profiles excluded. The program
cover_degree.py represents the surviving profiles as bits and intersects
these sets in order of increasing subset size. It also checks the
individual witness counts on the reconstructed table.

Of the 5,385 blocks from 10,000 through eight million, 5,292 needed two
powers, 91 needed three, and two needed four at the original thresholds.
The last two started at 32,016 and 32,296. Both used the same four
powers, 29^5, 7^9, 3^17 and 2^27.

For each of those 93 blocks needing more than two, fine.py computes
the smallest positive d with C(y) < min(F) R_x / R_(x−d), taking the
minimum over every profile in the block. Here C is the repeated part of
the actual prefix LCM. It then uses the exact maximum N(r)−N(r−d) over
the block as the frequency threshold in the same short window. This
removes the optional y/40 requirement. Now 38 of the 93 have a pair
and 55 have a triple. Thus the two calculations together give a
certificate using at most three powers per block in the initial range.
This result concerns missing powers. It does not assert that every
pair gives a one-prime exchange.

## 7. A sharp three-power example

At r = 13,728 there are 337 champions. The least common multiple through
r−8 is below the smallest one. The least common multiple through r−7
is not. The loss is N(r)−N(r−8) = 2,718. A common offset satisfying
the size test for the whole layer cannot permit a lower threshold.
Use all of S_r here. There are 24 maximal frequent powers at levels 2
through 25. Higher levels cannot reach the threshold. Level 1 cannot
exclude anyone at r.

The three rows numbered 19802, 19460 and 19751 in support_8000000.npz
(zero-based) are all active at r. Among the 24 powers they respectively
lack only the following sets.

* 47^4
* 1069^2 and 23^5
* 139^3, 3^15 and 3^16

The sets are disjoint. Two powers exclude at most two of these three
champions. The same holds for any other qualifying powers, since each
can be replaced by the maximal one at its level. Yet the triple 1069^2,
47^4 and 3^15 excludes all 337. Its frequencies are 9,990, 42,942 and
598,041. The program triple_check.py verifies every pair directly.
There are five winning triples among the 24 maximal powers.
This is a lower bound for the common-frequency criterion at this
support, not a claim about all conceivable methods of exclusion.

## 8. The open question

Does a sufficiently frequent missing power always exist at large
support for an offset that also satisfies the size inequality? The
finite short-window test suggests a specific question with local input.
Neither its window length nor the threshold y/40 is an asymptotic
conclusion. A failure of this test would not by itself produce a HUN.
