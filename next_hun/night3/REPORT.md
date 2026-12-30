# Night of 30 December 2026: report

(Draft written at 02:30. It is updated as results come in; the last update time is at the bottom.)

## 1. Planning round: done
The merged plan is in `C:\nat\highly-useful-numbers\next_hun\PLAN3.md`. The teams' full proposals are in `C:\nat\highly-useful-numbers\next_hun\plan3\`.

Main results:
- **Freezing lemma (Team A, sketch proof).** For almost all large records, the small primes 2, 3, 5 and 7 stop contributing. Today's evidence rides on them, so a proof must use squares, cubes and fourth powers of the next primes in line.
- **Inheritance (Team B, elementary proof).** A swap that rules out a record keeps ruling out the following records until one level goes up. This held on every pure step checked: 1,177 to 5,200 digits and 670 from 5,200 to 9,000. So a highly useful number can only be born at a "reset".
- **Together: one open statement (C3).** When a large record squares a new prime, the next square must already be "overdue". Everything else is proved or nearly proved.
- **C3 seems to be about prime gaps.** It depends on whether primes lie in a narrow window just past the squaring threshold (x^0.585). That window's width is at, or beyond, what RH guarantees. So finiteness may need upper bounds on prime gaps. This is where Thomas's bounded-gaps link turns out to matter, in the large-gap direction.

## 2. Rust: done
`C:\nat\highly-useful-numbers\rust\` holds `hun.exe` with four commands: `hcount`, `squares`, `gen` and `probe`.

| Task | Python | Rust | Check |
|---|---|---|---|
| Count the HCN dividing each of the 194,763 HCN | many minutes | 3 s | identical |
| Swap check on 1,216 records | (hours) | 14 s | identical, plus one Python bug found (a record matched to its neighbour by rounded digits; it changes no conclusion) |
| Generate every HCN to 5,200 digits | hours | 3 s | identical on all 194,763 |

## 3. Data (Rust probes, every HCN in a zone, exact within its window)
| Digits | HCN in zone | Full family fails | Active (levels 2–4 only) fails | Narrow fails |
|---|---|---|---|---|
| 4,800 | 4,007 | 0 | 507 (12.7%) | 0 |
| 10,000 | 13,381 | 0 | 1,053 (7.9%) | 0 |
| 20,000 | 2,721 | 0 | 167 (6.1%) | 10 |
| 50,000 | 1,187 | 0 | 19 (1.6%) | 4 |

Team B: every record from 5,200 to 9,000 digits is ruled out (min gain 726).

The night queue (30k to 200k digits) writes to `C:\nat\highly-useful-numbers\next_hun\night3\`, with its log in `queue.log`.

## 4. Round 3
**Team A** (`C:\nat\highly-useful-numbers\next_hun\plan3\teamA_round3.md`):
- **Proposition G (conditional).** RH (now proved) + R1 + R2 + R3 ⇒ C3 ⇒ highly useful numbers are finite.
  - R1, the genuine open part: highly composite numbers do stray from the superior ones by at least a certain amount.
  - R2 and R3: the record lags behind, and the loss stays small. The data supports both.
- **RH is enough exactly when γ < 0.29.** γ is the exponent in "largest benefit ≈ x^−γ". Nicolas expects 0.227; we measure 0.24–0.29, which is borderline. Above 0.29, a bound on prime gaps stronger than RH would be needed.
- **Correction.** The levels a proof must use are 1–5, not 1–4.
- **The freezing lemma**: full proof written.

**Team A, round 4:**
- **γ measured far out: 0.229 ± 0.014** (42 sizes up to 260,000 digits). That is Nicolas's predicted value, below the 0.29 that RH needs.
- **Proved under RH (up to a constant):** every superior interval has an HCN that strays by at least x^−0.302. That just misses 0.2925.
  - So the proof needs prime gaps ≤ p^0.487 near x^0.585. That is slightly stronger than RH gives, and well within Cramér's conjecture.
  - **So Thomas's bounded-gaps link does matter: the proof needs a bound on prime gaps just past RH.**
- **The remaining open piece (R1b):** the straying is actually spent on squares. The data supports it at every size.

**Team B, round 3:**
- **Exact data to 22,002 digits** (1,064,888 HCN). **All 5,104 records from 962 to 22,001 digits are ruled out by swaps touching at most 3 levels.** 4,425 of them follow from the inheritance theorem with no computation.
- **The gap does not predict where swaps fail in practice** (88 resets, p = 0.93). Gaps matter for the proof, not for what happens at these sizes.
- **Lemma D:** a swap can only win HCN that lead n at one of its levels. That is why levels 2–4 alone sometimes fail; R1 is what provides the lead asymptotically.
- **Proofs written:** Theorems A and B, Lemmas T and D, with Lean sketches. Open: one counting step. Measured on every step, its margin grows with size.

**Rust fixes in the night:**
- `gen` now writes as many level columns as needed. Team B hit the 23-column limit at about 20,000 digits.
- Levels are now 32-bit (the prime count overflowed 16 bits past about 168,000 digits).
- The front reuses its buffers: 16 threads went from about 1.3 cores of real use to about 4 times the 2-thread speed. I stopped the slow 100,000-digit job; the second queue covers that size.

Last update: 03:15
