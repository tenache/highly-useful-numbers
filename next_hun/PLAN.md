# Plan: look for the next highly useful number (night of 28–29 Dec 2026)

Budget: 20 cores, until 07:00 (probing stops at 05:30). The search may be heuristic.
Version 3: after the elegance check, the first validation and the adversarial review (see *Changes* at the end).

## Where to look
The exact search (`data/run1`) settles every size up to 45,798 digits: the last HUN has 961 digits.
So the next one, if it exists, has more than 45,798 digits. The prime table (`HUN_PRIMES=3000000`)
reaches 1,300,000 digits. Probes are affordable up to about 100,000 digits; one or two may go further (timings below).

## The idea
The HUN test is the level swap (`proof/level-swap.md`, Lemma 3). Take n, drop its largest prime P, and give one more copy
to the next prime on some levels k in S (level k = the primes with exponent at least k). Then

    gain(S) = Σ_{T ⊆ S, T ≠ ∅} E_T  −  L

- **E_T**: smaller HCN ahead of n by exactly one prime on the levels in T, and nowhere else.
- **L**: HCN that divide n and use P (n included).

A gain of 0 or more rules n out. On 290–5,200 digits the test with |S| ≤ 4 picks out exactly the HUN.

Both sides count one thing: **misses per level**.
- A smaller HCN is ahead of n at level k exactly when it holds q_k^k, where q_k is the next prime that would reach exponent k (exponents never rise along the primes).
- F_k(n) is the number of smaller HCN holding q_k^k.
- F_k ≥ E_{k}. A HUN needs E_{k} < L for every affordable single level, so a level whose misses come mostly from HCN ahead only there blocks it.

**One curve for every level (measured on 0–5,200 digits).** Put
c = (ε·log q_k − log(1 + 1/k)) / B, the cost of q_k^k in units of the benefit spread B of the HCN at that size.
- Measured against c, the count of smaller HCN holding q_k^k, divided by ρ·B / log q_k, follows one kernel G(c).
- It is about 0.12 at c = 0, falls to nearly 0 by c ≈ 0.4, and rises about linearly for c < 0.
- Here ρ is the number of HCN per unit of ε.

## Three parts
1. **Map** (`hunmap.py`, seconds for any size). This is the superior-HCN thresholds (`STE`/`STI` in `search.py`) smoothed by G.
   - The best HCN at a size may take pending powers early: being ahead at level k costs c_k, paid from a benefit budget β.
   - A small knapsack over the levels gives its fewest predicted misses at levels ≥ 2.
   - Quiet spots are where this falls furthest below its trend: gaps in the threshold sequence that are wide compared with B / log p.
   - Ranked list: `map_quiet_spots.txt`.
2. **Probe** (`probe.py`, minutes, one size). It lists every HCN in a zone around D and in the stretch just before it. Further back, it samples one superior-HCN step in r, weight r.
   - For each local record in the zone it reports:
     - the misses per level, with a sampling error;
     - the best gain from the exact part (certain: E only grows as more is counted);
     - the best gain with the sampled part added (an estimate).
   - Output: `results/probe_D.json` and one line in `results/probes.jsonl`.
3. **Loop** (`run.py`, `queue.txt`, `journal.md`). The runner probes the sizes in the queue on 20 cores. When the queue is empty, it falls back on the map's list, so the night is never lost. Between rounds I write the journal and rewrite the queue.

## Each round (the corrections)
For the round's probes, write in the journal:
1. **Compare:** measured F_k per level against the map.
2. **Ask:** two or three new questions the results raise.
3. **For each question:** does the data answer it?
   - **Yes:** use it (change the map, the ranking or the probe) and say how.
   - **No:** queue the probes that would answer it.

Fixed rules:
- **R1, refit.** If the measured F_k are off by more than 2× (beyond the sampling error), refit the one kernel G (and β) on all probes so far, then re-rank. A single level that stays off becomes a question, not a separate curve.
- **R2, controls.** One probe in four goes to a size the map didn't pick. If after 3 rounds the map's picks are not closer than the controls (median best gain), stop trusting the ranking and sweep evenly.
- **R3, confirm.** Decisions use only the certain test: a record is ruled out when its exact-part gain is ≥ 0. On the 1,483 records of 300–5,200 digits that test never closed a HUN. With a 5% exact part it left 11 non-HUN open; with 15%, 2; with 30%, none. A record left open is probed again with a 30% exact part. The runner queues this itself (`confirm.txt`), ahead of everything else. The sampled estimate is used only to say how far from a HUN. It missed 2 of the 12 HUN there, so it never decides.
- **R4, time.** Each round holds about 4 probes (about 90–120 minutes). The swap test runs only on records and near-records, at most 400 per probe. Each probe has a timeout. No new probe starts after 05:30.

## Questions so far
- **Q1. Does the map reproduce the known dips?** Partly. The first two versions failed:
  - summing over primes counted an HCN once per prime it is ahead on;
  - the superior HCN is not the best HCN.

  Version 3 (budget 0.5, levels ≥ 2) has a detrended correlation of 0.53 with the measured misses, both on 0–5,200 digits (exact) and on 5,200–45,798 (lower bounds). It's good enough to rank, not to trust, hence R2.
- **Q2. Does the probe reproduce the exact values?** Yes for the certain test, and roughly for the estimate.
  - At 4,860.6 digits it gives gain 28, as the full table does.
  - Simulated on all 1,483 records of 300–5,200 digits: the certain test is right every time (see R3).
  - The estimate is low by a median of 34, and its error band of ±2 sd covers 95%.
  - Earlier figures corrected: the exact gains at 270.3, 927, 930 and 933 digits are −44, −37, −23 and −17.
- **Q3.** Beyond 45,798 digits, does the best gain at the quiet spots come closer to 0 than elsewhere, and does it shrink, hold, or grow with size?
- **Q4.** Which levels hold the closest misses back: the small primes or the square front?

## Costs (one core per step)
| Size (digits) | Seconds per step | Steps per 1,000 digits |
| --- | --- | --- |
| 20,000 | 4.5 | 216 |
| 50,000 | 11 | 198 |
| 100,000 | 45 | 187 |
| 200,000 | 110 | about 180 |

A probe with an exact part of 5% and 1 step in 25 sampled back to 60% takes about 8 minutes at 50,000 digits and about 40 minutes at 100,000.
The map's deepest quiet stretch, around 260,000–295,000 digits, would take about 2 hours with a 1% exact part. It gets a probe only if the map earns it in rounds 1–2.

## What counts as a find
A HUN candidate is an HCN record in the zone (h_est above every earlier HCN in the stretch listed exactly) whose exact-part gain is still below 0 after the 30% re-probe of R3.
A candidate at 45,500 digits (inside the exactly searched range) would be a false alarm by construction, and would show the probe is wrong.
It is reported as a candidate, with what was and wasn't checked. An exact check would need the exact search run up to that size.

## Morning
Three documents in `next_hun/report/`: `for_llm.md`, `for_everyone.md`, `for_mathematicians.md`.
Whatever the outcome, they include the map, the measured gains, and what the next search should collect.

## Changes in version 2
**From the elegance check (all three ideas adopted):**
1. The map and the probe now share the quantity the find rule uses: misses per level and the swap gain. Slack is kept only as a cross-check below 45,798 digits.
2. The probe reports a certain gain from the exact part next to the sampled estimate, so most numbers are ruled out for certain.
3. The map is the threshold list smoothed by one kernel. R1 refits that kernel, not one curve per prime. "Validation first" and Q1–Q2 were merged.

**From validation:**
- The map sums over levels, not primes, and lets the best HCN run ahead on a budget.
- The probe considers only levels up to one above the top. With 48 levels, the empty ones had crowded out the square level, and `study/window_test.py` has the same flaw.
- The probe counts n itself in L.

## Changes in version 3 (adversarial review, 21:05)
- **Blocker, fixed:** the levels were stored as 16-bit numbers, which overflows above about 168,000 digits. They are now 32-bit, with a check.
- **One step was counted twice** where the sampled part met the exact part. The two are now disjoint.
- **The runner:**
  - it waits for work instead of exiting;
  - a longer fallback list includes one random control in four;
  - each probe has a timeout that kills the whole process tree;
  - it runs detached from this session;
  - it queues the R3 confirmations itself.
- **Error bars:** the variance is now computed per sampled step, and the gain has its own sd. Decisions moved to the certain test after simulating the probe on every exact record (R3).
- **Records:** the running maximum starts in a stretch before the zone, so the first zone HCN is no longer a record by default. The find rule requires record status.
- **R1:** the probe now outputs the overlapping per-level counts (`ahead_at_level`), the same quantity the map predicts.
- **Morning report:**
  - compare gains per record, or gain/L, not minimum gain against size (bigger zones give lower minimums);
  - zones cover only about 8% of the range, so "no candidate" is not "no HUN";
  - the map's correlation is in-sample below 5,200 digits.
- **Probe output:** the file name holds the options, so a re-probe doesn't overwrite.
