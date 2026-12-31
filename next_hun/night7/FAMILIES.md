# Night 7: count families, not champions (31 December)

The new idea for the counting step. Instead of counting HCN one by one, group them into **families**, and see
that the swap's gains come in whole families while its losses come one per family.

## 1. Families and their runs
- Write every partition-shaped number as n = (r, u): r = c_1(n) (how many primes it uses) and u = (c_2, c_3, ...),
  its **family** (how often each prime repeats beyond its first copy). Then n = p_1 ... p_r · F(u) with
  F(u) = n / rad(n), and τ(n) = 2^r · τ'(u).
- **Lemma R (proved in section 2): the HCN of one family have consecutive r.** So the HCN are a disjoint union of
  **runs** {(t, u) : a(u) ≤ t ≤ b(u)}, one per family.
- Data (`runs.py`, `comb.py`): the 5,229,690 HCN up to 96,000 digits fall into **24,019 families**, every run
  unbroken. At 4.3 million digits (`far_fam.py 1e7 901 8`): 763,001 HCN in 901 exact windows, **948 families**;
  at 43 million digits (`far_fam.py 1e8 901 8`): 1,556,686 HCN in 902 windows, **1,807 families**. Every run
  unbroken.
- Consecutive HCN never share a family: about 300 families are alive at once (the **census** A(r) = number of HCN
  whose largest prime is p_r), each adding one HCN per step of r, interleaved.

| digits | census A(r) | births per step | mean run of a family | run / census |
|---|---|---|---|---|
| 240–880 | 90 | 3.4 | 29 | 0.3 |
| 3,500–12,000 | 190 | 1.8 | 109 | 0.6 |
| 26,000–46,000 | 265 | 1.17 | 236 | 0.9 |
| 46,000–72,000 | 312 | 0.98 | 322 | 1.0 |
| 72,000–93,000 | 290 | 0.76 | 371 | 1.3 |
| 4.3 million | 848 | 0.11 (0.13 in the middle half) | ≈ 7,500 (from census / births) | ≈ 9 |
| 43 million | 1,725 | 0.09 (0.035 in the middle half; 0.047 without one burst of 46 births in 100 steps) | ≈ 19,000 (same) | ≈ 11 |

The last column is 1/births by the steady-state identity, so it is the births column restated, not separate
evidence. Far out, births are estimated as "families first seen after window 0, over all windows", from two
stretches of 900 steps each; they come in bursts (per 100 steps: 46, 5, 7, 1, 5, 2, 11, 6 at 43 million), and
fitting births ~ r^−α gives α ≈ 0.52 from 17,000 to 665,000 primes but only α ≈ 0.09 from 665,000 to 5.8
million. **Births per step decrease, but the data cannot tell "→ 0" from a small positive limit.**

## 2. Proof of Lemma R
Say w **beats** m when w < m and τ(w) ≥ τ(m); m is HCN exactly when nothing beats it. Write ω(w) for the
number of distinct primes of w.

**Exchange lemma.** Let w beat (t, u).
- (a) If ω(w) ≤ t, then for every s > t, w·M beats (s, u), where M is the product of the s − t smallest primes
  that do not divide w.
- (b) If ω(w) ≥ t, then for every r < t, w/Q beats (r, u), where Q is the product of the t − r largest primes
  of w, one copy each.

*Proof.* Write the proof for w with exponents non-increasing over 2, 3, 5, …, so its primes are p_1, …, p_σ
with σ = ω(w). (For any other w the same bounds hold: the i-th smallest prime missing from w is at most p_{σ+i},
and w's i-th largest prime is at least p_{σ−i+1}. In (b), (r, u) must exist, i.e. c_2(u) ≤ r; inside Lemma R it
does.)
- (a) M = p_{σ+1} ⋯ p_{σ+s−t} ≤ p_{t+1} ⋯ p_s because σ ≤ t, so wM < (t, u) · p_{t+1} ⋯ p_s = (s, u), and
  τ(wM) = 2^{s−t} τ(w) ≥ 2^{s−t} τ(t, u) = τ(s, u).
- (b) Q = p_{σ−t+r+1} ⋯ p_σ ≥ p_{r+1} ⋯ p_t because σ ≥ t, so w/Q < (t, u) / (p_{r+1} ⋯ p_t) = (r, u). Lowering an
  exponent a to a − 1 multiplies τ by a/(a + 1) ≥ 1/2, so τ(w/Q) ≥ τ(w) / 2^{t−r} ≥ τ(t, u) / 2^{t−r} = τ(r, u). ∎

**Lemma R.** For every family u, the t with (t, u) HCN form an interval.

*Proof.* If (r, u) and (s, u) are HCN and r < t < s, anything beating (t, u) would, by (a) or (b), beat (s, u)
or (r, u). ∎

**What it says about a family's life.** A member (t, u) before its run is beaten, and every number beating it
uses more than t primes; after its run, every number beating it uses fewer than t primes. (These are any smaller
numbers with enough divisors, not necessarily HCN; "a heavier family overtakes it" is a reading, not proved.)
Nothing about prime gaps or the budget enters.

(An earlier version split the cases differently and needed a size condition, F(u) · p_{r+2} ⋯ p_s
< p_1 ⋯ p_{r+1}; the elegance check of 31 December found this cleaner split, which needs nothing. A numerical
check up to 10^30, 193,151 families, found no broken run and no witness on the wrong side; the adversarial
review repeated it independently to 10^36.)

## 3. The swap in families (exact)
For n = (r, v) and a family u, write R(u) = [a(u), b(u)]. The one fact used: (t, u) divides (r, v) exactly when
t ≤ r and u ≤ v entry by entry (Lemma R only turns "the HCN of w below r" into a run length).
- h(n) = Σ over families u ≤ v of |R(u) ∩ [1, r]|.
- **Loss** (HCN that divide n and use P = p_r) = #{families u ≤ v alive at r}: **one HCN per family.**
- **Single-level swap**: for a level k ≥ 2 with c_{k−1}(n) > c_k(n) (for k = 2 this is r > c_2; and v_k + 1 < r, p_r used once: true for all but
  tiny n), n' = n · p_{v_k+1} / p_r is smaller than n, and
  Box_k = Σ over the **k-shell** {families w : w_k = v_k + 1, w_j ≤ v_j for j ≠ k} of |R(w) ∩ [1, r − 1]|:
  **whole runs.** h(n') − h(n) = Box_k − Loss.
- **One-family criterion**: if some family in some k-shell has at least Loss members below r, then
  n is not a HUN, however many families are lost. (The swapped n' need not be HCN: a HUN must beat every
  smaller integer in h.)
- Equivalently Box_k = Σ_{s < r} #(k-shell families alive at s): a sum over the past against a count at one
  moment.

## 4. The single-level certificate
`singles.py`, `levels_won.py` (all 19,575 h-records from 962 to 96,000 digits), `far_fam.py` (400 HCN of the
last 8 windows at 4.3 and at 43 million digits: **ordinary HCN, not records**, since h is not known there; runs are
cut at the range, so Box is a lower bound, while Loss is complete). The adversarial review recomputed h, Loss
and Box_k for 27 records straight from divisibility, without the family shortcut: all matched.

| digits | records | best single level: min Box_k/Loss | one family: min run/Loss | levels that win alone: min / median |
|---|---|---|---|---|
| 962–5,200 | 1,216 | 0.65 (needs multi-level swaps, as before) | 0.25 | |
| 5,200–22,000 | 3,887 | 4.42 | 0.50 | 1 / 4 |
| 22,000–50,000 | 5,645 | 2.83 | 0.41 | 1 / 5 |
| 50,000–96,000 | 8,827 | 13.9 | 1.01 | 2 / 4 |
| 4.3 million | 400 HCN (not records) | 262 | 2.79 | 2 / 6 |
| 43 million | 400 HCN (not records) | 230 | 1.23 (capped by the 900-step range) | 2 / 5 |

- **Every h-record from 5,200 to 96,000 digits loses to a one-level swap** (cut the top prime, add the next
  prime at one level). The winning level varies (4, 7, 2, 11, 15, 10, ...).
- From 30,000 digits on, one family alone beats the whole loss at every record (by band: 5,200–10,000 91% of
  records, 10,000–15,000 95%, 20,000–30,000 72%, every other band 100%).
- Margins jump around by band (hard stretches near 20,000–30,000 and 60,000–70,000 digits). The far rows are not
  comparable with the record rows: ordinary HCN do much better than records (400 random HCN at 60,000–70,000
  digits: min 117, against 13.9 for records). They only show that ordinary HCN far out still win easily.

## 5. Records are young
h-records are usually young members of their family: median age (r − a(v)) / run length 0.12, and 22–80% of
records have age < 20 (against 6–31% of all HCN). Only 2% are the very first member (age 0), 11% have age ≤ 5. A heavier family has just become competitive and fits over
more families. So the hard cases are young families, and their gains come from **old families that trade**:
one more prime at level k, fewer at others (examples: one more square and two fewer cubes, born 600 steps
earlier; one more 4th power and 8–18 fewer squares, born up to 2,000 steps earlier; `show_fam.py`).

## 6. Tried and rejected
- **Lifts** (send a lost family u to u + 1_T, which is always injective): only 27–36% of lost families have a
  lift that is a family started before r (`lift.py`).
- **Matching each lost family to a shell family above it** (max-flow with run capacities): fails at almost every
  record (`fam_match.py`). The gains come from trades, not from families above the lost ones.
- **Superior HCN as the old family**: the 19,934 SHCN up to 96,000 digits lie in only 320 families, and one of
  them is in a usable shell for only 38–47% of records (`anchors.py`).

## 7. What a proof needs now
Lemma R is done. The theorem below needs only (F3); (F2) is the reason to expect (F3), not a step of the proof.
- **(F2) Lifetimes beat the census**: births per step → 0, which implies that the number of distinct values of n / rad(n) over
  HCN n up to X grows more slowly than the number of primes used. Data: births per step 3.4 → 0.76 → 0.11 →
  0.09 (at 240 digits, 90,000, 4.3 million, 43 million); decreasing, but see section 1: not shown to reach 0.
- **(F3) An old family in some single-level shell**: for every large HCN n = (r, v) there is a level k and a
  family w with w_k = v_k + 1, w ≤ v elsewhere, whose run has at least Loss(n) members below r. Data: no h-record
  fails it after 25,729 digits. (The stronger form with the census A(r) in place of Loss(n) is false in the data:
  no such family at 42–47% of records below 30,000 digits, 6% at 50,000–70,000.)

**Conditional theorem** (immediate from section 3): if (F3) holds for all large HCN, there are finitely many HUN.

Compared with `REDUCTION.md`: D1 (an absolute bound on the losses, which is Nicolas's 1971 counting problem)
becomes a ratio, census over lifetime, that the data shows decreasing; D2 (many gains) becomes the existence of
one old family.

## 8. Trunk and trades (`mechanism.py`)
The **trunk** is the superior HCN (SHCN), which are HCN by definition. For each of the 18,359 h-records past
5,200 digits, compare its family v with the trunk's family T(r) at its own top prime (the last SHCN with largest
prime p_r).
- **SHCN shells.** If n is behind the trunk at a level k ≥ 3 by at least 2, every SHCN with c_k = v_k + 1 before r
  lies in its k-shell. Those SHCN fill the whole stretch between two crossings of the level-k threshold, about
  x^{1−α_k}/log x top primes (α_k = log(1 + 1/k)/log 2). That is more than any census bound, with no data about
  other HCN. **But records are almost never in this case:** 89–93% are ahead of or level with the trunk at every
  level, 0.7–3.7% are behind at some level ≥ 3, and almost none (0–0.1%) by 2 or more. Their squares are a median
  of 1 ahead (10%–90%: 0 to 3). SHCN alone give Box_k ≥ Loss for only 0.1–2.8% of records.
- **Room.** Take the benefit at the trunk's ε, and for each level k the cheapest family of the k-shell. For k ≥ 3
  the squares are reset by moving back in time; at every k the other levels are lowered to the trunk where n is
  ahead. **Every record has a level where this costs less than the record itself** (median 5 of 9–10 usable
  levels). The level that actually wins has room in 86–98% of records, and the level of the longest old family
  in 89–93%. A record would need to be "saturated" (no room at any level) to survive, and none is.
- **Winners are trades.** 86–96% of the winning families are at level ≥ 3, with a median of 4 to 7 fewer squares
  than the record. Only 4–14% differ from it at just those two levels; most also have fewer items elsewhere.
  At the middle of its run (230–505 steps back), the winning family's squares are level with the trunk
  (median 0), where the record is one ahead.

**What this leaves.** The mechanism fits the data: records are heavy young families, every one has a level with
room, and the winner is a cheaper trade family that lived earlier. What a proof still lacks is the step from
"cheaper than the record" to "is an HCN" for that trade family. That is a lower bound on the budget where the
trade lived, the same kind of statement as R1a.

**Next step (proposed 31 December):** done, section 9.

## 9. Spare budget of the trades (`spare.py`, `spare_report.py`, `far_spare.py`; 31 December)
Spare = the record's benefit Cv (against the trunk, at the trunk's ε) minus the cheapest usable single-level
trade (as in section 8's room). Benefit is Nicolas's: ε·Δlog n − Δlog d, ≥ 0 for every HCN.

| set | log10 x | spare / ε², 1% · 10% · median | trade cost / Cv, median | spare > 0 |
| --- | --- | --- | --- | --- |
| h-records 5,200–22,000 digits | 4 | 0.49 · 0.67 · 1.12 | 0.17 | 100% |
| h-records 22,000–50,000 | 5 | 0.29 · 0.72 · 1.17 | 0.18 | 100% |
| h-records 50,000–96,000 | 5 | 0.55 · 0.86 · 1.45 | 0.11 | 100% |
| all HCN 50,000–96,000 (sample) | 5 | 0.005 · 0.44 · 1.17 | | 99.1% |
| all HCN, 4.3 million digits (90 windows) | 7 | 0.030 · 0.26 · 0.75 | 0.02 | 99.4% |
| all HCN, 43 million digits (90 windows) | 8 | 0.045 · 0.27 · 0.65 | 0.04 | 99.7% |
| all HCN, 430 million digits (30 windows) | 9 | 0.026 · 0.26 · 0.54 | 0.0001 | 99.9% |

- **The spare is of order ε²**, about 1/log² x, for records and for HCN in general, at every size measured. It
  is most of the record's own benefit (median 82–89% of Cv; 1% of records keep less than 35–58%).
- **Against the proved scale:** the cheapest trade costs a median of 2% of x^−0.302 (90%: 5%), and the spare is
  0.11–0.32 of it, the share growing with x, since ε² shrinks more slowly than any power of x.
- **What a proof would need, read off the data:** "every family at the record's ε that costs at most about a
  third of the record's own benefit has been an HCN" would cover every record measured. That is a statement
  relative to the record's benefit, not an absolute lower bound like R1a; R1a (an HCN with benefit ≥ x^−0.302
  exists) does not say that cheaper families are HCN, so it does not give this step by itself.
- Caveats: costs are taken at the record's ε, not where the trade family lived (section 8 does the same);
  far out the sets are ordinary HCN, not records, with level 1 included in Cv (near 96,000 digits it is 0 by
  the choice of trunk), so the near and far rows are close but not identical measures. The 8 last windows of
  far_fam.py give 8 copies of the same 848 HCN pattern, so far_spare.py spreads its windows over all 901.

## 10. Where the trade lived (`lived.py`, 31 December)
Section 9 priced trades at the record's ε. Here the actual winner (the longest single-level family, as in
section 8) is priced where it lived: its own benefit against the trunk at each HCN of its run, at that HCN's ε.

| digits | records | cost at the record's ε / Cv, median (10%–90%) | benefit at mid-run / ε², median (1%) | / Cv, median (1%) | / fitted max 0.23·x^−0.29, median (1%) | / x^−0.302, median (99%) |
| --- | --- | --- | --- | --- | --- | --- |
| 5,200–22,000 | 3,887 | 2.07 (0.80–8.7) | 1.41 (0.61) | 1.05 (0.43) | 0.56 (0.25) | 0.15 (0.20) |
| 22,000–50,000 | 5,645 | 2.34 (0.76–7.8) | 1.30 (0.42) | 0.93 (0.36) | 0.55 (0.19) | 0.15 (0.22) |
| 50,000–96,000 | 8,827 | 1.48 (0.44–3.5) | 1.42 (0.38) | 0.79 (0.29) | 0.65 (0.17) | 0.17 (0.27) |

- **Section 9's picture is not the actual winner.** At the record's ε the winning family usually costs *more*
  than the record (median 1.5–2.3 times). The cheap trades of section 9 exist at every record, but they are not
  the families that beat it.
- **Where it lived, the winner is an ordinary HCN:** benefit about 1.3–1.4 ε², close to the record's own
  (median 0.8–1.05 of Cv), about 55–65% of the largest benefit any HCN had then. No winner is near the edge of
  the budget at its mid-run (1%: 17–25% of the fitted maximum; 99%: up to the maximum only in the last band).
- **Against the proved scale:** at mid-run the winner spends 0.15–0.17 of x^−0.302 (99%: 0.20–0.27). So the budget
  a winner needs is a fixed fraction of the scale R1a guarantees under RH. R1a gives that some HCN of each
  superior interval reaches x^−0.302; what the proof would still need is that this particular shape (one more at
  level k, fewer elsewhere) is among the HCN there, which is an allocation statement like R1b, not a size one.

## 11. Allocation test (`alloc.py`, 31 December)
Is a shape an HCN just because its benefit fits the budget? For 600 sampled h-records n = (r, v) past 5,200
digits and steps s = r − 1, r − 26, … back to r − 1000, probe three kinds of shapes at s: the **pure trade**
v + e_k (one more at level k, the rest as n), the **cheap trade** (one more at level k, the rest lowered to the
trunk where n is ahead, squares too for k ≥ 3), and a **control** of random shapes within ±1 of the trunk at
levels 2–7. For each: benefit b over B(s), the largest benefit of any HCN at s, and whether it is an HCN at s.
Checked: the probe finds the record at r and the winning family at its mid-run every time (200 of 200).

Share that are HCN, all bands together (probes in brackets):

| b / B(s) | < 0.1 | 0.1–0.2 | 0.2–0.3 | 0.3–0.4 | 0.4–0.5 | 0.5–0.6 | 0.6–0.7 | 0.7–0.8 | 0.8–0.9 | 0.9–1 | > 1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pure trade | | | 0 (13) | 0 (238) | 0 (431) | 0 (975) | 0 (1,615) | 0 (3,111) | 0 (4,380) | 0 (5,661) | 0 |
| cheap trade | 0.41 | 0.27 | 0.34 | 0.23 | 0.40 | 0.27 | 0.09 | 0.05 | 0.04 | 0.01 | 0 |
| control | 0.75 | 0.39 | 0.31 | 0.26 | 0.17 | 0.13 | 0.12 | 0.05 | 0.02 | 0.00 | 0 |

- **Benefit alone does not make an HCN.** Even in the control, a shape at half the budget is an HCN only 13–17%
  of the time; near the budget almost never. The budget is a necessary condition, far from a sufficient one.
- **The pure trade is never an HCN** (0 of 16,424 probes under the budget, every band). The record's exact
  shape plus one at level k does not occur earlier at all. The winners are other shapes: one more at level k and
  a median of **10 items fewer elsewhere** (10%–90%: 6 to 17).
- **The cheap trade does about as well as the control** at low benefit and worse near the budget (above 0.6 B:
  1–9% against 2–12%). So the trade shapes are not favoured; they are HCN at the ordinary rate for their benefit.
- **For a proof** this rules out both short routes: no "cheap enough ⇒ HCN" step (section 9's spare), and no
  bound on the budget alone (section 10). What is left is structural: show that among the HCN at s some shape
  sits in a single-level shell of n, by counting how many HCN shapes there are at s against how many shapes
  lie outside every shell. That is (F3) restated, and the next thing to test.

## 12. The lcm of the HCN so far (`lcm_check.py`, `ceiling.py`, `far_lcm.py`; 31 December)
Three outside agents (`AGENTS.md`), briefed differently, all landed on one object: **the lcm of all HCN up to
n**, the "ceiling". Agent B uses it as a competitor, agent A as a ceiling that HUN stay close to, and the
tree agent as "roofs" (stalks that almost every living stalk fits under; NF = census − Loss in section 3's terms).

**The competitor.** L_j = lcm of the first j HCN (1 left out) has h(L_j) ≥ j. So an HCN n with L_{h(n)} < n is
not a HUN. In levels the lcm is the running maximum of the level vectors, so this is one comparison of sizes,
with no shells, families or level choice.

- **Rechecked here** (`lcm_check.py`, written independently of agent B's scripts): of the 5,229,690 HCN up to
  96,000 digits, 243 are not killed this way, **the last at 5,101 digits**. The worst margin
  (log10 n − log10 L_{h(n)} = −9.6) is at 4,861 digits, which is exactly the tree agent's "roof burst with no
  HUN". Minimum margin by band: −9.6 (961–5,200 digits), −1.2 (5,100–22,000, at 5,101), +2.7 (22,000–50,000,
  at 23,039), +80 (50,000–96,000).
- **The ceiling** (`ceiling.py`). U(n) = number of primes where n is below the ceiling. Every HUN has U ≤ 6
  (mostly 2–4). The floor rises for all HCN: the last HCN with U ≤ 3 is at 876 digits, U ≤ 4 at 9,407,
  U ≤ 6 at 50,475, U ≤ 8 at 64,629. Far out the smallest U in the sample is 10 (4.3 million digits) and 9
  (43 million), against at most 6 for any HUN.
- **Far out** (`far_lcm.py`, all HCN of 901 exact windows, burn-in of 300 windows; ceiling and misses are
  counted inside the range only, so the margin is a lower bound; validated near 96,000 digits, where the local
  margin was below the exact one in 300 of 300 samples):

| digits | sample | ceiling width X, log10 | margin (lower bound), min · median | killed |
| --- | --- | --- | --- | --- |
| 4.3 million | 800 random | 100 | 269 · 463 | 100% |
| 4.3 million | 400 closest to the ceiling | 98 | 451 · 477 | 100% |
| 43 million | 800 random | 131 | 347 · 638 | 100% |
| 43 million | 400 closest to the ceiling | 128 | 632 · 633 | 100% |

  The ceiling width grows (about 38 digits near 96,000, 100 at 4.3 million, 131 at 43 million), but more slowly
  than x^0.29, and the margin grows faster than it.

**What a proof needs** (agent B's split; this replaces (F3) as the main route):
- **(A) Ceiling width:** log lcm(HCN ≤ y) − log y ≤ X(y), with X small against (B). A statement about HCN
  exponents only (how far any HCN's exponents run ahead of a later one's), the kind of thing Nicolas's bounds
  on |a_p(n) − a_p(N_ε)| control.
- **(B) Misses:** every large HCN fails to divide at least as many HCN as lie in its last X(y) log-units.
  This is a counting statement (local density of HCN), the same difficulty as the old D1, but needed only
  against the ceiling width, not against every swap.

**Sizes of (A) and (B) in the data.** (B) asks for misses M(n) ≥ K(n), the number of HCN in the last ceiling
width. Near 96,000 digits agent B found M ≥ 7,133 at h-records against about 2,400 HCN in the width (ratio about
3). Far out, for the 400 HCN closest to the ceiling: K median 11,618 and M/K ≥ 5.8 at 4.3 million digits;
K median 27,613 and M/K ≥ 6.0 at 43 million (M counted six widths back only, so a lower bound). The ratio stays
well above 1 and does not shrink.

**A route to (A).** An HCN that runs j primes ahead of the trunk at level k pays benefit about
ε·j²·log x_k / (2 x_k) (the j primes just above x_k, spaced about log x_k apart; an upper bound on primes in
short intervals, Brun–Titchmarsh, gives this unconditionally). Nicolas's Theorem 1 caps the benefit of every HCN
at C·x^−γ. So the lead, and likewise the lag, at level k is at most about √(2C·x^−γ·x_k/(ε·log x_k)) primes, and
the ceiling width at most twice the sum over levels of that times log x_k. This gives a polynomial bound on X,
about x^0.39 at level 1, far above the data (level-1 lead at most 7 primes), but it is a proof sketch, not
yet written out. What stays open is (B): a lower bound on misses, which is local counting of HCN.

**Since then** (31 December): step (A) is proved in LEMMA_A.md and sharpened in LEMMA_B.md (Lemma A′, about
x^0.28); step (B) is worked out but not proved in LEMMA_B.md (its exact count form, an exchange lemma that pins
down which recent HCN can divide n, and the data on where misses come from).

