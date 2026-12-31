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
| 4.3 million | 848 | 0.11 | ≈ 7,500 (from census / births) | ≈ 9 |
| 43 million | 1,725 | 0.09 (half of them in one burst of 100 steps) | ≈ 19,000 (same) | ≈ 11 |

Runs outgrow the census: families live longer and longer compared with how many are alive at once.

## 2. Proof of Lemma R
**Lemma R.** Let u be a family and r < s with (r, u) and (s, u) both HCN, and suppose
F(u) · p_{r+2} ⋯ p_s < p_1 ⋯ p_{r+1}. Then (t, u) is HCN for every r ≤ t ≤ s.
(The size condition holds when log F(u), about x^0.585 for HCN, plus the run's own length times log x stays
below about x. Checked on the whole run of all 24,019 families to 96,000 digits: it holds for 23,992; the 27
exceptions start among the first 11 primes, and their runs were checked directly.)

*Proof.* Suppose (t, u) is not HCN, r < t < s, and put i = t − r, j = s − r. Take w < (t, u) with
τ(w) ≥ τ(t, u) = 2^i τ(r, u); sorting its exponents, we may take w partition-shaped, w = (σ, y). Its primes of
exponent exactly 1 are p_{y_2+1}, …, p_σ.
1. *w has at least i exponent-1 primes ≥ p_{r+1}.* Let Q be the product of the i largest. They are distinct
   and ≥ p_{r+1}, so Q ≥ p_{r+1} ⋯ p_{r+i}. Then w/Q < (t, u)/(p_{r+1} ⋯ p_t) = (r, u) and
   τ(w/Q) = τ(w)/2^i ≥ τ(r, u). So (r, u) is not HCN: contradiction.
2. *Fewer than i, and y_2 ≤ r.* Then σ < t. Multiply w by the next j − i primes M = p_{σ+1} ⋯ p_{σ+j−i}, none
   of which divides w: τ(wM) = 2^{j−i} τ(w) ≥ 2^j τ(r, u) = τ(s, u), and since σ < t each factor is smaller than
   the matching one of p_{t+1} ⋯ p_s, so wM < (t, u) · p_{t+1} ⋯ p_s = (s, u). So (s, u) is not HCN:
   contradiction.
3. *Fewer than i, and y_2 > r.* Then p_1, …, p_{r+1} all divide w at least twice, so
   (p_1 ⋯ p_{r+1})² ≤ w < (t, u) = p_1 ⋯ p_t · F(u), against the size condition. ∎

The same exchange (divide by top primes, or multiply by new ones) is the only tool used; nothing about prime
gaps or the budget enters.

*Elegance check (31 December, waiting for Thomas to pick):* split instead on how many primes w uses, σ ≤ t or
σ ≥ t. If σ ≤ t, multiply by the next s − t primes (as in 2); if σ ≥ t, remove one copy of each of w's top t − r
primes, whatever their exponents (lowering a to a − 1 keeps at least half the divisors). Case 3 and the size
condition disappear, so Lemma R holds for every family. A one-sided form also gives the mechanism: before its
run a member is beaten only by numbers using more primes, after it only by numbers using fewer.

## 3. The swap in families (exact)
For n = (r, v) and a family u, write R(u) = [a(u), b(u)]. The one fact used: (t, u) divides (r, v) exactly when
t ≤ r and u ≤ v entry by entry (Lemma R only turns "the HCN of w below r" into a run length).
- h(n) = Σ over families u ≤ v of |R(u) ∩ [1, r]|.
- **Loss** (HCN that divide n and use P = p_r) = #{families u ≤ v alive at r}: **one HCN per family.**
- **Single-level swap**: for a level k ≥ 2 with v_{k−1} > v_k (and v_k + 1 < r, p_r used once: true for all but
  tiny n), n' = n · p_{v_k+1} / p_r is smaller than n, and
  Box_k = Σ over the **k-shell** {families w : w_k = v_k + 1, w_j ≤ v_j for j ≠ k} of |R(w) ∩ [1, r − 1]|:
  **whole runs.** h(n') − h(n) = Box_k − Loss.
- **One-family criterion**: if some family in some k-shell has at least Loss members below r, then
  n is not a HUN. Since runs outgrow the census, one old family is enough, however many families are lost.
- Equivalently Box_k = Σ_{s < r} #(k-shell families alive at s): a sum over the past against a count at one
  moment.

## 4. The single-level certificate
`singles.py`, `levels_won.py` (all 19,575 h-records from 962 to 96,000 digits), `far_fam.py` (400 HCN of the
last 8 windows at 4.3 and at 43 million digits; runs there are cut at the range, so Box is a lower bound).

| digits | records | best single level: min Box_k/Loss | one family: min run/Loss | levels that win alone: min / median |
|---|---|---|---|---|
| 962–5,200 | 1,216 | 0.65 (needs multi-level swaps, as before) | 0.25 | |
| 5,200–22,000 | 3,887 | 4.42 | 0.50 | 1 / 4 |
| 22,000–50,000 | 5,645 | 2.83 | 0.41 | 1 / 5 |
| 50,000–96,000 | 8,827 | 13.9 | 1.01 | 2 / 4 |
| 4.3 million | 400 HCN | 262 | 2.79 | 2 / 6 |
| 43 million | 400 HCN | 230 | 1.23 | 2 / 5 |

- **Every h-record from 5,200 to 96,000 digits is beaten by a one-level swap** (cut the top prime, add the next
  prime at one level). The winning level varies (4, 7, 2, 11, 15, 10, ...).
- From 30,000 digits on, one family alone beats the whole loss at every record (by band: 5,200–10,000 91% of
  records, 10,000–15,000 95%, 20,000–30,000 72%, every other band 100%).
- Margins jump around by band (hard stretches near 20,000–30,000 and 60,000–70,000 digits) but the far point is
  far ahead: 262 at 4.3 million digits, 230 at 43 million.

## 5. Records are births
h-records are usually the first HCN of a new family: median age (r − a(v)) / run length 0.12, and 22–80% of
records have age < 20 (against 6–31% of all HCN). A heavier family has just become competitive and fits over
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
Lemma R is done. The rest splits in two, and neither needs counting HCN one by one:
- **(F2) Lifetimes beat the census**: births per step → 0, i.e. the number of distinct values of n / rad(n) over
  HCN n up to X grows more slowly than the number of primes used. Data: births per step 3.4 → 0.76 → 0.11 →
  0.09 (at 240 digits, 90,000, 4.3 million, 43 million; bursty far out).
- **(F3) An old family in some single-level shell**: for every large HCN n = (r, v) there is a level k and a
  family w with w_k = v_k + 1, w ≤ v elsewhere, whose run has at least A(r) members below r.

**Conditional theorem** (immediate from section 3): if (F3) holds for all large HCN, even with Loss(n) in place
of A(r), there are finitely many HUN.

Compared with `REDUCTION.md`: D1 (an absolute bound on the losses, which is Nicolas's 1971 counting problem)
becomes a ratio, census over lifetime, that the data says goes to 0; D2 (many gains) becomes the existence of
one old family.
