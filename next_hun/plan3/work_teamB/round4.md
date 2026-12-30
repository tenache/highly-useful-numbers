# Round 4, Team B: adversarial check of Team A's round 3–4, and R1b on the exact data

*2026-12-30, about 03:45. Exact data: 1,064,888 HCN to 22,002 digits. Scripts are in this folder: `gamma22k.py`,
`gammafit.py`, `r1b.py`. The hcount2 port note is in `hcount2_note.md`.*

## Verdicts
| Item | Verdict | One line |
|---|---|---|
| (a) γ fit 0.229 ± 0.014 | **holds with fix** | The data are exactly right (731 of 731 steps match). The SE is about 0.019. Log factors leave the asymptotic γ unidentified (±0.1). The robust claim is that every quantile's apparent exponent over 10³–2.6·10⁵ digits is 0.21–0.25, below θ/2 |
| (b) R1a under RH, B_i ≥ x^−0.302 | **holds with fixes, but not for every interval** | The algebra and exponents check. (I2) needs RH's prime *density* in short intervals, not just existence. The unconditional 0.3099 needs BHP's right-order lower bound. The factor 3^{−Z_i}(1+Z_i)^{−2} is real: Z_i = 4–7 at every interval measured, and nothing bounds it at every interval |
| (c) Lemma F | **holds with small fixes** | One citation is wrong: "four exponentials theorem" is a conjecture, and the claim isn't used. (b) needs Brun–Titchmarsh. The open check, T1 at every ε in I(N), closes in two lines |

## (a) The γ fit

**Data check.** I computed the benefit spectrum independently from the exact table.
- SHCN come from critical values: 5,334 of them to 22,002 digits, all found in the table, all single-prime steps.
- In 4,944 intervals, every HCN has benefit ≥ −6·10⁻¹³, i.e. ≥ 0 up to rounding.
- All 731 of Team A's steps between 1,000 and 21,900 digits match mine:
  - B_i to 5·10⁻⁷ relative (print precision);
  - L2 to 5·10⁻⁹;
  - HCN count per step identical.
- Convention: ε_i is the step's critical value, measured against S_i, so both ends have benefit 0. That is Nicolas's
  convention. **Their numbers are right.**

**The estimator: three problems, none fatal.**
1. **The SE is understated.**
   - The size-level residuals are autocorrelated: lag-1 correlation 0.29, Durbin-Watson 1.41.
   - Corrected SE: median 0.229 ± 0.019; q90 0.242 ± 0.019; max 0.248 ± 0.019.
   - The per-interval regression (4,944 intervals, γ = 0.266) has lag-1 residual correlation 0.95, so its nominal
     ± 0.002 means nothing.
2. **Log factors are not identifiable.**
   - I fitted log B = c − γ·log x + β·log log x on Team A's 42 sizes. Median: γ = 0.27 ± 0.20, β = 0.4 ± 2.1.
   - Fixing β = +1 gives γ = 0.325; β = −1 gives 0.133. Over this range ln ln x moves by only 0.5.
   - Theorem B and Nicolas's heuristic both carry log powers. For example, V_k ≍ (B·x_k·ln x)^{1/2} gives
     B ≍ x^{−0.227}·(ln x)^{−1/2}, whose apparent slope here would be about 0.227 + 0.5/ln x ≈ 0.27.
   - So **"0.229 = Nicolas's 0.227" is not a confirmation**. The defensible statement is about the apparent exponent
     in this range.
3. **Window placement noise is about ±0.025.**
   - On 1,000–22,000 digits, my 22 log-spaced windows give a median of 0.256 ± 0.024.
   - Team A's 23 sizes in the same range give 0.231 ± 0.023.
   - The B values are identical; only the window placement differs.

**Is "max benefit per interval" the right quantity? Yes, but fit its lower envelope too.**
- B_i is exactly what Lemma B and R1a are about.
- R1a and C3 need *every* interval, so the statistic that matters is the minimum over intervals, not the median.
  - Team A's data: min γ = 0.206 ± 0.017, q10 γ = 0.215 ± 0.018.
  - My windows: min γ = 0.225 ± 0.034.
- The spectrum is tight: within a window, min B / median B is 0.74–1.00, in both data sets.
- So the lower envelope behaves like the median. That is good news for R1a: there are no rare starved intervals at
  these sizes.
- **Caveat:** 2, 3, 5 and 7 are free in every interval measured (see Z below). The fitted exponents describe this
  pre-asymptotic regime.

## (b) R1a (Theorem B, round 4, section 2): line by line
- **Lemma B (a), M ≤ F(B):** correct. There are M+1 distinct, increasing v_j, each a d-ratio of a number with benefit
  ≤ B_i.
- **Lemma B (b), M ≥ w_k/(Γ+B):** correct. v_{j+1} − v_j = ε·Δu − Δb ≤ Γ + B, and it sums to w_k.
- **(I1):**
  - E_q bookkeeping: correct, including at most 2 E_2 values per odd vector.
  - Levels 3 and 5 only enlarge the E_3 and E_5 ranges by constants.
  - Brun–Titchmarsh is not even needed: the trivial spacing between primes (≥ 2) already gives
    V_l ≤ (2·b·x_l·ln x/ln 2)^{1/2}.
  - The x^{−θ′} boundary case also checks: V_4 = 0 gives b ≳ x^{−0.283}, a contradiction.
- **(I2), the comparison number A′:**
  - The Dirichlet step, the sign, and non-vanishing (3^a·5^b ≠ 2^c) are correct.
  - The cost bookkeeping is correct *if* every move costs ε·(D + O(√y·ln³y))/y, where D is A_j's level-2 lead.
  - **Fix:** D = O(√y·ln² x) needs ψ(t+h) − ψ(t) = h + O(√t·ln² t) under RH, i.e. prime *density* in intervals of
    length √y·ln² y. It does not follow from "a prime in every interval". With existence only, D could reach y^{3/4}
    and the exponent breaks.
  - The u new squares then lie within √y·ln³ y of A_j's boundary, so the cost is linear in U, as written.
- **Balancing:** I recomputed it. U = x^{0.1413}, V = x^{0.0098}, Γ ≤ x^{−0.1512+o(1)},
  B ≥ x^{−0.4535+0.1512} = x^{−0.3023}.
- **The τ < 0.487 condition:** recomputed: 0.3998 − 0.195(1−τ) < θ(1−τ) ⟺ τ < 0.4874.
- **Unconditional 0.3099:**
  - It needs ≫ h/log x primes in [x − x^{0.525}, x]. BHP's sieve gives a lower bound of the right order; check that
    the cited statement is that one, not existence alone.
  - With only Huxley-type density (h ≥ x^{7/12}), the same computation gives 0.328.
- **The real gap is Z_i.** The theorem is B_i ≥ c·x^{−0.302−o(1)}·3^{−Z_i}·(1+Z_i)^{−2}.
  - Measured: Z_i = the number of primes whose ±1 move at a level ≥ 5 costs ≤ B_i.

    | digits | Z_i (intervals) |
    |---|---|
    | 990–5,200 | 4 (179), 5 (636), 6 (319) |
    | 5,200–10,000 | 5 (490), 6 (659) |
    | 10,000–15,000 | 6 (465), 7 (667), 5 (2) |
    | 15,000–22,000 | 6 (874), 7 (652), 5 (1) |

  - 2, 3, 5 and 7 count in **every** interval. Z is not falling at these sizes.
  - "Every superior interval has benefit ≥ x^{−0.302}" therefore needs sup_i Z_i = o(log x). That is unproved:
    Lemma F (b) only averages.
  - **PLAN3's sentence should read:** "for every interval with Z_i ≤ Z₀: B_i ≥ c(Z₀)·x^{−0.302−o(1)}".
- **"0.302 is sharp for RH"** is a heuristic about the method (an RH-allowed configuration), not a theorem. Label it
  so.

## (c) Lemma F: line by line
- **Setting.** "By the four exponentials theorem, no two critical values coincide" is wrong.
  - Single-prime steps are the four exponentials *conjecture*. The six exponentials theorem gives at most two primes
    per step (Alaoglu–Erdős).
  - The proof never uses single steps. I(N) are open intervals either way. Delete the sentence.
  - (All 5,334 steps to 22,002 digits are single-prime.)
- **T1 for every ε ∈ I(N): closes.**
  - ben_ε(A) − ben_{ε′}(A) = (ε−ε′)·log(A/N) ≤ |I(N)|·log(N′/N).
  - |I(N)| is at most a gap between consecutive critical values, about ε·(p′−p)/(p·ln p) ≤ ε·x^{−0.475}/ln x
    (BHP), and log(N′/N) ≤ ln x.
  - So the loss is O(ε·x^{−0.475}), negligible against x^{−γ}.
- **Calmness measured at the endpoints:** valid. No critical value of λ lies inside I(N), and the distance function
  is concave there.
- **Proof of (a):**
  - Steps 1–4, 6 and 8 check.
  - Step 5 (h is large) checks.
  - Step 7's ratio bound 1/θ needs a ≥ 1, which holds since a → ∞ for fixed λ. Large a actually gives x_h ≥ x_n^{1−O(1/a)}.
- **Proof of (b):** "smooth density" of critical values inside windows of length X^{−γ₁} needs a bound on primes in
  short intervals of length X^{1−γ₁}. Brun–Titchmarsh supplies it (an upper bound suffices; it costs a factor 2).
  The rest of the count checks, including share ≈ 2C·X^{−γ₁}·a².
- **(c):** applying (a) with λ ≈ x_k not fixed is fine. A₁ is uniform because h ≥ e^{ϑ(λ)} → ∞, and a = k−1 ≥ 1
  for k ≥ 2.

## 2. R1b and Lemma D's condition on the exact data
**Level-2 spend at the 88 level-2 resets past 962 digits** (`r1b.py`). L2max/B is the largest level-2 spend in the
reset's SHCN interval, over that interval's B.

| digits | resets | L2max/B at the reset (median, min) | previous interval | all intervals | record's own L2/B |
|---|---|---|---|---|---|
| 962–5,200 | 30 | 0.36, 0.00 | 0.37 | 0.35 | 0.09 |
| 5,200–10,000 | 13 | 0.36, 0.17 | 0.34 | 0.35 | 0.06 |
| 10,000–15,000 | 25 | 0.29, 0.16 | 0.30 | 0.32 | 0.09 |
| 15,000–22,000 | 20 | 0.59, 0.27 | 0.60 | 0.52 | 0.13 |

- **Team A's 34–62% replicates**, and resets look like any other interval. No interval past 5,200 digits has L2 = 0.
- **The failures sit where Proposition G predicts:**
  - At C3 failures, the interval spends less on level 2: L2max/B 0.29 against 0.41 (Mann-Whitney p = 0.006). That is
    a weak R1b.
  - At C3 failures, the record itself spends more on level 2: 0.18 against 0.07 (p = 0.044). That is R2 violated.
  - This is the first data link between C3 failures and the two hypotheses of G.

**Records with no lead at levels 2–5** (Lemma D's condition fails for every swap at those levels):

| digits | records | no lead at 2–5 | no lead at 2–4 | no lead at 2 |
|---|---|---|---|---|
| 962–2,000 | 337 | 8 | 2.4% | 10.7% |
| 2,000–3,500 | 410 | 0 | 0% | 11.0% |
| 3,500–5,200 | 469 | 3 | 3.0% | 8.5% |
| 5,200–8,000 | 756 | 52 | 9.0% | 18.8% |
| 8,000–11,000 | 710 | 0 | 0% | 0.8% |
| 11,000–15,000 | 889 | 0 | 1.5% | 6.4% |
| 15,000–18,500 | 771 | 0 | 0% | 0% |
| 18,500–22,000 | 762 | 0 | 0% | 2.9% |

- **The rate falls:** 63 cases below 8,000 digits, **0 of 3,132 records from 8,000 to 22,000 digits**. The Spearman
  trend has p = 2·10⁻⁸ (levels 2–5) and 3·10⁻²³ (level 2).
- **But the cases come in runs.** 49 of the 63 are one calm stretch, 7,000–7,118 digits, of consecutive records.
  So the independent events number about 4–5, and the p-values overstate the evidence.
- In those runs, the swaps that rule the records out use levels ≥ 6. The certificate covers them.

## Weakest point of this check
- (a) is settled only as "apparent exponent in range". No dataset over 2.4 decades of x can pin γ to ±0.02 while log
  powers are free.
- In (b), Z_i is the crux. I measured it, but did not try to bound it.
