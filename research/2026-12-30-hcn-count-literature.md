# Counting highly composite numbers: what's known, and what 2026 changes (30 December, night)

Why this search: D1 ("few losses") needs an upper bound on Nicolas's budget, B <= C x^-gamma' with gamma'
near 0.2 (`next_hun/night6/REDUCTION.md`). That is the same question as Nicolas's 1971 problem on Q(X), the
number of HCN up to X. Searched: Palomar (44 queries), GitHub (repos and the formal-conjecture collections),
arXiv, erdosproblems.com, OEIS, Nicolas's and Flammenkamp's home pages. Papers saved locally (not in git) in
`reference/papers/`.

## In short

- **Nobody has published on the HCN count since Nicolas 1988.** No paper, repo or registry entry improves it.
  Writing Q(X) = (log X)^c(X):
  - c1 = limsup c(X) <= 1.71 (Nicolas 1988, with Rhin's 1987 irrationality measure);
  - c2 = liminf c(X) lies in [1.1368, 1.44]; Flammenkamp's page notes that Baker–Harman–Pintz raises the
    lower end to 1.1436;
  - conjecture: c(X) -> log 30 / log 16 = 1.2267.
- **Both inputs of Nicolas's upper bound improved in 2026, and nobody has plugged them in:**
  - prime gaps: RH is proved in Lean, so primes lie in every [x, x + x^(1/2+eps)] (tau = 1/2; it was 0.547);
  - irrationality of theta = log(3/2)/log 2: exponent mu <= 3, i.e. |v theta − u| >> v^(−2−eps)
    (kappa = 2; it was 7.616). Two independent 2026 preprints, both with Lean sources: Jha (log23-measure)
    and Chudnovsky (arXiv 2610.28079, for any ratio of logs of rationals). Both are ineffective, which is
    enough for limsup exponents. A fully explicit Lean bound with kappa = 6 sits in the Erdős 381 repo.
- **Plugged into Nicolas's own formula** (below), they give **c1 <= 1.447** (was 1.71) and **c2 >= 1.1511**
  (was 1.1368). For our budget: **B <= C x^-0.0975** is provable today (it was x^-0.0307).
- **For D1 that isn't enough, and Nicolas's method can't get there.** Its ceiling is gamma = theta/3 = 0.195,
  even with the best possible irrationality exponent (mu = 2) and primes in intervals of length x^(1/3).
  D1 wants about 0.2. So D1 needs a new idea, for example swaps that use more levels than 1 and 2.

## The formula, and the check that I read it right

Nicolas, "Nombres hautement composés", Acta Arith. 49 (1988) 395–412, Theorem 1(i) and section 5:
- Every HCN M has benefit ben M = O(x^-gamma), with gamma = theta (1 − tau)/(kappa + 1), theta = 0.585
  (Theorem 1 of the 1971 paper). Here tau is such that [x, x + x^tau] always holds about x^tau/log x primes,
  and |v theta − u| >> v^-kappa.
- The swap behind it uses H primes near x^theta, which have to fit in a window of length x^(theta tau). That
  forces tau >= kappa/(2 kappa + 1), so the best possible gamma is theta/(2 kappa + 1).
  (This is not stated as a theorem, but it follows from the line "Choisissons H ... H < x_2^tau" in the
  1971 proof.)
- Proposition 1: the number of possible d(M) in [d(N), 2d(N)) with ben M <= x^-rho is at most
  x^(g(rho) + o(1)), where g(rho) = ½ · sum over primes p >= 3 of (log(p/(p−1))/log 2 − rho)_+. This is our
  "range product" over the divisor-ratio lattice (`window_bound.py`).
- There are O(log X / log log X) SHCN up to X, so c1 <= 1 + g(gamma).

| Inputs | gamma | c1 at most |
| --- | --- | --- |
| Rhin kappa = 14, tau = 0.55 (Nicolas's own check: he gets gamma = 0.0175, g <= 0.82) | 0.0175 | 1.819 |
| Rhin kappa = 7.616, Mozzochi tau = 0.5474 (Nicolas's 1.71) | 0.0307 | 1.710 |
| kappa = 6 (Erdős 381 Lean repo) + RH | 0.0418 | 1.646 |
| **kappa = 2 (mu <= 3, Jha / Chudnovsky 2026) + RH** | **0.0975** | **1.447** |
| kappa = 1 (mu = 2, not proved) + RH | 0.146 | 1.345 |
| kappa = 1 + primes in x^(1/3) intervals (the method's ceiling) | 0.195 | 1.272 |

The first two rows reproduce Nicolas's published numbers exactly, so the formula is read correctly. Lower
end: c2 >= 1 + (1 − tau) log(15/8)/(3 log 2), which is 1.1511 at tau = 1/2.

I haven't rechecked the rest of his proof line by line for the new inputs. The bound needs only the
existence of kappa (effectivity doesn't matter for a limsup) and Hoheisel's lemma at tau.

## The conditional proof of the conjecture

Nicolas (1988, Ramanujan Revisited, §V) says the conjecture follows from two hypotheses, citing T. H. Tran
(1976):
- primes in [x, x + x^tau] for **every** tau > 0;
- |u log 5 + v log 3 + w log 2| >= B(eta) ((|u|+1)(|v|+1))^(−1−eta).

The second hypothesis is still open:
- Chudnovsky, arXiv 2611.30820 (23 November 2026, verified in Lean), proves the best possible exponent for
  |h0 + h1 log a1 + ... + hn log an| >= C H^(−n−eps).
- For forms without h0 it gives exponent n, while Tran needs the stronger product form. For our two-log
  case it gives kappa = 2 again, not 1.

So the conjecture stays out of reach. It's beyond RH on the prime side, and beyond 2026's results on the
Diophantine side.

Reading of the conjecture's value in our terms: 1.2267 − 1 = 0.2267 is the fixed point g(rho) = rho. That
is, a window holds about x^0.227 HCN, and its budget is about x^-0.227, with only the factors 3 (level 2)
and 5 (level 4) varying.

## Code and data (this year's work has mostly been in code and registries)

| What | Where | Use for us |
| --- | --- | --- |
| Flammenkamp's new benefit-based C program (November 2025 – January 2026). All HCN below the millionth SHCN in 7 CPU hours. A list of 100,181,452 HCN. HCN counts per SHCN window to the 4.2-millionth SHCN. **Max ben/eps² for each of the first 4,198,891 SHCN** (binary file) | https://wwwhomes.uni-bielefeld.de/achim/HCN/ (`hcn_bene.c`, `max_x2b_upper_bound`, `HCN_100181452_expo_short.xz`) | An independent, exhaustive budget series, overlapping the low end (x = 10^7 to 10^8) of our far sweep (`FAR.md`). Same method as our `far_window.py`, which turns out to be Robin's 1983 algorithm (guess B, compute, restart). |
| Erdős 381 in Lean: Erdős's lower bound c = (1 − tau0)/24, Nicolas's upper bound with C = k' + 4 log 3 + 3, and an explicit kappa = 6 measure for log_2(3/2) | PALOMAR-2026-12-21-000089, https://github.com/TWildberger/jsp-000315-erdos381 | Base for a Lean proof of c1 <= 1.447 (needs Proposition 1 with the sharp g). |
| mu(log 3/log 2) <= 3, Lean sources (916 modules), not refereed | https://github.com/rohitkrjha/log23-measure (Zenodo 10.5281/zenodo.23256301) | Input kappa = 2. |
| Ratios of logs of rationals: exponent <= 3; linear forms in logs of rationals: best possible exponent n. Lean supplements in arXiv's ancillary files | arXiv 2610.28079, arXiv 2611.30820 (Chudnovsky) | Same kappa = 2; the n-log version is the tool for swaps using more levels. |
| mu(log r) = 2 for every rational r | arXiv 2610.10192 (Liu, Jiang, Zhang) | Background; the base case of the above. |
| erdosproblems.com #381 | https://www.erdosproblems.com/381 | Marked "no" (Nicolas 1971); no comments, no formal statement. |
| DeepMind formal-conjectures, open-math-agents | GitHub | Nothing on counting HCN. |
| New HCN repos without a README (looked at, not examined further) | john-main-acc/highly-composite-sweeper (28 December), harurunrunrun/infinite-highly-composite-numbers | — |

## Related, not useful now

- Superabundant numbers: count >= (log X)^(1+5/48−eps) (Erdős–Nicolas 1975); upper bound open
  (Nicolas 2005, "Some open questions", Ramanujan J. 9).
- Nicolas 2005: for f-champions where log f(p²)/log f(p) is a Liouville number, even Q_f(X) = O((log X)^c)
  is unknown. So the Diophantine input is essential, not an artefact of the method.
- Øverlier, arXiv 2305.14350 (2023 thesis): only finitely many n with n and d(n) both HCN (OEIS A189394),
  proved with Bertrand's postulate. A "finitely many HCN with an extra property" result, like ours.
- LetianCheng-Math/highly-abundant-numbers (December 2026): sigma-champions, largest prime ~ log n, via an
  exchange argument.
- Teo, arXiv 2508.06764 (Ramanujan J. 2026), k-HCN; Akatsuka, arXiv 2411.19259, RH equivalences;
  Shevelev, arXiv 1605.08884, a heuristic for Erdős's constant.

## What this suggests

1. **A short, new, correct result:** "c1 <= 1.447 and c2 >= 1.1511", from Nicolas 1988 plus RH plus
   mu <= 3. Worth checking carefully, and maybe proving in Lean on top of the Erdős 381 repo.
2. **For D1, swaps with more levels.** Nicolas's swap uses only levels 1 and 2. Adding level 4 (factor 5/4)
   brings in a second direction. Chudnovsky's n-log bound controls the joint approximation, and the window
   constraint changes. Worth working out whether the ceiling then passes 0.2.
3. **Cross-check our budget against Flammenkamp's file.** Done: 13 of 13 windows agree, and the budget
   behaves like (log x)^-2 with a slow extra decline (`next_hun/night6/FAR.md`, last section).

## Papers I couldn't access

- T. H. Tran, "Nombres hautement composés de Ramanujan généralisés", C. R. Acad. Sci. Paris Sér. A–B 282
  (1976), no. 17, A939–A942. The conditional proof of the conjecture. Not online (Comptes rendus of 1976
  aren't on Gallica or Numdam).
- N. I. Feldman, "Improved estimate for a linear form of the logarithms of algebraic numbers", Mat. Sb.
  75 (1968). Superseded.
- C. J. Mozzochi, "On the difference between consecutive primes", J. Number Theory 24 (1986). Superseded
  by Baker–Harman–Pintz and RH.
- Flammenkamp's working paper on the distribution of HCN (PostScript, 2012). Downloaded to
  `reference/papers/`, but this laptop has no PostScript reader (Ghostscript isn't installed).
- Not fetched, but open access: Bouchelaghem–He–Li–Wu, J. Korean Math. Soc. 61 (2024) 293–307
  (https://jkms.kms.or.kr/journal/view.html?uid=2943); Erdős–Nicolas 1975 (Numdam).
- Since found by Thomas (in the inbox, 30 December): G. Rhin, "Approximants de Padé et mesures effectives
  d'irrationalité" (1987). Superseded by the 2026 bounds.
