# Recent advances that bear on the finiteness of highly useful numbers

Survey of 30 December 2026. The target is the one `sorry` left in
`proof/lean/HunLevelSwap_v2_compiled.lean`, the uniform level-box conjecture: every HCN record
past 10^961 has a level swap that wins at least as many HCN divisors as it loses.

Sources searched: the Palomar registry (search API, 32 queries), GitHub (code, repos, issues),
arXiv, OEIS and the web. Not read in full: Nicolas 2022 and the RH proof itself.

## What changed this year (facts we relied on as open)

- **Riemann hypothesis: proved in Lean.** Levent Alpöge released the proof on 2026-11-20
  (about 17.4 million lines). The Lean FRO and the Mathlib Initiative certified it on 21 November.
  It proves Mathlib's own `RiemannHypothesis`, so every RH-conditional Lean result composes with it.
- **Four exponentials conjecture: proved.** OpenAI released Lean proofs of Schanuel's conjecture
  and the four exponentials theorems on 2026-12-12 (`openai/math`).
  Consequence for us: the ratio of two consecutive superior highly composite numbers is always a
  **single prime**. Two critical exponents log(1+1/k)/log p and log(1+1/l)/log q can never
  coincide. Before this, it was known only that the ratio is a prime or a product of two primes.
- **ERH for Dedekind zeta functions: proved** (OpenAI). Palomar already has consequences, such as
  Artin's conjecture.

## 1. Code to use directly

| What | Where | Use for us |
| --- | --- | --- |
| Erdős 381: Erdős's 1944 prime swap (consecutive HCN ratio ≤ 1 + (log n)^-c), Nicolas's 1971 bound Q(x) ≤ (log x)^C, Hoheisel short-interval primes, Littlewood zero-free region | PALOMAR-2026-12-21-000089, https://github.com/TWildberger/jsp-000315-erdos381 | We already took Ramanujan's shape theorem from it. The swap and the counting bounds are the right tools for "loss stays small" (few HCN since P entered) and a first lower bound on the win. |
| p^x and q^x both rational ⇒ x integer (from OpenAI's four exponentials) | PALOMAR-2026-12-19-000097, https://github.com/evnsnclr/alaoglu-erdos-palomar | The key step for "SHCN ratios are prime". |
| Colossally abundant analogue: ratios prime or two primes, at most four maximizers | PALOMAR-2026-12-07-000056, https://github.com/ChironTheCentaur/rh-lab-ca-maximizers | Template for the same proof with d(n) in place of σ(n). |
| RH ⇒ ψ(x) = x + O(x^(1/2+δ)), primes in (x, x + x^(1/2+ε)] | PALOMAR-2026-11-26-000056, https://github.com/Flaman55/RHShortIntervals | Now unconditional, combined with the RH proof (https://github.com/leanprover-community/riemann-hypothesis). |
| Cramér 1936 under RH: p(n+1) − p(n) = O(√p log p) | PALOMAR-2026-12-10-000052 | Bounds the gap between consecutive candidates at each level. |
| Matveev's lower bound for linear forms in logarithms | PALOMAR-2026-12-24-000059 | Only if near-ties can be written as integer linear forms in logs (see 3). |
| "All but finitely many HCN lie in A367708", proved with Ramanujan's exchange method | https://github.com/lefttosolve2/open-math-agents (`proofs/oeis-a367708.lean`) | Same shape as our theorem ("all but finitely many HCN are not HNN"). Worth reading for how they handle the finitely many exceptions. |
| First 779,674 HCN; HCN counts between consecutive SHCN | Flammenkamp, https://wwwhomes.uni-bielefeld.de/achim/HCN/ ; OEIS A113069 | An independent check of `study/hcn_table.npz`. |

## 2. Direct ideas

1. **One level moves per SHCN step.** With the ratios prime, consecutive superior HCNs differ in
   exactly one level. The calm moments can then be indexed by SHCN steps. Between two SHCN the HCN
   are Nicolas's "interpolations" (A113069 counts them). So the conjecture can be checked SHCN
   interval by SHCN interval, and a proof can try induction over SHCN steps.
2. **RH bounds how long a calm stretch lasts.** The win dips right after the next prime in line q
   (near P^0.585) gets squared. It recovers when enough HCN with q² pile up. With RH proved, primes
   near every level's threshold are spaced at most about √q log q apart. That turns "the win
   recovers" into a counting statement with explicit error terms.
3. **Nicolas 2022, "Highly composite numbers and the Riemann hypothesis"** (Ramanujan J. 57,
   507–550, https://doi.org/10.1007/s11139-021-00392-0). Its RH-conditional statements about HCN
   are now theorems. It is the most likely source of exact asymptotics for the exponents of HCN.
   Not read yet: the first thing to read.
4. **Mantovanelli, arXiv 2608.17045** (https://arxiv.org/abs/2608.17045). It studies paths of
   unit exponent changes between consecutive HCN, which are close cousins of our swaps.
   - Theorem 4.2: the exponent box of two consecutive HCN contains no integer strictly between them.
   - It classifies the cases with one or two deletions.
   - Census to 10^70, code `verify_transitions.py`, data at https://doi.org/10.5281/zenodo.25075124.

### Nicolas 2022, read on 30 December

The PDF is in `C:\nat\personal\30_Resources\papers\hcn\`.
- **Main result (Theorem 1.1).** Ramanujan's RH-conditional formula for the largest log d(n) below n,
  made explicit: an upper bound with explicit constants for every n > 183,783,600. Part (ii) shows
  this bound is equivalent to RH. Now that RH is proved, it holds unconditionally.
- **Remark 3.4 is now settled.** Nicolas leaves open whether two distinct primes can share a
  critical exponent log(1+1/k)/log q. That is why his whole paper carries "extraordinary" ε
  (four maximizers instead of two). The four exponentials theorem rules them out: the 2026
  Palomar lemma is exactly this statement. So every SHCN step multiplies by one prime.
- **Lemma 3.20** (RH, now unconditional). Given log N, it places the thresholds of levels 2 and 3
  (the next prime to be squared, and the next to be cubed) near (log N)^0.585 and (log N)^0.415,
  within errors of about the square root. This is the tool for direct idea 2.
- **Benefit (Section 3.5)** and Siano's algorithm for the HCN between two SHCN: `search.py`
  already uses this ("benefit").
- **Data point.** The closest near-tie of two critical exponents that Nicolas found below
  2·10^8 is a difference of 1.65·10^-13, between log(3/2)/log 62129 and log 2/log 156383467.
  That is a cube threshold and a new top prime arriving almost together. This is the
  calm-moment mechanism, at sizes of about 7·10^7 digits.
- **Not useful for us:** Sections 2 and 4. They are explicit analytic estimates for the size of
  d(n), not for which HCN divide which.

### Mantovanelli 2026 (arXiv 2608.17045v2), read on 30 December

The PDF is `C:\nat\personal\30_Resources\papers\hcn\mantovanelli_2026_transitions.pdf`.
- **Question.** For consecutive HCN H < H′, walk from H to H′ one unit exponent change at a
  time, never going above H′. How high can the smallest d(z) along the walk be kept? That
  bottleneck is the "capacity". The paper doesn't count HCN divisors and never mentions HNN.
- **Same picture as ours.** His "layers" (p, j), the j-th unit of p's exponent, are our levels
  read prime by prime. Proposition 7.2 is Ramanujan's threshold description in that language.
- **Two techniques worth trying on the conjecture:**
  - **Box reflection (Proposition 4.1, Theorem 4.2).** For z in the exponent box of H and H′,
    the reflection z* = HH′/z is also in the box, and d(z)·d(z*) ≥ d(H)·d(H′) (concavity of
    e+1). With the record property this shows that no number in the box lies strictly between
    H and H′. A pairing of this kind could match lost HCN with won ones.
  - **Compensated deletion matching (Theorem 6.8).** When one prime leaves the support, every
    other required deletion can be matched injectively to an insertion at a level no higher.
    That is the shape our proof needs: an injection from lost to won.
- **Data and code.** A census of the 888 transitions up to 10^70 (ours goes much further), with
  `verify_transitions.py` and Zenodo data. Peter Master's Lean certificates are said to be at
  https://github.com/pmaster/open-math-agents (not checked).

### Nicolas 1971, Erdős 1944, Ramanujan 1915, read on 30 December

The PDFs are in `C:\nat\personal\30_Resources\papers\hcn\`.

**Nicolas 1971, "Répartition des nombres hautement composés de Ramanujan"** (Canad. J. Math. 23,
116–130, https://doi.org/10.4153/CJM-1971-012-6). The most useful paper of the five.
- **Every large HCN is a small edit of a superior one.** Let A be a large HCN and N = N_ε the
  SHCN just before it. Then A = N·r/s with r and s squarefree (Proposition 5).
  - A prime's exponent in A differs from its exponent in N by at most 1.
  - It can differ only if the prime lies within O(x_k·x^-γ·log x) of a level threshold
    x_k = x^(log(1+1/k)/log 2) (Proposition 6, Theorem 1).
  - So between two SHCN, the HCN are sign patterns on thin windows around each level's
    threshold. Above a fixed level k′ each window holds at most one prime.
- **The divisor counts near N live on a 3-dimensional lattice.** Levels 1, 2 and 4 give
  independent factors 2, 3/2 and 5/4. Levels 3 and 5 are rationally dependent on them
  (log(4/3) = log 2 − log(3/2), log(6/5) = log(3/2) − log(5/4)).
- **Theorem 1 (benefit of every HCN ≤ C·x^-γ).** Proved with Feldman's bound for linear forms in
  log 2 and log 3. A Lean proof would use Matveev from Palomar.
- **Counting.** Theorem 3: the number of HCN between consecutive SHCN is O((log N)^c). Theorem 4:
  Q(X) = O((log X)^(1+c)). Theorem 5 improves Erdős's lower bound. The Erdős 381 Lean repo
  formalizes these bounds.
- **Conjecture (Section 5).** log Q(X)/log log X tends to a constant fixed by log(3/2)/log 2
  and log(5/4)/log 2. Our HCN tables (to 45,799 digits) can test it.
- **For our conjecture.** Loss and win are both counts of HCN inside one or two SHCN intervals.
  In Nicolas's coordinates they become counts of sign patterns in the threshold windows. That is
  a cleaner setting in which to state, and maybe prove, "win ≥ loss".

**Erdős 1944, "On highly composite numbers"** (J. London Math. Soc. 19, 130–133). The original
prime swap: trade s primes just below the squaring threshold (exponent 2 → 1) for t new primes
just above p, or the reverse. The pair s/t comes from Dirichlet's approximation, so that both the
size and d nearly balance; Ingham's prime gaps control the size. One of the two moves gives
d ≥ d(n). So the next HCN lies below n(1 + (log n)^-c). Our level swap is a cousin with a
different target (HCN divisors instead of d). Formalized in the Erdős 381 Lean repo.

**Ramanujan 1915, "Highly composite numbers"** (Proc. London Math. Soc. 14, 347–409; the
published part only, not the 1997 annotated sections). Nothing beyond Nicolas for us.
- §29: d(N) of an HCN factors as 2^a₂·3^a₃·5^a₅⋯, with the indices tending to infinity.
- §45: an HCN between consecutive SHCN S < S′ has d(S) < d(N) < d(S′) ≤ 2·d(S).

### The RH proofs themselves (Rubinstein's expositions), looked at on 30 December

There are three independent Lean proofs, not one:
- **Alpöge–Claude** (20 November, about 17M lines). Explained for ζ in Rubinstein's
  265-page guide: https://github.com/mrubinst/alpoge-claude-rh-explained (`zeta-paper_v2.pdf`).
- **The shortened proof** of RH and GRH for Dirichlet L-functions, by Luke Sernau, colleagues at
  Anthropic and Claude (25 November, https://github.com/lsernau/grh-lean). Rubinstein's
  61-page outline in 15 steps is `rh-outline.pdf` in the same repo.
- **OpenAI's ERH** for Dedekind zeta functions (12 December, 145 pages + Lean,
  https://github.com/openai/math). Rubinstein's check and reading guide:
  https://math.uwaterloo.ca/~mrubinst/openai_erh/

**Common architecture: Chebyshev's method, made strong enough.**
1. A zero with real part β > 1/2 forces an *excess* of primes in a union of intervals at some
   scales, of order X^(β−1).
2. An upper bound comes from divisibility. Alpöge uses CM elliptic curves and residue classes
   mod 18480. OpenAI uses Fermat's congruence through Dwork's series, plus a tensor version of
   Chebyshev's inequality (Strassen's spectral theory of tensors).
3. An explicit construction gives a lower bound that contradicts it.

**For us.**
- *Direct:* only RH as a black box (primes in short intervals, Cramér-type gaps). The guides
  give no new estimates for primes near x^θ and nothing on approximating logarithms.
- *Indirect:* the same proof shape may fit our problem.
  - A HUN at a large size means an unusual *excess*: the HCN around n line up so that n is
    divisible by more of them than any smaller number.
  - The RH proofs turn an excess into a contradiction: an upper bound from divisibility
    (Chebyshev-style, with floor functions of exponents), against an explicit lower construction.
  - Our SHCN exponents floor(1/(p^ε−1)) are Chebyshev/Legendre-type floor functions, like
    lcm(1..x) = ∏ p^⌊log x/log p⌋.
  - This is speculative, but it is a different shape of proof from "find a winning swap for every
    record". It would use the excess as the hypothesis, not the swap as the tool.

## 3. Indirect ideas

- **Two kinds of near-coincidence, two tools.**
  - **When levels switch.** A calm moment needs two critical exponents to nearly tie:
    log 2 · log q₂ ≈ log(3/2) · log q₁. That is a product of logarithms, a four-exponentials
    question. Exact ties are now ruled out. A quantitative bound on how close they can get
    would help, but none was found.
  - **How divisor counts balance in a swap.** Trading squares for new primes multiplies d by
    (3/2)^u / 2^v. That *is* a linear form in logarithms. Nicolas 1971 bounds it with Feldman's
    improvement of Baker, so Matveev's theorem (in Lean on Palomar) is directly relevant here.
    *Corrected after reading Nicolas 1971: the first version of this note said Baker did not apply.*
- **Finite-exception proofs are now routine on agent platforms.** The OEIS-conjecture proofs on
  open-math-agents ("all but finitely many HCN …") use Ramanujan's bounds plus a finite check.
  That is the same pattern as ours, with the conjecture in the middle.
- **The RH proof's organization.** The proof went from 17 million lines to a condensed community
  version (https://github.com/leanprover-community/riemann-hypothesis). It has a handbook written
  as mathematics (https://github.com/tamnd/riemann-handbook) and a route map
  (https://github.com/abc0922001/riemann-rev). That's a model if our proof grows.

## A contribution within reach

"The ratio of two consecutive superior highly composite numbers is a prime" is listed as **open**
on open-math-agents (`statements/mo-281938.lean`, from MathOverflow question 281938, and
`oeis-a000705`), with no proof there, and nothing on Palomar covers it. It now follows from:
- PALOMAR-2026-12-19-000097 (rational prime powers);
- the critical-exponent description of SHCN, following the colossally abundant template in
  PALOMAR-2026-12-07-000056.

It is a short, self-contained proof, and it is also the first lemma of idea 2.1.

## Read and set aside
- **Eberhard, "Ratios of consecutive values of the divisor function"** (J. Number Theory 281
  (2026) 426–428). d(n+1)/d(n) takes every positive rational value infinitely often, proved with
  the GPY sieve. It is about neighbouring integers (n and n+1), not about divisibility among
  highly composite numbers. No use for us.

- **Bounded gaps between primes** (MathWorld, updated 29 December 2026,
  https://mathworld.wolfram.com/BoundedGapsBetweenPrimes.html). Infinitely many prime gaps are at
  most 156 (Liu 2026, author-reported). The twin prime conjecture is still open. Wrong direction
  for us: we need every threshold window to contain primes (an upper bound on all gaps, which RH
  gives), not that small gaps occur sometimes.
  - *Checked on data, 30 December.* Across the 1,216 records from 962 to 5,200 digits, gain/loss
    is uncorrelated with the gap after P (r = −0.01) and with the gap at the squaring threshold
    (r = −0.03), both measured in units of log p. The 12 tightest records have ordinary gaps
    (0.2 to 3.1 log P after P; 1.1 and 1.75 log q at the threshold).
  - Small gaps after P, if anything, help: P is the largest prime for a shorter stretch, so
    fewer HCN use it, and the loss is smaller.
  - Where cluster theorems (Maynard-type) would matter: proving that tight moments *recur
    forever*, which is the opposite direction from finiteness.

## Not found

- Nobody else working on highly nested numbers (A181806) or on their intersection with HCN.
  The only public data is Greathouse's 153-term b-file; GitHub code and issue searches turned up
  nothing else.
- No quantitative four exponentials bound.

## Thomas's four picks (30 December, afternoon), read against what we now need
Two open steps: **C3** (resets) needs an *upper bound on prime gaps* near the squaring threshold q ≈ P^0.585;
the **counting step** (night 5) survives any single gap and breaks only under a global rearrangement, so it
looks like it needs *average* regularity of primes.
- **PALOMAR-2026-11-01-000028 v3, Dudek 2015 under RH** (https://github.com/sthubbar/goldbach-lean,
  `entries/dudek2014`). Theorem 2: for every real x ≥ 2 there is a prime in [x − (4/π)√x·log x, x].
  Theorem 1: [x, x + c√x·log x] holds more than √x primes. Theorem 3: (1 + ε)√x·log x for large x.
  Each assumes Mathlib's `RiemannHypothesis` (now proved: Alpöge) **and one cited input, `HSWN70`**, a zero-count
  bound from Hasanalizade–Shen–Wong (arXiv 2107.06506, Cor. 1.2), not proved in Lean; no registry entry proves it.
  **Use:** an explicit constant valid from x = 2 is what makes C3 / Proposition G effective, so its threshold can
  be joined to the computer certificate (to 95,900 digits). The Cramér entry (PALOMAR-2026-12-10-000052) has
  only O(·), which can't be joined to a finite check. At q ≈ P^0.585 the bound gives a gap ≤ about P^0.29·log P:
  the 0.29 of "γ < θ/2".
- **PALOMAR-2026-10-28-000002 v3, Goldbach numbers in short intervals under RH** (same repo; a later version
  2.19 log² x is PALOMAR-2026-12-14-000058). Goldbach itself plays no part in HCN (no sums of primes). It is an
  upper bound on gaps between Goldbach numbers. Reusable: its Lean toolbox (explicit formula for ψ under RH,
  sums over zeros, ψ → θ), which Dudek's entry is built on.
- **PALOMAR-2026-12-24-000136 v1, Erdős–Hall, very close divisors** (https://github.com/GurdjieffTrader/lean-aportes).
  A density statement about typical integers; HCN are a density-zero set, so the theorem says nothing about
  them. Reusable lemmas: explicit Mertens bounds for Σ 1/p, a Bonferroni sieve, Turán's inequality. Low value now.
- **PALOMAR-2026-12-25-000002 v1, few multiples of many primes (Erdős 1143)** (same repo). Reusable:
  `FewMultiples.card_primesIn`, a count of primes in (αN, βN] from the prime number theorem: the kind of count
  needed for "how many primes lie between two level thresholds". Low to medium.
- **Found while checking: Erdős 233 under RH** (inside PALOMAR-2026-12-10-000052, sorry-free): Σ_{n<N} g_n² ≪
  N log³ N, a mean-square bound on prime gaps. That is an *average* statement, the kind the counting step
  seems to need. Caveat for all of these: the counting step's windows are about 30·log p long, far shorter than
  √p·log p, so none applies at that scale as stated.
