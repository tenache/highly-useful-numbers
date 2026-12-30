# Lead's own ideas (written before reading Teams A and B)

## Checked and killed
- **"The superior HCN just below a record beats it."** If this were true, only superior HCN
  would need to be ruled out. It is false everywhere: 0 of 1,216 records from 962 to 5,200
  digits, and 0 of 429 between 30 and 961 digits. The previous SHCN has 2,265 to 54,085 fewer
  HCN divisors than the record. Superior HCN are almost never U-records (2 below 961 digits,
  none after).
- Side check: in the 1,524 SHCN found from the upper hull, every consecutive pair differs by one
  prime, except the last two pairs. Those sit at the 5,200-digit edge of the table, so they are
  hull artefacts, not counterexamples.

## M1. Localize, then split the levels into "analytic" and "Diophantine"
- **Locality (Nicolas 1971).** Every large HCN is its preceding SHCN times r/s, with r and s
  squarefree, and the primes involved lie in windows of relative width x^-γ around the level
  thresholds x_k. An HCN h that lies far back in parameter space has every level at most n's
  (and m's), so it divides both n and m and cancels in won − lost. Lemma to prove:
  *gain(n) depends only on the HCN whose parameter is within a factor 1 + O(x^-γ) of n's.*
  That turns the conjecture into a statement about finitely many local patterns.
- **Split.** At low levels (k ≤ k′) the windows hold many primes. With RH now proved, primes in
  windows wider than about √x_k are equidistributed, so these levels behave smoothly. At high
  levels the windows hold 0 or 1 prime, and the fixed primes 2, 3, 5 step at times set by
  t/log p mod 1: those are Diophantine.
- **Target theorem:** the level-2 part of the win (squares, an analytic level) grows like a power
  of x larger than the loss, except at times when the Diophantine part is "calm". That isolates
  the hard core into one explicit Diophantine condition. Even a conditional theorem of the form
  "RH (proved) + [an explicit simultaneous-approximation statement about log 2, log 3, log 5 and
  the level thresholds] ⇒ finiteness" would be a real step: it replaces the level-box
  conjecture, a statement about HCN, with a statement about numbers.

## M2. Small formal advance: consecutive superior HCN differ by one prime
- The statement is open on open-math-agents (mo-281938, oeis-a000705), and nothing on Palomar
  covers it. It follows from the 2026 four-exponentials lemma (PALOMAR-2026-12-19-000097),
  following the colossally abundant template (PALOMAR-2026-12-07-000056).
- It is the skeleton every local argument above stands on: one level moves per step.
- It is also a lemma our own Lean file would need.

## M3. Research to do
- A quantitative six or four exponentials result (Waldschmidt-type measures). It would bound how
  close two critical exponents log(1+1/k)/log p can come, which is the Diophantine part of M1.
- Nicolas's later papers on HCN between SHCN, and Robin 1983 (his dynamic programme). Check
  whether "which HCN divide which" was ever studied.
- OEIS: neither the count of HCN dividing the n-th HCN (2,3,3,5,6,6,7,6,8,8,…) nor HUN itself
  (A002182 ∩ A181806) has an entry. That would be a small public contribution, not a step on
  the proof.

## Ranking (mine, before the discussion)
1. M1, with first step "locality lemma + measure on data how much of the gain comes from each level".
2. M2 (cheap, certain, formal).
3. M3 research, folded into whichever wins.

## M4 (added after looking at the RH proofs, still before reading A and B)
All three Lean proofs of RH share one shape. A zero off the line forces an *excess* of primes at
some scales. A divisibility (Chebyshev-type) upper bound and an explicit lower construction then
contradict each other.
A HUN at a large size is also an excess: the HCN around n line up unusually well.
A proof by contradiction of the same shape would start from "infinitely many HUN" and get an
infinite sequence of ever more perfect alignments of the level thresholds. It would then
contradict that with an upper bound on how well floor functions floor(1/(p^ε−1)) can align
(Chebyshev/Legendre style).
This is speculative. It turns the problem around: instead of a winning swap for every record,
the excess is the hypothesis and an alignment bound is the tool.

## Thomas's guidance (30 December)
The winning idea may come from left field. Keep a "play" track in the plan: odd ideas, each with
a cheap test, alongside the main line. In the discussion, ask each team for one left-field idea
of its own.

## Infrastructure: speed (Thomas asked, 30 December)
Everything runs in Python + numpy. The inner comparisons are already compiled code; the Python
loops (records × candidate swaps, HCN generation) and numpy's temporary arrays are the overhead.
Rust and cargo are installed; there is no C compiler, numba or gmpy2.
If the chosen plan needs exact data past 5,200 digits, or far probes past 100,000 digits:
profile one run first, then port the hot kernel to Rust. That kernel is "how many of these level
vectors are dominated by c", done with early exits and bit tricks.
