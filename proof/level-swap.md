# The level-swap reduction

Status: what is proved here, what is computed, what is open. 2026-12-24.

## Notation
- n = 2^{a_2} 3^{a_3} ... with exponents a_p. **Levels:** c_k(n) = number of primes p with a_p >= k (k = 1, 2, ...).
  c_1(n) = number of distinct primes; the largest prime is P = p_{c_1}.
- h(n) = number of HCN dividing n.

## Proved (elementary)
**Lemma 1 (divisibility by levels).** If h and n both have nonincreasing exponents (true of every HCN, by
Ramanujan), then h | n exactly when c_k(h) <= c_k(n) for every k.
*Proof.* With nonincreasing exponents, a_p(h) >= k exactly when p is among the first c_k(h) primes.
So {p : a_p(h) >= k} is contained in {p : a_p(n) >= k} for all k iff c_k(h) <= c_k(n) for all k. ∎

**Lemma 2 (only HCN records matter).** If an HCN n has an HCN n' < n with h(n') >= h(n), then n is not an HNN.
So a HUN must be an *HCN record*: h(n) larger than h of every smaller HCN. ∎

**Lemma 3 (level swap).** Let n be an HCN whose largest prime P appears once (true for every HCN except 4 and 36).
Let S be a set of levels k >= 2, let q_k = p_{c_k(n)+1} (the next prime that would reach exponent k),
and suppose the product of the q_k (k in S) is less than P. Put m = n · ∏ q_k / P. Then m < n and
  h(m) - h(n) >= gain(S) := #{HCN h : c_1(h) < c_1(n), c_k(h) = c_k(n)+1 for k in some nonempty T ⊆ S,
                                      c_k(h) <= c_k(n) for every other k}
                          - #{HCN h : h | n, P | h}.
*Proof.* (See also the amended proof in proof/other-model/second-reply-summary.md: m has non-increasing exponents, and the plateau argument.) m < n by the size condition. HCN dividing n but not m are exactly those using P (m has one copy
of P fewer and P appears once in n). HCN counted in the first set have levels <= those of n + e_T - e_1,
and every such level vector is dominated by the levels of m, except where q_k already appears in n
with exponent below k-1; in that case no HCN satisfies the first condition at k alone (its level k-1
would also exceed n's), so the count only loses terms. By Lemma 1 the counted HCN divide m. ∎
So gain(S) >= 0 proves that n is not an HNN.

**Reduction.** If every HCN record beyond some size X has a level swap with gain(S) >= 0, then every HUN
is below X, so there are finitely many.

## Computed
- All 1,700 HCN records up to 5,200 digits, |S| <= 4 (study/hcn_records.py): no HUN has a gainful swap;
  every non-HUN record from 290 to 5,200 digits has one. So from 290 digits on, the swap picks out
  exactly the HUN. (6 non-HUN records below 290 digits escape it.)
- The loss term (HCN dividing n that use P) stays small: median 44 to 110, at most 184, up to 5,200 digits.
- Tightest case: 4,861 digits, gain 28 = the shortfall there. The swap rebuilds the actual HNN record.

## Open: why a proof is hard
- **The size of the gain is a count of HCN in a region.** Nobody knows how many HCN there are, even roughly:
  Q(x) = #HCN <= x satisfies liminf log Q / log log x >= 1.1436 (Nicolas, with Baker–Harman–Pintz on prime gaps),
  the best upper exponent is a large constant (Nicolas), and Nicolas conjectures the limit ln 30/ln 16 = 1.2267.
  Our data gives about 1.16 up to 45,798 digits. A proof that gain > loss needs local HCN counts to within a
  constant factor, which is much finer than this.
- **Coincidences.** Each prime q changes exponent at sizes governed by t/log q mod 1 (t ~ log of the largest prime).
  A HUN needs many primes to sit in a "settled" phase at once. Ruling that out for good needs lower bounds for
  linear forms in 1/log q, which Baker's theory doesn't cover (it handles forms in log q).
- **Prime gaps.** How many primes near each level boundary can be swapped cheaply depends on primes in short
  intervals, the same input Nicolas's lower bound needs.

## Conjecture (Level-swap conjecture)
Every HCN record past 961 digits has a level swap, raising at most four levels, with gain(S) > 0.
It implies that the 107 HUN found are all of them.

## Update after the other model's review (2026-12-24)
- Lemma 3 checked independently; amended proof in proof/other-model/second-reply-summary.md.
- Ties: gain >= 0 is enough (a tie rules n out). A shortfall of 0 is a tie, not a HUN (once in our data, at 289 digits).
- Loss grows like P^0.38 across the 1,700 records (not P^{o(1)}). A proof needs gain growing like a larger power.
- Conditional theorem and the "uniform level-box conjecture": see the summary file.
