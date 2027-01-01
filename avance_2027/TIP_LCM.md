# Complete layers as LCM witnesses

Hail · 31 December 2026 · Finite test of an alternative to the size prefix
in [Lemma B0](../next_hun/night7/LEMMA_B.md). Based on the [million-digit
table](MILLION.md). All counts on this page exclude 1. Adding 1 to both
divisor counts leaves every comparison unchanged.

## Result worth following up

Write r = ω(n), the number of distinct prime factors. For **all 92,754,447**
highly composite numbers (HCN) with r ≥ 10,000 in this table, the LCM of
all table HCN with at most r−14 distinct primes is smaller than n and has
at least as many HCN divisors. In fact **14 through 21** are exactly the
constant integer offsets that pass the two tests below throughout this
range. The cutoff on n is strict at 10^1000000. These numerical constants
are empirical and the result gives no bound beyond the table.

The simplest count certificate uses just **one prime power per stalk**.
It holds on every one of the 100,826 stalks in this range. The offending
prime power may depend on the stalk. Thus the frequency of one missing
prime power can suffice without estimating the union of many misses.

## Definitions and proof of the test

Work with a table containing all HCN greater than 1 up to a fixed bound.
Let N(s) be the number of rows with ω ≤ s, counting individual HCN, and
let T(s) be their LCM. Set N(0) = 0 and T(0) = 1. Every HCN divisor of
a candidate n in the table belongs to this table if it exceeds 1.
For any d between 1 and r, a sufficient test for eliminating n is

    T(r−d) < n    and    N(r−d) ≥ h(n).

Indeed each of those N(r−d) distinct HCN divides T(r−d). These are valid
rivals even when T(r−d) itself is not highly composite. This test groups
the HCN by support size. It does not require the groups to be ordered by
the magnitudes of their members.

For each n, the permissible offsets form an integer interval, possibly
empty. The size test becomes easier with increasing d and the count test
becomes harder. Equivalently, set s to the first index with N(s) ≥ h(n).
A witness exists exactly when T(s) < n.

## One prime power over an entire stalk

Let R_r be the r-th primorial. A stalk consists of n_r = R_r F with fixed
repeated part F for a ≤ r ≤ b. Clip a to the lower end of the range being
studied. Write T(s) = R_s C(s), valid here because every support size from
1 through 169,391 occurs. The repeated factor C(s) is obtained from the
coordinatewise maxima of repeated level widths among stalks born by s.
In particular C(s) divides C(s+1).

Choose a fixed d ≤ a. Let W be the largest number of HCN at any one
support size between a−d+1 and b. The following two conditions suffice.

1. C(b−d) < F times the product of the last d primes of R_a.
2. Some prime power absent from every n_r divides at least d W table HCN
   of support size at most a.

For the first test use monotonicity of C and the increase of a product
of consecutive primes. This gives T(r−d) < n_r for the entire stalk.
For the second, the missing HCN are among the N(r) entries but none
divide n_r. All HCN divisors of n_r have support size at most r. Therefore

    h(n_r) ≤ N(r) − d W ≤ N(r−d).

This argument only needs counts of absent divisors in the table.
Some may be larger than n_r. They still contribute to N(r), and the
argument does not treat them as earlier HCN in numerical order.

For level k ≥ 2 let v = c_k(n_r) be the number of primes with exponent
at least k. It stays fixed along this stalk. The power p_(v+1)^k is
absent from n_r and present in every HCN with c_k > v. Count these
at support sizes through a for each k, keeping the best count.
This proves the second test at d = 14 in the stated range by summing
interval lengths for single levels, independently of the full h algorithm.

The tightest ratio of the best single count to W occurs in zero-based
row 20101, over r = 14,200 through 14,969. The repeated width c_2 is 183.
The square of the 184th prime, 1097, is missing. It occurs in 5,360 HCN
through r = 14,200, whereas W = 356 and 14 W = 4,984. If the level is
fixed in advance the test can fail. The calculation encounters stalks
requiring each of levels 2, 4, 5, 7, 9, 15, 16 and 17 individually under
these particular bounds, and this set still misses 866 stalks.

## Sharp offsets and cross-checks

For the interval r ≥ 10,000 the following two rows rule out all constant
offsets outside [14,21] for the displayed two-test criterion.

* Row 107313 at r = 154,241 fails the size test at d = 13 and passes
  at d = 14.
* Row 19857 at r = 13,909 has h = 3,522,805. The count at d = 21 is
  3,522,936. At d = 22 it is 3,522,619.

From r = 1,500 onward just two choices, 4 and 14, suffice. Exactly 323
candidates there need the fallback when trying 14 first. For example,
row 10428 at r = 5,374 has h = 1,119,808 and N(r−4) = 1,119,842.
The size test passes. N(r−14) is only 1,117,299.

| Inconclusive test on HCN greater than 1 | Whole table | More than 961 digits | Largest by digit length |
| --- | ---: | ---: | ---: |
| Prefix by numerical size | 243 | 50 | 5,101 |
| Complete layers, allowing variable d | 199 | 17 | 4,893 |
| Both inconclusive | 168 | 17 | 4,893 |

The two tests complement each other. The layer test removes 75 cases
left by the size prefix, which in turn removes 31 left by the layers.
The latest common survivor is row 3803 at r = 1,344. The 17 large cases
here are a different set from the small exceptions to the largest-prime
replacement rule in [seventeen.tsv](seventeen.tsv). All 17 large cases
already have replacement witnesses. The 168 common survivors include
106 true HUN greater than 1. The HUN count in the table has not changed.

## Reproduction

Run `python -I -B avance_2027/tip_lcm.py` from the workspace root with
NumPy, intervals_1000000.npz and exceptions_1000000.tsv available.
The script uses the prime sieve and mask helpers from the million-digit
calculation. It checks all 2,020 HCN with r ≤ 60 by ordinary LCM and
divisibility operations. It then uses stalks to compute h and prefix counts.
For a fixed d the hardest size comparison occurs at the first tip or at
a change of C(r−d). The code also checks every potentially inconclusive
individual ratio after a conservative bound on each stalk segment.
The single-prime-power test uses separate counts by level.

The argument suggests looking for a variable offset d controlled by the
width of the repeated levels, together with a lower bound on the most
frequent missing prime power relative to local layer sizes. No such
asymptotic bound has been proved here. This computational test has not
been formalized in Lean.
