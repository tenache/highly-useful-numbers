# HUN audit: exact missed-profile counts and local exchange witnesses

Date: 2026-12-24

## Executive result

The supplied brief and notes are enough to formalize useful exact tests, but not enough to independently certify the reported search through 45,798 decimal digits: neither the large-run generator, the full HCN exponent-vector catalogue, nor run logs/certificates were included.

Two corrections are important:

1. A zero *non-strict* shortfall does not identify an HUN. For example, `h(4)=h(6)=3`; 6 is an HCN but not an HNN because it ties the earlier record at 4. For an HCN `N`, the exact condition is `h(N) > R(N)`, where `R(N)=max_{m<N} h(m)`. Equivalently, `R(N)-h(N)` must be **negative**, not merely zero.
2. The proposed missed-HCN categories should be defined by the **first offending prime**. This creates a disjoint, exhaustive partition and forces the category counts to sum exactly to `Q(N)-h(N)`.

A further useful test is a one-prime exponent exchange. For `N` with prime-exponent vector `a`, move one factor from a larger prime `p_j` to a smaller prime `p_i`. The resulting integer is earlier than `N`. A simple exact formula describes when this competitor has at least as many HCN divisors as `N`.

The included `hun_local_exchange_audit.py` independently reproduces the elementary search through 2,000,000 and checks these statements. It is explicitly **not** a rerun of the 45,798-digit computation.

## 1. Notation

Write the HCNs in increasing order as `H_1 < H_2 < ...`. Let `p_1=2,p_2=3,...` be the primes. For an integer `n`, write

`v(n) = (v_{p_1}(n), v_{p_2}(n), ...)`,

with zero coordinates after the support of `n`.

Every HCN has a non-increasing exponent vector with initial prime support. Thus if `H` is an HCN, then

`v_{p_1}(H) >= v_{p_2}(H) >= ... >= 1`

through its final prime, followed by zeros.

For a cutoff `X`, define

`Q(X) = #{H HCN : H <= X}`.

If `X >= n`, then every HCN divisor of `n` is included in this catalogue, and

`h(n) = #{H HCN : H <= X and H | n}`.

Define the common-cutoff miss count

`M_X(n) = Q(X) - h(n)`.

For every `m,n <= X`, comparing `h(m)` and `h(n)` is exactly equivalent to comparing `M_X(m)` and `M_X(n)` in the reverse direction.

## 2. Strict-record correction

Let

`R(n) = max_{m<n} h(m)`.

Then, by definition,

`n is HNN  <=>  h(n) > R(n)`.

So an earlier `m<n` with `h(m) >= h(n)` disproves that `n` is HNN. Equality matters.

The quantity `R(n)-h(n)` is negative for an HNN, zero for a tie with the previous record, and positive when `n` is below the previous record. Therefore a zero gap is not sufficient to certify an HUN.

Small exact counterexample:

- `h(4)=3`;
- `h(6)=3`;
- 6 is highly composite, but 6 is not highly nested.

The `shortfall` in the brief must be defined against the previous record at each individual candidate, or replaced by the signed margin `R(n)-h(n)`. If the existing code instead uses a bucket-level or endpoint-level statistic, its exact definition and record-update convention should be documented separately.

## 3. Exact first-offender partition of missed HCNs

Fix a candidate `n <= X`, and write `a_i=v_{p_i}(n)`. For `q>=0`, define

`A_q(n;X) = #{H HCN : H<=X and v_{p_i}(H)<=a_i for every i<=q}`,

with `A_0(n;X)=Q(X)`.

For `q>=1`, define

`C_q(n;X) = A_{q-1}(n;X) - A_q(n;X)`.

Equivalently, `C_q` counts HCNs whose **first** prime coordinate exceeding the exponent of `n` is `p_q`:

- they fit under `n` in coordinates `1,...,q-1`;
- they have exponent greater than `a_q` at `p_q`.

These sets are pairwise disjoint and cover every HCN not dividing `n`. Once `q` passes the support of `n`, the first coordinate with cap zero detects every HCN with an additional prime factor. Consequently, taking `q` through the full prime support of the HCN catalogue gives the exact identity

`Q(X) - h(n) = sum_q C_q(n;X)`.

This is a proved identity, not a heuristic.

### Lemma: only exponent-drop boundaries can be first offenders

Suppose `n` is HCN, so `a_1>=a_2>=...`. If `q>1` and `C_q(n;X)>0`, then

`a_{q-1} > a_q`.

**Proof.** Any HCN counted by `C_q` has exponent vector `b` with `b_{q-1}<=a_{q-1}` and `b_q>a_q`. But HCN exponent vectors are non-increasing, so `b_{q-1}>=b_q>a_q`. Hence `a_{q-1}>a_q`. ∎

Thus the only possible first-offender coordinates are:

- `p_1=2`; or
- the first prime of a new, lower exponent block in `n`; or
- the first prime after the support of `n` (the transition from exponent 1 to 0).

This formalizes the “one or two undecided primes” observation. It also shows why the counts should be tabulated by first offending prime, rather than by overlapping descriptions such as “has an extra 7”.

### Data issue in the supplied examples

The listed explanations sum to 113 at 300 digits, 336 at 1,000 digits versus 339 total misses, and 2,360 at 2,000 digits versus 2,426 total misses. Unless those are explicitly labelled as selected leading causes, they are not exhaustive. A first-offender partition will be exhaustive by construction and the counts must sum exactly to the stated total.

## 4. Exact local exchange lemma

Let `n` be an HCN with exponent vector `a`. Choose prime indices `i<j` with `a_j>=1`, and define

`m = n * p_i / p_j`.

Since `p_i<p_j` and `p_j|n`, `m` is an integer with `m<n`.

Let `G_{i,j}(n;X)` be the number of HCNs `H<=X` satisfying

- `v_{p_i}(H)=a_i+1`;
- `v_{p_j}(H)<=a_j-1`;
- `v_{p_k}(H)<=a_k` for every `k` other than `i,j`.

Let `L_{i,j}(n;X)` be the number of HCNs `H<=X` satisfying

- `v_{p_i}(H)<=a_i`;
- `v_{p_j}(H)=a_j`;
- `v_{p_k}(H)<=a_k` for every `k` other than `i,j`.

These are respectively the newly gained and newly lost HCN divisors when passing from `n` to `m`. Therefore

`h(m)-h(n) = G_{i,j}(n;X) - L_{i,j}(n;X)`.

**Proof.** The exponent cap vector of `m` equals `a+e_i-e_j`. An HCN dividing `m` but not `n` must exceed the old cap at coordinate `i`, hence have exponent exactly `a_i+1` there, and must satisfy the reduced cap at `j`; all other caps are unchanged. This gives `G`. An HCN dividing `n` but not `m` must have exponent exactly `a_j` at `j`, while satisfying the old cap at `i` and all other old caps; this gives `L`. All other HCNs are either divisors of both or of neither. ∎

Take `X=n`; HCNs larger than `n` cannot divide either `n` or `m`, so this cutoff is complete.

### Corollary: a finite witness that a candidate is not HNN

If, for some `i<j`,

`G_{i,j}(n;n) >= L_{i,j}(n;n)`,

then `h(m)>=h(n)` for the earlier integer `m=np_i/p_j`. Hence `n` is not HNN.

### Testable eventual-exchange conjecture

There exists a digit threshold `D_0` such that every HCN `n` with more than `D_0` digits has some pair `i<j` for which

`G_{i,j}(n;n) >= L_{i,j}(n;n)`.

If proved, this would prove that there are only finitely many HUN. It is a sharper target than separately estimating the number of misses of an HCN and the number of misses of an unspecified competitor.

It is not proved here. It can be tested exactly on any finite HCN catalogue by computing `h(n)` and `h(np_i/p_j)` for all relevant pairs.

A natural extension, if one-unit exchanges fail, is to test

`m = n * (p_i/p_j)^t`, for `1<=t<=a_j`,

and then more general exponent perturbations `b=a+u-v` with `sum_k (b_k-a_k) log p_k < 0`.

## 5. Small-range experiment, independently rerun

The included script uses the elementary divisor-sieve search through `2,000,000` and reproduces:

- 40 HCNs;
- 21 HNNs;
- 16 HUNs, ending at 665280.

The strict-tie check gives `h(4)=h(6)=3`, while 6 is not HNN.

There are six non-HNN HCNs above 221760 and at most 2,000,000. Each has a one-unit exchange witness:

| HCN `n` | Earlier competitor `m=n p_i/p_j` | `h(m)` | `h(n)` |
|---:|---:|---:|---:|
| 277200 | 110880 (`2/5`) | 23 | 23 |
| 498960 | 332640 (`2/3`) | 28 | 27 |
| 554400 | 332640 (`3/5`) | 28 | 27 |
| 720720 | 110880 (`2/13`) | 23 | 22 |
| 1081080 | 720720 (`2/3`) | 22 | 18 |
| 1441440 | 221760 (`2/13`) | 25 | 25 |

This is suggestive but tiny compared with the target range. The witness condition is not true for every small non-HNN HCN; the proposed conjecture is only eventual.

The script also verifies the first-offender partition for `n=1441440`: counts `{2: 3, 3: 8, 5: 4}`, summing to `Q(n)-h(n)=15`.

## 6. Audit of the 45,798-digit enumeration

The two supplied files contain no large-run source code, no HCN exponent-vector data file, and no run logs. Therefore the large computation cannot yet be independently reproduced or certified from these uploads.

There is, however, an exact finite-enumeration route already reflected in OEIS:

- A181804 is the set of numbers that are LCMs of finite sets of HCNs.
- A181805 gives the number of HCN divisors for those candidates.
- A181806 is the subsequence of A181804 at which that HCN-divisor count sets a strict new record.

For a finite bound `B`, let `H_1,...,H_t` be all HCNs at most `B`. Start with `S_0={1}` and update

`S_i = S_{i-1} union {lcm(s,H_i): s in S_{i-1}, lcm(s,H_i)<=B}`.

By induction, after step `i`, `S_i` is exactly the set of LCMs of subsets of the first `i` HCNs that do not exceed `B`. Every HNN `n<=B` belongs to this set because it is the LCM of the HCNs dividing it. Sorting `S_t`, evaluating `h`, and retaining strict records is therefore exhaustive, provided the HCN list itself is complete.

For the **HUN-only** question through `D` digits, it is enough to take `B` equal to the largest HCN with at most `D` digits: every HUN must itself be an HCN, and every possible earlier HNN record for such a candidate is below that HCN. Claiming all HNNs through `D` digits, rather than all HUNs, requires the larger bound `10^D-1`.

### What a checkable certificate should contain

1. **HCN catalogue:** every HCN through the bound, stored as prime-exponent vectors; generator code and a completeness argument; sortedness and exact divisor-count records.
2. **LCM-closure certificate:** either the complete candidate closure with exact factor vectors, or a formally justified pruning/record-only algorithm. Each candidate should carry its HCN-divisor count.
3. **Record verification:** sorted candidate values and strict record comparisons. Equality with the previous record must be rejected, not accepted.
4. **HUN intersection:** exact intersection of the HCN and HNN lists, with the exponent vector and `h(n)` for each entry.
5. **Independent checks:** checksums for data files, software/version details, and a second implementation or verifier for the finite computation.
6. **Shortfall data:** exact per-candidate previous-record value `R(n)`, `h(n)`, and signed margin `R(n)-h(n)`; for every non-HUN candidate in the claimed empty range, ideally an explicit earlier witness `m<n` with `h(m)>=h(n)`.
7. **Missed-profile data:** first-offender counts `C_q`, which must sum exactly to `Q(n)-h(n)`.

A particularly compact computational certificate for the empty range would be one pair `(i,j)` per HCN candidate, together with the verified exchange inequality `h(n p_i/p_j)>=h(n)`. If the one-unit exchange conjecture fails for some candidates, store a more general earlier witness `m` instead.

## 7. Immediate next files needed for a true large-run audit

- The large HCN generator and HNN/LCM-closure generator.
- The full HCN exponent-vector catalogue through the 45,798-digit boundary.
- `study/why_missed.py` and the raw per-candidate output behind the 300-, 1,000-, and 2,000-digit examples.
- The exact definition and raw values used for the reported shortfall series.
- The run log, including how lower bounds were obtained above 6,000 digits.

Until these are supplied, the finite-range claims remain reported computational results rather than independently audited results.

## References checked

- OEIS A181804: https://oeis.org/A181804
- OEIS A181805: https://oeis.org/A181805
- OEIS A181806: https://oeis.org/A181806
- OEIS A181801: https://oeis.org/A181801
