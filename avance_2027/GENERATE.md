# 107 double records through 100,000 digits

Thomas's question asks whether the double records ever stop. Here is a
finite result. For 1 ≤ n < 10^100000 there are exactly **107** HUN.
The last in this range has **961 digits**, with h(n) = **25,209**.
The output table is double_records.tsv. This is a computer-assisted
calculation with integer arithmetic. The general theorems in Lean do
not formally certify the entire search. The argument does not bound
what happens beyond the range.

## Reproduce from an empty directory

Copy just exact.py, generate.py, small.py and from_scratch.py into the
same folder. With Python and NumPy installed run

    python -I -B from_scratch.py

No precomputed list is read by the search. If double_records.tsv is
also present, the script compares it with the result **after** the
calculation. This run was tested with only the four Python files.
The independent check of the original project data up to 96,000 digits
is in [PROOF.md](PROOF.md). The two calculations share the repeated
pattern frontier and the small rival search, so they are not independent
implementations of every step.

## The exact stalk generator

Let R_r be the product of the first r primes, with R_0 = 1. Let
g(F) = ∏ (a+2)/2 over primes of exponent a in F. A number n = R_r F
with all primes of F among the first r has τ(n) = 2^r g(F).
The key reduction in PROOF.md §§1–2 is that for an HCN n > 1, F must
itself be a strict record for g, and its exponents decrease weakly.
Moreover τ(R_s G) ≥ 2^s g(G) **even if G does not fit on R_s**.

The bound of §2 works unchanged here. At 100,000 digits the first
primorial above the cutoff still ends at a prime below 2^18.
The 3,332-bit bound and the 53,353 possible F including 1 are therefore
unchanged. exact.py computes the bound rather than hard-coding it.
For each F keep the interval from max(1, number of primes in F)
to the last r with R_r F below the cutoff.

### Comparing whole layers at once

Fix an integer shift d. Set s = r+d ≥ 0. Take the smallest frontier
member G satisfying 2^d g(G) ≥ g(F), if one exists. If R_s G < R_r F,
the candidate fails the divisor record test. This is sound even if G
has too many primes for s, by the inequality above.

Conversely, if a candidate fails, take the earliest smaller integer
with at least as many divisors. It is an HCN and is greater than 1.
It has form R_s G' with g-record G' in the frontier. For d = s−r,
the chosen G is at most G', so the comparison catches the failure.
No assumption that the competing stalk actually survives at s is needed.

At d = 0 the smallest eligible repeated part is F itself. For d > 0
define C_d(j) = p_(j+1)...p_(j+d). This product increases with j.
For the positive shift the candidate fails when

    C_d(r) G < F.

This removes a prefix. For the negative shift −d it fails when

    C_d(r−d) F > G,  r ≥ d.

This removes a suffix, possibly empty. In each formula G is the
smallest eligible repeated part **for that sign**. Use binary searches
on the common integer table C_d, clipping both ends as needed.
The bounds are strict because a competing integer must be smaller.
Once the positive-shift competitor is 1, all larger positive shifts
are more expensive. Once 2^d g(F) exceeds the largest available
score, no negative shift of that magnitude or larger remains.
No s beyond the last allowed primorial can supply a cheaper number.
Consequently these finitely many cuts recover each stalk exactly.
There is no floating point comparison of sizes or divisor counts.

### Counts and checks

* The generator returns 24,481 nonempty stalks and 5,450,100 HCN other
  than 1. It can calculate these intervals without reading any table.
* For a direct overlap test, generate.py trims the result to 96,000 digits
  and compares with the input data only after generating the intervals.
  All 24,019 stalks and 5,229,441 HCN other than 1 agree exactly.
* Below 10^961 the fresh computation enumerates 25,356 HCN including 1,
  then runs the least-common-multiple search from PROOF.md §4. Every
  successful smaller rival is rechecked by ordinary integer division.
  The result is the same 107 double records, including their h values.
* In the remaining range there are 5,424,745 HCN in 23,408 target
  stalks. As in PROOF.md §5, one fixed graft per stalk suffices.
  23,403 selected grafts raise one level and 5 raise two. Every
  lost stalk is counted by direct divisibility of repeated parts and
  interval overlap. Winning stalks are selected with masks and checked
  by integer products and remainders. Failure to find a certificate
  stops the program. The longest target interval has 1,196 nodes.
* tests.py compares against brute force at 19 strict cutoffs through
  200,000, including exact record boundaries. It also checks the
  shifted-score frontier on small inputs and tests the separate audit
  against a deliberate omission in memory.

## The open step

Finiteness would follow if sufficiently large surviving stalks always
admitted a fixed graft with enough old winners. The calculation proves
no such asymptotic statement. A useful feature of the generator is that
the two boundaries of a surviving stalk are described directly by
neighboring scores, before a list of HCN has been sorted or any h value
has been calculated.

For the Lean statements see hunlean/WholeStalk.lean in the archive.
They cover record transfer, interpolation, losses, disjoint gains and
propagation along a stalk. A human or a formal checker still needs to
connect these statements to a verified implementation of the enumeration
for a fully formal finite result. The work is based on Thomas's research,
extended with OpenAI Codex. No registry submission has been made.
