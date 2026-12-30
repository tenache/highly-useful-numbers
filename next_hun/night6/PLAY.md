# R1 play tests (30 December, evening)
Four left-field ideas for R1 (the champions' spare budget B is big enough, R1a, and gets spent on the next
square, R1b), each with a cheap test. Real data: every HCN to 96,000 digits (`night4/data/lev96000.npy`),
19,554 SHCN steps (`play_real.py` → `steps.tsv`, summaries `play_real_report.py`). Made-up worlds: price model
(`worst_world.py`, 8 workers, ≤ 4M shapes each; results `ww_after.tsv`, `ww_3000.tsv`, `ww_6000.tsv`, `ww_12000.tsv`).

## 1. The worst world (does Theorem B's weakness bite, or is it only the proof?)
Real primes, changed near the thresholds: a ditch of m·√y (m = 1, 2, 4) or Dudek's width right after y, and/or
clumps of 8 primes at a quarter of the normal spacing near x_3, x_4 (C34) or x_3, x_4, x_5 (C345).

| digits | ditch only (m=4 / Dudek): B vs real, price/B | clumps C345 (no ditch): B vs real | clumps C345 + Dudek ditch: price/B |
|---|---|---|---|
| 1,300 | 1.42× / 1.43×, 1.19 / 1.72 | 1.04× | 3.92 |
| 3,000 | 1.00× / 1.04×, 1.32 / 1.88 | 0.64–0.72× | 2.92 |
| 6,000 | 1.11× / 1.12×, 1.10 / 1.82 | 0.84–0.90× | 2.08 |
| 12,000 | 1.04× / 1.08×, 0.98 / 1.61 | 0.56–0.61× | 2.52 |

- **A ditch at level 2 does not shrink the budget** (0.83–1.43× real): B is set elsewhere (see test 4).
- **Clumps at levels 3–5 do**: down to 0.56× at 12,000 digits. Theorem B's worst case predicts a drop of
  x^{−0.075} ≈ 0.46× at that size: same order. So the weakness looks real, not just a weakness of the proof.
- In every world with a Dudek-size ditch, price/B is 1.6–3.9: the jump falls in (real primes: price/B 0.02–0.14).
- **Verdict:** the idea "the worst world is harmless, so a better proof exists" fails at the sizes we can
  build. With RH alone R1 probably can't be proved; it needs primes better behaved than RH promises (no
  ditch wider than about p^0.487 at y, as plan3 already named, or no clumps at levels 3–5). Exponents can't be
  separated at these sizes, so this is evidence, not proof.

## 2. Follow the money (spend on any next item, levels 2–5)
- 962–5,000 digits: 37 of 1,092 steps have no champion carrying the next square; every one of those 37 has a
  champion carrying the next item at level 3, 4 or 5. **No step anywhere has nothing carried.**
- **From 5,000 digits on, every one of the 18,462 steps has a champion that already carries the next square.**
- The cheapest next item costs a median 1.8–6.3% of B (max 39% below 5,000 digits, 10% past 50,000).
- So R1b is never violated past 5,000 digits, and a swap that grafts "whatever is cheapest at levels 2–5"
  (Team A's active family) always has buyers.

## 3. The half-budget rule
- Not a fixed threshold: in the 4 teeth with any refusal (all below 5,000 digits) the switch from "nobody
  pays" to "someone pays" happens between 0.29·B and 0.45·B.
- But **no step ever refused a price below 0.29·B** (all 19,554 steps). Past 5,000 digits the price never
  exceeds 0.31·B, and it is always paid.
- Share of steps with a carrier, by price/B (962–5,000 digits): 1.00 below 0.2, 0.95 at 0.2–0.3, 0.60 at
  0.3–0.4, 0.88 at 0.40–0.45, 0.33 at 0.45–0.5, 0 above 0.5.

## 4. Copies in the cloud (is B set by the lower levels only?)
Change of B from one step to the next, by what the step changed:

| digits | top prime only (level 1): median / 99% | a lower level (≥ 2): median / 90% |
|---|---|---|
| 962–5,000 | 0.50% / 17% | 4.3% / 24% |
| 5,000–20,000 | 0.18% / 9.3% | 1.1% / 15% |
| 20,000–50,000 | 0.10% / 6.9% | 0.25% / 12% |
| 50,000–96,000 | 0.05% / 4.1% | 0.11% / 11% |

- **Yes, mostly:** adding a top prime barely moves B (half a percent at most in the median), and the effect
  shrinks with size; lower-level changes move it 10–25% at times. Rare top-prime steps still move it up to
  23–40% (not explained yet).
- With test 1: clumps at levels 3–5 move B, a ditch at level 2 doesn't. So R1a is a question about the few
  thresholds x_3, x_4, x_5 (and small primes): a finite-dimensional, Baker/four-exponentials kind of question.

## What survives
- R1b looks solid in data (tests 2, 3): never violated past 5,000 digits; "below 29% of B always paid".
- R1a is the hard core, and test 1 says it likely needs a hypothesis about primes beyond RH. Test 4 says
  which primes: those near the lower thresholds.
