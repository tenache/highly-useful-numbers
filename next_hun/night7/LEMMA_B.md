# Step (B): what is proved, what the data say, what is open

*31 December 2026. Step (B) of the lcm route (FAMILIES.md, section 12; Lemma A is step (A)). Not yet reviewed.*

**In short.** (B) is not proved. Proved here: (B) is exactly a comparison of two counts (Lemma B0); the ceiling
is thinner than Lemma A said, x^{0.2775+o(1)} instead of x^{0.485} (Lemma A′); an exchange lemma for HCN, with
corollaries that pin down which recent HCN can divide n. In the data (B) holds at every h-record past 5,101
digits, with the tightest ratio 1.14 at 23,087 digits. What is open is a comparison of two local counts of HCN.

Notation as in LEMMA_A.md: levels c_k(A) = #{λ : v_λ(A) ≥ k}, θ_k = log₂(1 + 1/k), SHCN N_ε with x = 2^{1/ε} and
trunk T_k(ε) = π(x^{θ_k}). For an HCN n we write n = (r, v): r = c_1(n), v = (c_2(n), c_3(n), …). HCN m divides
HCN n iff c_k(m) ≤ c_k(n) at every level k ≥ 1. h(n) counts the HCN > 1 dividing n; HCN_j is the j-th HCN > 1.

## 1. (B) as a count

**Lemma B0.** Let n be an HCN, j = h(n), y = HCN_j, X = log lcm{HCN m ≤ y} − log y. Let K(n) be the number of HCN
in [n·e^{−X}, n] and M(n) the number of HCN below n that do not divide n (its *misses*). Then

  lcm{HCN m ≤ y} < n  ⇔  M(n) ≥ K(n)  ⇔  (misses below n·e^{−X}) ≥ (HCN in [n·e^{−X}, n] that divide n).

When these hold, n is not a HUN (the lcm has h ≥ j and is smaller).

*Proof.* Let i be the index of n among HCN > 1. Exactly j of HCN_1, …, HCN_i divide n, so M(n) = i − j, and the
HCN in (y, n] are HCN_{j+1}, …, HCN_i: M(n) of them. If y < n·e^{−X}, every HCN of the window is among these, so
K ≤ M. Otherwise y and the M HCN after it lie in the window, so K ≥ M + 1. And y < n·e^{−X} says
log y + X < log n. For the last form, every HCN of the window either divides n or is a miss. ∎

Every h-record past 961 digits, exactly (`bexact.py`; X in natural log; K and divisors counted with n itself):

| digits | h-records | X, median | K, median | window divisors, median (max) | early misses ÷ window divisors: min · 1% · median |
| --- | --- | --- | --- | --- | --- |
| 961–5,200 | 1,216 | 28.3 | 481 | 240 (544) | 0.30 · 0.54 · 12.9 |
| 5,200–22,000 | 3,887 | 43.9 | 1,007 | 380 (889) | 1.58 · 3.41 · 66 |
| 22,000–50,000 | 5,645 | 56.1 | 1,321 | 591 (1,061) | 1.14 · 2.23 · 120 |
| 50,000–96,000 | 8,827 | 74.7 | 1,814 | 735 (1,795) | 3.96 · 6.37 · 122 |

47 h-records past 961 digits survive, the last at 5,101 digits (as in `lcm_check.py`); the two forms agree at all
19,575. The tightest records past that are a burst at 23,058–23,091 digits (ratio 1.14–1.16). *Correction:* the
ratio 0.95 that `domin.py` printed for this band measured the window in level-1 steps, an approximation; the
exact ratio never drops below 1.14 there.

## 2. Lemma A′: the ceiling is thinner

**Lemma A′.** Under the hypotheses of Lemma A,

  log lcm{HCN m ≤ n} − log n = O(x^{(θ₂−γ)/2} · (log x)^{3/2}),

so about x^{0.2775} with Nicolas's unconditional γ ≈ 0.03 (Lemma A: x^{0.485}).

*Proof.* Only level 1 changes; in Lemma A it carried the large term D̄₁. For any integer A,
d(A) = Π_λ (v_λ + 1) = Π_λ Π_{k ≤ v_λ} (k+1)/k = Π_k (1 + 1/k)^{c_k(A)}, so

  log₂ d(A) = Σ_k θ_k c_k(A)   (θ₁ = 1).

Let A ≥ A₀ be an HCN with preceding SHCN N = N_ε and next SHCN N′, ε ∈ I(N), so T_k(ε) = c_k(N). All three are
HCN and N ≤ A < N′, so d(N) ≤ d(A) < d(N′). N′/N is a product of the primes crossing at the end of I(N), at most
one per level (the prime crossing level k is (1 + 1/k)^{1/ε}), each raising d by a factor at most 2; so
s := log₂ d(A) − log₂ d(N) ∈ [0, K) with K = a₂(ε) + 1 = O(log x). Then

  c_1(A) − T_1(ε) = s − Σ_{k≥2} θ_k (c_k(A) − T_k(ε)),  so  |c_1(A) − T_1(ε)| ≤ K + Σ_{k≥2} θ_k D_k(ε).

By Step 1 of Lemma A the right side is O(x^{(θ₂−γ)/2}(log x)^{1/2}): the k = 2 term dominates, and the terms
k ≥ 3 add O(x^{(θ₃−γ)/2}(log x)^{1/2} log log x). Steps 2 and 3 of Lemma A go through with this in place of D̄₁
(K and the D_k only grow with x, as there), and Σ_{2≤k≤K} D̄_k = O(x^{(θ₂−γ)/2}(log x)^{1/2}) as well, since
(θ₂ − θ₃)/2 ≈ 0.085 > 0 absorbs the factor K. Step 3's factor 2 log(2x) gives the last log x. ∎

*Remark: level 1 is not monotone.* Along the 5.23 million HCN, level 1 drops 1,883,701 times (by up to 5), and
84–87% of the HCN past 22,000 digits sit below the running maximum of level 1 (by up to 7). So level 1 is a real
part of the ceiling: at the eight tightest records (23,058–23,091 digits) X is 53–59 log-units, of which level 1
gives 0–33, level 2 13–45 and the deeper levels 7–14. Arguments that treat c_1 as time are approximations.

## 3. The exchange lemma

**Exchange lemma.** Let A be an HCN, and let Down and Up be disjoint sets of levels with
Π_{k∈Down} (k+1)/k = Π_{l∈Up} (l+1)/l. Suppose c_{k+1}(A) < c_k(A) for k ∈ Down (so λ_k := p_{c_k(A)} has exponent
exactly k), c_l(A) < c_{l−1}(A) for l ∈ Up, with c_0 := ∞ (so μ_l := p_{c_l(A)+1} has exponent exactly l − 1), and
all these primes are distinct. Then

  Π_{l∈Up} μ_l > Π_{k∈Down} λ_k.

*Proof.* B := A·Π μ_l / Π λ_k lowers each λ_k from k to k − 1 and raises each μ_l from l − 1 to l, so
d(B) = d(A)·Π k/(k+1)·Π (l+1)/l = d(A), and B ≠ A. Every number below an HCN has fewer divisors, so B > A. ∎

**Corollary 1 (the 1-2-3 balance).** Every HCN with c_4 < c_3 < c_2 < c_1 has

  p_{c_2} · p_{c_3} < p_{c_1+1}  and  p_{c_1} < p_{c_2+1} · p_{c_3+1}.

*Proof.* (3/2)(4/3) = 2. The first is Down = {2, 3}, Up = {1}. The second is Down = {1}, Up = {2, 3}; its primes
are distinct unless c_1 = c_2 + 1, and then it reads p_{c_1} < p_{c_1} · p_{c_3+1}, which is trivial. ∎

All 5,228,060 HCN past 100 digits satisfy both (`classes.py`). Every identity among the factors (k+1)/k gives
such a pair: (3/2) = (5/4)(6/5) ties level 2 to levels 4 and 5, 2 = (4/3)(5/4)(6/5) ties level 1 to 3, 4, 5, and
(k+1)/k = ((2k+1)/2k)((2k+2)/(2k+1)) in general. At a fixed level 1, Corollary 1 puts the possible (c_2, c_3) on
an anti-diagonal staircase: c_2 ≈ π(p_r / p_{c_3}).

## 4. Which HCN can divide n

**Corollary 2 (no earlier HCN sticks out at both 2 and 3).** Let n and m be HCN as in Corollary 1 with
c_1(m) < c_1(n). Then c_2(m) ≤ c_2(n) or c_3(m) ≤ c_3(n).

*Proof.* Otherwise p_{c_2(n)+1} p_{c_3(n)+1} ≤ p_{c_2(m)} p_{c_3(m)} < p_{c_1(m)+1} ≤ p_{c_1(n)}, against the second
inequality of Corollary 1 for n. ∎

Data: 0 of 56,839,436 pairs (a family alive before r, an h-record) (`classes2.py`).

**Corollary 3 (recent divisors are pinned).** Let n = (r, v) and m = (r′, u) be HCN as in Corollary 1 with m | n,
and g(p) the gap from p to the next prime.
- (i) If u_3 = v_3 − 1 and u_2 ≤ v_2 − 2, then p_{v_3} · g(p_{v_2−1}) < p_{r+1} − p_{r′}.
- (ii) If u_3 ≤ v_3 − 2, then p_{v_2} · g(p_{v_3−1}) < p_{v_3−1} · g(p_{v_2}) + p_{r+1} − p_{r′}.

*Proof.* Corollary 1 for m gives p_{r′} < p_{u_2+1} p_{u_3+1}, and for n gives p_{v_2} p_{v_3} < p_{r+1}. In (i),
p_{u_2+1} p_{u_3+1} ≤ p_{v_2−1} p_{v_3}; subtract. In (ii), p_{u_2+1} p_{u_3+1} ≤ p_{v_2+1} p_{v_3−1} (u_2 ≤ v_2 since
m | n), and p_{v_2} p_{v_3} − p_{v_2+1} p_{v_3−1} = p_{v_2} g(p_{v_3−1}) − p_{v_3−1} g(p_{v_2}). ∎

*What it means.* Here p_{v_2} ≈ x^{0.585} and p_{v_3} ≈ x^{0.415}. For m in the window, r − r′ ≤ X / log p_{r′},
so p_{r+1} − p_{r′} is about X, at most x^{0.2775+o(1)} by Lemma A′ (times the largest prime gap near x). So if
prime gaps near x stay below x^{0.41} and gaps near x^{0.585} below x^{0.17} (both follow from Cramér's
conjecture; neither is known, not even under RH), **every divisor of n in the window is in n's level-3 class
(u_3 = v_3), or in the class below with u_2 ∈ {v_2 − 1, v_2}**. Part (ii) keeps its force for p_{r+1} − p_{r′} up
to about 2x^{0.585}: over that whole stretch, an HCN two or more classes below n is a miss. In the data
(`lclass.py`, every 20th h-record past 5,200 digits), the window divisors are 549,100 in class 0, 48,661 in
class −1 (none with v_2 − u_2 > 1) and 137 in classes ≤ −2, which (ii) allows only after a large gap at p_{v_2}.
(`classes2.py` found 159 such families among those alive at a record's own level 1; in each, the gap after
p_{v_2} is at least 1.17 times 2p_{v_2}/p_{v_3}.)

*The SHCN misses.* SHCN levels never go down, so if some SHCN N < n has c_k(N) > c_k(n), every SHCN from N up to
n is a miss of n.

## 5. Where the misses come from (data)

- **The tightest records** (23,058–23,091 digits, `tradeoff.py`): of their early misses, 870–970 exceed n first
  at level 2 (median 480–500 log-units back) and 172–190 first at a level of 10 or more, that is the exponents
  of 2 and 3 (3,300–6,200 back); none first at level 1, 3 or 4–9.
- **Small primes freeze late** (`freeze.py`, 12 exact windows per size; its output file is not in git): the exponent of 2 differs
  from its SHCN's in 51–59% of HCN at every x from 10⁶ to 10¹⁰ (3: 26–42%; 5: 2–34%; 7: 3–32%; 11: up to 18%;
  13: up to 28%). Their misses go on far past the data, but a proof can't lean on them.
- **By level-3 class** (`lclass.py`, the 3,000 log-units before each window): misses ÷ all HCN are 55% in classes
  ≤ −2, 40% in class −1, 25% in class 0 and 100% in classes ≥ +1. In 41% of the records no HCN of that stretch is
  above n at level 3.
- **Inside n's cells** (`anticonc.py`, the 10 window lengths before each window): at some records every HCN of
  that stretch is in n's cells (share outside: min 0.00 in every band, median 0.18–0.29), and 5–14% of it still
  misses n, at deeper levels. At the tightest records 4% is outside, and most of their misses are there.
- **No strict roofs** past 961 digits (`roofs.py`: no HCN after that is divisible by every earlier HCN).

## 6. What is open

(B) compares two local counts of HCN. The early misses that matter come from a stretch about as long as the
level-2 trunk period, x^{0.415+o(1)} log-units (level 2 of the SHCN moves once per x^{0.415} log x); the window
is x^{0.2775+o(1)} long by Lemma A′. So if HCN were spread evenly at these scales, (B) would need only that a
share x^{−0.14+o(1)} of the HCN in the current level-2 period fail to divide n. Neither piece is proved, and
the known local results (Nicolas's Theorem 3, Erdős's bound on gaps between HCN) miss by powers of x.

Corollary 3 narrows the second piece. Under small prime gaps, a recent HCN can divide n only if it is in n's
level-3 class, or at the bottom of the class below. So (B) can fail only if those few cells hold nearly all
recent HCN and n sits at the top of them at every level. The data show each half happening on its own (section
5): at some records all recent HCN are in n's cells and the misses come from deeper levels; at the tightest
ones n is at the top of its cells and the misses come from the class below. So level-3 classes alone can't
carry a proof (an earlier draft of this note proposed that): it has to count both kinds of miss. It would
still be a statement about shares of HCN rather than absolute counts, which may be easier.

## Scripts (in this folder; data files are not in git)

`bexact.py` (section 1), `tradeoff.py`, `lclass.py` and `anticonc.py` (sections 4–5), `classes.py` and `classes2.py`
(Corollaries 1–3), `misses.py` (misses by responsible prime and depth), `freeze.py` (small-prime exponents in
exact far windows; it overflows int8 past x = 10¹⁰), `roofs.py` (strict roofs), `worst.py` (h-records with the
least room), `domin.py` (alive families and domination; approximate window).
