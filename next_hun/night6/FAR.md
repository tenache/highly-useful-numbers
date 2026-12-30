# Exact champion windows up to 4·10^10 digits (30 December, evening; `far_window.py`, `far_run.py`, `far_report.py`)

## The tool
`far_window.window(eps, k_step)` lists every HCN in one SHCN window exactly, from the primes near the level
thresholds x_k = (1+1/k)^(1/eps) and nothing else:
- The benefit is separable over levels: ben = sum_k cost_k(j_k), with cost_k the exact sum of
  |eps log p − log(1+1/k)| over the primes moved at level k.
- A DP over levels keeps the cheapest shape for every reachable divisor ratio (its odd part, the partial power
  of 2, and the last move where the partition constraint c_k >= c_{k+1} can bind). Level 1 then fixes the power of 2.
- The HCN are the records among these candidates. This is exact once B exceeds every champion's benefit, which the
  code checks (it doubles B otherwise).
- Levels the prime 2 can still enter are included. Leaving them out was the first bug, caught by the validation.

**Validation:**
- 72 of 72 windows between 962 and 96,000 digits match `night4/data/lev96000.npy`, in HCN count and B.
- At 2,000,000 digits it is within 3 HCN of night 4's sweep (820 against 819–822), with the same B to 2·10^-7.
- Time: under 1 s per window to 10^9 (largest prime x), 14–20 s at 10^10, 50–120 s at 10^11 (4 million DP
  states, 3.5–4.7 GB peak under `guard.ps1`).

## Sweep: one window at each of 41 sizes, x = 10^7 to 10^11 (4.3·10^6 to 4.3·10^10 digits), plus 7 repeats
`far_run.tsv`; fits by `far_report.py`.

| Quantity | Result |
|---|---|
| Budget B (largest benefit) | 0.031 x^-0.142 (10^7–10^9), 0.028 x^-0.145 (10^9–10^11), 0.052 x^-0.171 (all). B = 6.7·10^-4 at 10^11 |
| HCN per window | 28.7 x^0.212 (10^7–10^9), 34.8 x^0.199 (10^9–10^11); 4,957 at 10^11 |
| Price of the next square / B | at most 0.015 (a ditch needs > 1) |
| Window HCN carrying the next square | 40% to 56%, median 48% |
| Dudek's worst-case ditch cost / B | max 1.54, median 1.22 (10^7–10^8); max 1.23 (10^8–10^9); **max 0.91 (10^9–10^10); max 0.66 (10^10–10^11)** |

**What this says:**
- **R1a.** The budget shrinks like x^-0.14 to x^-0.17 over four decades, far from the limit x^-0.2925.
  - This corrects "measured 0.20–0.22". That was a fit from 962 digits to 2 million; the local slopes are
    0.11–0.17.
  - It is also below Nicolas's predicted 0.227. A slower-shrinking budget only helps R1a.
- **R1b.** In every window about half the champions already carry the next square, and its price is under 1.5% of
  the budget. The jumper clears the ditch with room to spare.
- **C3, prime side.** From x = 10^9 on, even the worst gap RH allows (Dudek) costs less than the measured budget.
  Below that, the verified gap tables cover it. If B keeps shrinking like x^-0.17, the ratio keeps falling like
  x^-0.12.
- **D1.** HCN per window grow like x^0.19–0.21, close to Nicolas's conjectured 0.227, and slower than the
  0.32 seen between 96,000 digits and 2 million.
- None of this is a proof: the windows are single samples at each size, and what has to be proved is the behaviour
  at every size.

## D2 far out (`far_box.py`, `far_box_1e7.txt`, `far_box_1e7.npy`)
- Every HCN in 901 consecutive exact windows from x = 10^7 (4.3·10^6 digits): 763,001 distinct HCN. All critical
  values in the range are included, so the windows tile it exactly.
- For 400 HCN sampled from the last 8 windows:
  - Loss(n) = HCN d with c_1(d) = c_1(n) and c(d) <= c(n): median 44, max 322.
  - Box(n,S), lower bound, counting only HCN inside the run.
- **Squares swap alone** (S = {2}, m = n·q_2/P): Box < Loss for 1.8% of them (min −98). This is the caps problem:
  earlier champions often sit one above n at a small-prime level.
- **q_2 plus small primes** (next items < 50 at the top levels, partition respected, q_2 · product < P, a median of
  4 small-prime levels): **no failure. Box − Loss >= 6,060 and Box/Loss >= 163.**
- Caveats: one size; all HCN rather than h-records only (records are a subset); Box is a lower bound.

## Cross-check against Flammenkamp's budget file (30 December, night)

Flammenkamp publishes an upper bound of max benefit/eps² for each of the first 4,198,891 SHCN windows (one
byte each, in steps of 3.5/256 = 0.0137; `reference/flammenkamp/max_x2b_upper_bound`, local only).
`flam_check.py` maps our level-1 windows (prime p, eps = log 2/log p) to his window index and compares.
- **All 13 of our windows in his range (x = 10^7 to 6.3·10^7) agree:** our exact B/eps² sits below his
  bound by less than one byte step every time (for example 1.7133 against 1.7227, 1.4756 against 1.4766).
  This is an independent check of `far_window.py`.
- **The budget behaves like eps² = (log 2/log x)², with a slow extra decline.** Median B/eps²:

| x | Flammenkamp (all windows, upper bound) | ours (sampled windows, exact) |
| --- | --- | --- |
| 10^2–10^5 | 2.2–2.4 | |
| 10^6–10^7 | 2.0 | |
| 10^7–8·10^7 | 1.75–1.79 | 1.71 (10^7) |
| 10^8 / 10^9 / 10^10 / 10^11 | | 1.57 / 1.27 / 1.12 / 0.98 |

  So the "x^-0.14 to x^-0.17" fits are mostly the (log x)^-2 factor: B/eps² itself only halves between 10^7
  and 10^11 (about x^-0.06). Theory (Nicolas, Theorem 1) forces B/eps² to fall eventually like a power of x,
  but at every size anyone has computed it falls slowly.
- **Consequence for D1:** a route through "B <= C x^-0.2" would need B/eps² to fall like x^-0.2·(log x)²,
  far faster than observed. D1 should be attacked by counting losses directly. For R1a this is good news:
  the budget is much larger than the danger line.
