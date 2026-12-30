# Where the counting step leads: everything comes back to Nicolas's budget (30 December, evening)

Thomas's sources read first (`research/2026-12-30-recent-advances.md` has the earlier ones):
- PALOMAR-2026-12-15-000034 (Odasso, "An ideal arithmetic spectrometer for the Riemann zeta function"): recovers
  Möbius values and the zeta zeros from covariances of sum mu(d)(m mod d)/d. Nothing about gaps or HCN. Not useful.
- primenumberchecker.com "primes in short intervals": the article body did not load (only the title, "The
  Guth–Maynard breakthrough").
- The five papers filed today in `C:\nat\personal\30_Resources\papers\hcn\`:
  - Baker–Harman–Pintz 2001: the unconditional p^0.525, already in use.
  - Turnage-Butterbaugh 2026: a survey of Guth–Maynard (zero density; primes in almost all intervals of length
    x^(2/15+eps)). With RH proved, it adds only almost-all statements.
  - Richards 1980: Selberg's RH result, that almost all [x, x + x^eps] hold the expected number of primes, and the
    sharpness of that method.
  - Kumchev–Liu 2007 (sums of a prime and a prime square): not relevant.
  - Carella 2022 (arXiv math.GM note): not a reliable source.
  - Verdict: none closes a step. Almost-all results don't help, since every prime gets squared, so every gap is
    met at some level-2 reset.

## 1. D1 ("few losses") at the strength we need is Nicolas's 1971 counting conjecture
Rereading Nicolas 1971 (`papers/hcn/nicolas_1971_repartition_hcn.pdf`, Theorem 3 and section 5):
- In a window [N_i, N_{i+1}] between consecutive SHCN, every HCN A is N_i with each level moved a little:
  ben(A) = sum over moved primes p at level k of |eps log p − log(1+1/k)| <= B_i.
- d(A)/d(N) = 2^e2 3^e3 5^e5 7^e7 ..., and distinct HCN have distinct d. Since the ratio lies in (1, 2], the odd
  part (e3, e5, ...) fixes e2.
- Level k moves the exponent of 3 if 3 divides k(k+1), and so on. The new directions come from levels with k+1
  prime (k = 2, 4, 6, 10, ...). Moving level k by j primes costs about theta_k log 2 · j^2 / (2 x^theta_k), so
  |j| <~ x^((theta_k − gamma)/2) when B ~ x^-gamma.
- Nicolas's conjecture (1971, sec. 5): log Q(X)/log log X → 1 + (log(3/2) + log(5/4))/(4 log 2) = 1.2267, i.e. about
  x^0.227 HCN per window. Our 5,229,690 HCN to 96,000 digits give 1.257.
- **Heuristic exponent:** HCN per window ~ x^(sum over k+1 prime of (theta_k − gamma)/2), which is 0.265 at
  gamma = 0.20. Nicolas's own version, with levels 2 and 4 only, gives 0.277. Measured: max |Loss| ~ x^0.26
  (962–96,000 digits); HCN per window 306 at 96,000 digits, 599 at 1M, 813 at 1.5M, 819 at 2M digits (~x^0.32).
- What is proved is far weaker:
  - Nicolas's Theorem 3 bounds the window count by x^c, with c = ½·sum over k <= k' of theta_k.
  - k' is fixed by his Theorem 1's gamma, which comes from Feldman's linear-forms bound and is tiny, so c is large.
- **So D1 is an upper bound on the budget B** (B <= C x^-gamma' with gamma' near 0.2), plus Brun–Titchmarsh for
  primes near the thresholds. R1a is the mirror image: a lower bound on B. Both are Diophantine questions about
  log 2, log 3, log 5, log 7 (Nicolas's section 5 says the same), on top of prime gaps.

### Lemma W, checked (`window_bound.py`, `window_dp.py`)
- Every one of 5.2 million HCN lies in its window's level box (levels moved by at most J_k, the largest move whose
  exact cost is <= B). That holds in all 19,554 windows from 962 to 96,000 digits.
- Bounding by the product of exponent ranges overshoots 400–10,000 times: 22–24 levels can move, most of them
  top levels (small primes) toggling by one.
- **The joint form is tight to a factor of about 7.** #HCN in a window <= #distinct odd parts reachable by moves
  of total cost <= B. Exact DP over levels on 49 sample windows: the bound holds in all 49, 4–11 times the true
  count (median 6.6). The gap is the share of reachable divisor ratios that are not records.
- HCN with the same top prime spread over a median of 6 windows (at most 9). So |Loss(n)| <= 9 windows' worth.

## 2. The tight cases of `DIRECT.md` come from the narrow families
- `DIRECT.md` used the best of the narrow, squares and active families; `cert_ex_962_96000.tsv` has no full-family
  value. Its tightest record, 69,889.9 digits (1129 just squared, next square 1151 after the gap of 22), is won by
  (2, 5, 1151), gain 710. The squares family, (1151) alone, fails there (−254).
- **With the full family, the margins are huge** (night 4's zones, all HCN in each zone, not only records):

| Zone (digits) | HCN | max Loss | min Box/Loss | 0.1% quantile | median |
|---|---|---|---|---|---|
| 100,000–101,800 | 103,442 | 233 | 90 | 120 | 5,733 |
| 150,000–152,200 | 239,158 | 437 | 202 | 314 | 10,285 |
| 250,000–252,800 | 224,996 | 259 | 423 | 530 | 6,665 |
| 400,000–403,500 | 302,673 | 320 | 342 | 462 | 5,538 |
| 1,000,000 (back 150) | 191 | 174 | 31 | | 220 |
| 1,500,000 (back 150) | 252 | 502 | 9.9 | | 158 |
| 2,000,000 (back 150) | 248 | 542 | 7.8 | | 166 |

  (The 1–2M sweeps look back only 150 windows, so their Box is a lower bound.)
- Why the narrow families are tight: Box(n,S) needs c_k(d) <= c_k(n) at every level outside S. At the top levels
  (small primes: 2, 3, 5, ...), n's exponents are a fixed pattern, and earlier champions often sit one above it.
  Putting those cheap small primes into S frees the caps, which is what the full family does.

## 3. What is left, in one place
| Piece | Needs | Status |
|---|---|---|
| Prime side of C3 | gaps near the squaring point | done at every size (Dudek + tables + data) |
| R1a (jumper clears the ditch) | B >= c x^-gamma, gamma < 0.2925 | proved 0.302 under RH; measured 0.14–0.17 at 4·10^6–4·10^10 digits (`FAR.md`) |
| R1b (champions buy the next square) | carriers exist once the price < B | every step past 5,000 digits; ~48% of each window's HCN to 4·10^10 digits |
| D1 (few losses) | B <= C x^-gamma', gamma' ~ 0.2 (then Lemma W) | open; provable today: gamma' = 0.0975 (Nicolas 1971 Thm 1 with RH and mu(log3/log2) <= 3); that method's ceiling is 0.195 (`research/2026-12-30-hcn-count-literature.md`) |
| D2 (many gains) | Box(n,S) >= U for some admissible S | min Box/Loss >= 90 at 100k–400k digits (full family) |

**One sentence:** the finiteness of HUNs now rests on Nicolas's budget B being of size x^-0.2 from both sides,
B ~ x^-gamma with gamma in a window around 0.2 (upper side for D1, lower side for R1a). That is a Diophantine
statement about log 2, log 3, log 5, log 7. RH, now proved, covers the primes. A proof of D2 also has to show that
the levels' resets do not all line up, which may be where the small-prime levels (the full family) come in.

## 4. Next (proposed)
*Done 30 December, night: `research/2026-12-30-hcn-count-literature.md`.*
1. **Literature on Nicolas's 1971 conjecture.** Has the HCN-counting exponent (proved bounds vs 1.2267) moved since
   1971? Any progress on it is progress on D1. Search terms: "number of highly composite numbers", "Q(x)
   highly composite", "Nicolas 1971 conjecture", "linear forms log 2 log 3 log 5 simultaneous approximation".
2. **D2 far out: done at x = 10^7 (4.3·10^6 digits), see `FAR.md`.** In 901 exact windows (763,001 HCN), 400 sampled
   HCN of the last 8 windows were tested. The squares swap alone fails for 1.8% of them. q_2 plus admissible small
   primes (product < P) never fails: Box − Loss >= 6,060 and Box/Loss >= 163. Next: other sizes (10^8, 10^9), and
   h-records instead of all HCN.
3. **A conditional theorem.** "If c1 x^-gamma1 <= B <= c2 x^-gamma2 with gamma1 < 0.2925 and gamma2 large enough,
   then HUNs are finite." This still needs a D2 argument (a lower bound on Box at level-2 resets) that uses only
   the budget and the carrier structure.
