# A local two-power question

Hail, 1 January 2027. This note gives a sufficient asymptotic condition
and an exact finite experiment. The two asymptotic hypotheses are open.

## A sufficient theorem

Let A(r) be the number of highly composite numbers (HCN) with exactly r
different prime factors. A double record (HUN) is also a strict record
for the number of HCN divisors, including 1.

Suppose that, for all sufficiently large integers r,

1. A(r) = O(√r).
2. There are two prime powers each dividing at least c r HCN of support
   at most r, for a fixed c > 0, and no HCN of support exactly r contains
   both powers.

Then the set of HUN is finite.

**Proof.** By FAREY.md, for sufficiently large r one can take a positive
integer d ≤ r^(11/40) for which T(r−d), the least common multiple of
all HCN through support r−d, is smaller than every HCN at r. Indeed
11/40 is strictly larger than the exponent in that note. At most

    A(r−d+1) + … + A(r) = O(r^(31/40)) = o(r)

HCN are excluded by stepping back d layers. Each HCN at r misses at
least c r HCN divisors, because it lacks at least one of the two powers.
For large r the smaller multiple therefore wins. Each bounded support
range contains only finitely many HCN by SEPARATION.md §2. ∎

The same argument allows any fixed number of powers, any positive
constant c, and any width estimate o(r^(29/40)). Even the elementary
size exponent in SEPARATION.md suffices under the two hypotheses above.
The theorem does not prove either hypothesis. In particular there is
no claim that the measured square-root width persists forever.

## What survives without a width hypothesis

There is an unconditional bound on the number of supports with a
double record missing at least c r HCN from S_r, for any fixed c > 0.
In [X,2X] that number is at most

    X^(0.71 + β + o(1)),    β = 0.27446244489233…

Here we use the published global HCN upper estimate
Q(t) = O((log t)^1.71) as stated in
[Products of Consecutive-Integer Ratios, §0.1, p. 3](https://oeis.org/A127588/a127588.pdf#page=3).
It counts champions by size. To convert it, observe
that in S_(2X) the exponent of 2 is O(log X) by SEPARATION.md §2,
all other exponents are no larger, and the largest prime is O(X log X).
Consequently log n = O(X (log X)^2) throughout S_(2X), whence
N(2X) ≤ X^(1.71+o(1)). Use integer endpoints or round down.

Let M be the maximum offset from FAREY.md in this band, so
M ≤ X^(β+o(1)). A double record n at r must have h(n) > N(r−M)
for large X, by the smaller LCM competitor. If N(r)−h(n) ≥ c r,
then N(r)−N(r−M) > c X. Sum these differences over the whole band.
Each individual HCN is counted at most M times. Division by c X
proves the asserted bound. In particular 0.71 + β < 1, whereas the
earlier elementary exponent alone does not clear this cutoff.

Thus hypothesis 2 alone would imply that the set of supports of
double records has natural density zero. This statement concerns
supports. Neither density zero nor the bound above implies finiteness.

## A finite, stricter version tested on 56 million supports

For 8,000,001 ≤ r ≤ 64,000,000 we verified both of the following.

* A(r) ≤ (2/3)√r. In fact for the chosen offset d, the largest width
  from r−d+1 through r is at most (2/3)√r. Also d ≤ r^(11/40).
* One can choose two prime powers each dividing at least ceil(r/40)
  HCN **in the last L(r) supports**, including r, while no HCN of support
  r contains both. The length can be taken as

      L(r) = floor((8912/1409) floor(√r)).

For these finite data, (2/3) r^(31/40) ≤ r/40 holds already at the
left endpoint and thereafter. This gives another way to apply the
counting test. The actual finite d and width bounds come from the
extension witnesses, independently of any asymptotic constants.

## Checking all intermediate supports

For a block [x,y] take only the common window [y−L(x)+1,x] and
require at least ceil(y/40) occurrences for each of the two powers.
This window is contained in the allowed window for every r in the
block. Check that among profiles intersecting [x,y] none contains both.
The calculation subdivides blocks when necessary. The final partition
contains 5,953 blocks. Witnesses were found using the scale-525 stream
and checked with the scale-400 stream. Blocks are inclusive.

The upper-bound certificate radius_max.json stores the worst point
and entries [x,y,[[k,i],[l,j]]]. Here [k,i] means p_i^k with p_i the
i-th prime. In radius_max.py a running rational coefficient is increased
when a single support fails. A successful block remains valid when
the coefficient increases. The final verification in radius.py uses
the final rational coefficient at every block and checks contiguity,
counts and coverage. The search makes no assertion about supports
outside the stated interval.

## Why this coefficient is sharp for this test on this interval

At r = 17,868,841, floor(√r) = 4,227 and the threshold is 446,722.
Among the 1,897 HCN at this support, none contains both 96601² and 3^26.
The first power occurs 683,179 times in both windows below.

| Supports counted | Earliest support | HCN containing 3^26 | Qualifying pairs among maximal powers |
|---:|---:|---:|---:|
| 26,735 | 17,842,107 | 446,721 | 0 |
| 26,736 | 17,842,106 | 446,738 | 4 |

For each exponent k ≥ 2 the program takes the largest prime index
whose k-th power reaches the threshold. Only those maximal choices
need to be tested. Decreasing the index can only increase the set of
candidates containing the power, by monotonicity of HCN exponents.
Larger exponents with no qualifying power cannot help. First powers
cannot help either, since all primes occurring through r divide every
HCN at r. Powers of a common exponent are nested for this purpose.
There are 40 qualifying levels in each window and no single power
excludes everyone. All four pairs in the second row use 3^26.

Any coefficient smaller than 26,736/4,227 = 8,912/1,409 gives length
at most 26,735 here. Shortening a window cannot make a new pair
qualify. This proves sharpness for the stated convention and threshold.
It is not a universal constant for HCN. The lower-bound example is
verified directly in both partitions by radius_edge.py.

At the earlier support 13,728 even looking through the entire past
does not suffice for two powers under the different common-offset
threshold in LOCAL.md §7. The two experiments have different hypotheses.
