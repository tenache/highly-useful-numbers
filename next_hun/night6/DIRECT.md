# The counting step dissolves (30 December, night; `direct_route.py` → `direct_route.tsv`)
Team B's counting step (|E(n')| ≤ |A_S(n)| + |F(n)| at every pure step) is only needed to *inherit* the lead
Δ_S = |Box(n,S)| − |Loss(n)| step by step. Measured directly, the lead is never close:

- 18,607 h-records, 962–96,000 digits. Box(n,S) = best gain (narrow, squares or active family, from
  `night4/cert_ex_962_96000.tsv`; the full family only does better) + |Loss(n)| (from the HCN list).
  U = the largest |Loss| among the 100 nearest records.
- **From 5,200 digits on, Box ≥ 3.5·U at every record** (min 3.53 at 69,889.9 digits). Median Box/Loss 197 at
  pure steps, 121 at level-2 resets. Below 5,200 digits Box < U at 0.4% of records (the full family covers them).
- Pure steps (22k–96k, `night4/estep_*`): lead ≥ 766 while |Loss| ≤ 313 and |E| ≤ 36.
- **The tightest records are exactly the level-2 resets**: at 69,889.9 digits (0 records after level 2 changed)
  Box 991 against Loss 281; Box then grows by about 9 per record (that is |A_S|) while Loss stays near 270.
- Growth, 5,200–96,000 digits: max |Loss| ~ x^0.26 (the number of HCN per window, Nicolas's exponent);
  median Box ~ x^0.77; minimum Box ~ x^0.37 (noisy). Worst Box/U per band: 3.9, 9.1, 29.9, 11.7, 3.7, 114,
  13.3, 3.3 (no clear trend: the worst cases sit at resets).

## New proof structure (replaces the counting step)
At every record n past 10^961:
- **(D1) few losses:** |Loss(n)| ≤ U(x), the HCN with top prime P that divide n. An *upper* bound: a count of
  shapes in a thin price band; the tools are upper bounds for primes in short intervals (Brun–Titchmarsh,
  unconditional). Likely provable.
- **(D2) many gains:** some admissible S has |Box(n,S)| ≥ U(x). Box only grows between changes of the S-levels
  (Theorems A and B), so D2 only has to hold right after resets: it is C3/R1 made quantitative ("at least U
  champions already carry next items", not "at least one").
- D1 + D2 ⇒ Δ_S(n) ≥ 0 ⇒ n is not a HUN. No per-step counting, no inheritance.
- So the two open pieces (counting step, R1) merge into one: **D2 at level-2 resets.**
