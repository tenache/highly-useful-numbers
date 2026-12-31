# Two outside angles (31 December)

Two fresh agents, briefed differently, looked for a new angle. Their scripts were in the session scratchpad
(not kept). Numbers below are theirs; the counts in A were checked against `double_records.tsv` (they match).

## A: told "we suspect infinitely many", no access to this repo
- Recomputed HUN on its own (all HCN to 10^300, exact all-integer h-records): **69 below 10^100, 95 below
  10^300**, the same as this project's list. Points to OEIS A181806 / A181807 for the all-integer h-records.
- **Bursts as "fat-head ladders":** inside a burst every HUN has the same head (exponents of the small primes,
  above the SHCN pattern) and each new HUN adds the next prime: heads (10,6,4,3,2,2) at 52–73 digits,
  (12,7,4,3,2,2) at 98–101, (13,8,5,4,3,3) at 224–226, (14,8,5,4,3,3) at 237–298.
- **Ceiling view:** c_p(x) = largest exponent of p among HCN up to x. A HUN is an HCN below the ceiling at the
  fewest primes (3–5 against 4–6 for typical HCN). A burst ends when a new HCN raises the ceiling at a head prime.
- For infinitude it would need a ladder lemma (plausible from Ramanujan's inequalities) and a restart lemma
  (infinitely often a head at the ceiling at every head prime at once: extreme values of exponent deviations).
- Belief 55/45 infinite. Proposed test: the below-ceiling count for HUN against typical HCN on the data to
  100,000 digits; a margin that does not shrink favours infinite, one that goes to 0 favours finite.

## B: told "finitely many", given this folder, asked for a route without level swaps
- **lcm competitor:** L_j = lcm of the first j HCN has h(L_j) ≥ j, so n is not a HUN if L_{h(n)} < n.
  (★) every large HCN has h(n) ≤ J(n) = max{j : L_j < n} ⇒ finitely many HUN.
- Data: (★) holds for **every HCN** from 5,101 to 96,000 digits (5,034,729 HCN); its margin is smallest at
  h-records, thinnest in the same hard stretches as the swap (G/X = 1.11 at 22–30k, 3.18 at 60–70k digits).
- Proof would split into (A) an upper bound on the tube width X(y) = log lcm(HCN ≤ y) − log y (exponents
  only; data X ~ x^0.29), and (B) a lower bound on how many HCN an HCN misses in the last X log-units.
- Proposed test: the tube width on the far windows (4.3 and 43 million digits), which needs levels only.
