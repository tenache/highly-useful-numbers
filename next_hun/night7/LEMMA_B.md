# Step (B): what is proved, what the data say, what is open

*31 December 2026. Step (B) of the lcm route (FAMILIES.md, section 12; Lemma A is step (A)). Revised after an
elegance check (all three of its ideas applied) and one adversarial review (verdict: sound with fixes; all
fixes applied, see the end).*

**In short.** (B) is not proved. Proved here: (B) is exactly a comparison of two counts, and a fixed window
that depends on x alone suffices (Lemma B0); the ceiling is thinner than Lemma A said, x^{(θ₂−γ)/2+o(1)} instead
of x^{(1−γ)/2+o(1)}, about x^{0.28} against x^{0.49} if γ ≈ 0.03 (Lemma A′); an exchange lemma for HCN (moving
primes between levels without losing divisors never gives a smaller number), with corollaries that pin down
which recent HCN can divide n. In the data (B) holds at every h-record past 5,101 digits; the tightest ratio is
1.02, at 5,137 digits (1.14 past 5,200 digits). What is open is a comparison of two local counts of HCN.

Notation as in LEMMA_A.md: levels c_k(A) = #{λ : v_λ(A) ≥ k}, θ_k = log₂(1 + 1/k), SHCN N_ε with x = 2^{1/ε} and
trunk T_k(ε) = π(x^{θ_k}). For an HCN n we write n = (r, v): r = c_1(n), v = (c_2(n), c_3(n), …). HCN m divides
HCN n iff c_k(m) ≤ c_k(n) at every level k ≥ 1. h(n) counts the HCN > 1 dividing n; HCN_j is the j-th HCN > 1.

## 1. (B) as a count

**Lemma B0.** Let n be an HCN, j = h(n), y = HCN_j, X = log lcm{HCN m ≤ y} − log y. Let K(n) be the number of HCN > 1
in [n·e^{−X}, n] and M(n) the number of HCN below n that do not divide n (its *misses*). Then

  lcm{HCN m ≤ y} < n  ⇔  M(n) ≥ K(n)  ⇔  (misses below n·e^{−X}) ≥ (HCN in [n·e^{−X}, n] that divide n).

When these hold, n is not a HUN (the lcm has h ≥ j and is smaller).

*Proof.* Let i be the index of n among HCN > 1. Exactly j of HCN_1, …, HCN_i divide n, so M(n) = i − j, and the
HCN in (y, n] are HCN_{j+1}, …, HCN_i: M(n) of them. If y < n·e^{−X}, every HCN of the window is among these, so
K ≤ M. Otherwise y and the M HCN after it lie in the window, so K ≥ M + 1. And y < n·e^{−X} says
log y + X < log n. For the last form, every HCN of the window either divides n or is a miss. ∎

**A fixed window.** X depends on n through h(n), but an upper bound suffices for a proof: if X̄ ≥ X and n has
at least as many misses below n·e^{−X̄} as divisors in [n·e^{−X̄}, n], then M(n) is at least the number of HCN > 1
in [n·e^{−X̄}, n], which is at least K(n), so n is not a HUN. Lemma A′ gives such an X̄(x) depending on x alone:
for large n, y = HCN_{h(n)} is large too (every fixed HCN divides all large HCN, so h(n) → ∞), and then
X ≤ X̄(x_y) ≤ X̄(x). So **it suffices that every large HCN n has at least as many misses below n·e^{−X̄(x)} as
divisors in [n·e^{−X̄(x)}, n].** This is stronger than (B) (a wider window has fewer misses below it and more
divisors in it), so it can fail where (B) holds. The data below use the exact X (the "if and only if" needs it);
at these sizes X̄ is far larger (Lemma A's remarks).

Every h-record past 961 digits, exactly (`bexact.py`; X in natural log; K and divisors counted with n itself):

| digits | h-records | X, median | K, median | window divisors, median (max) | early misses ÷ window divisors: min · 1% · median |
| --- | --- | --- | --- | --- | --- |
| 961–5,200 | 1,216 | 28.3 | 481 | 240 (544) | 0.30 · 0.54 · 12.9 |
| 5,200–22,000 | 3,887 | 43.9 | 1,007 | 380 (889) | 1.58 · 3.41 · 66 |
| 22,000–50,000 | 5,645 | 56.1 | 1,321 | 591 (1,061) | 1.14 · 2.23 · 120 |
| 50,000–96,000 | 8,827 | 74.7 | 1,814 | 735 (1,795) | 3.96 · 6.37 · 122 |

47 h-records past 961 digits survive, the last at 5,101 digits (as in `lcm_check.py`); the two forms agree at all
19,575. Just past the last survivor the margin is thin: 14 h-records between 5,101 and 5,200 digits have ratios
below 1.14, the lowest 1.022 at 5,137 digits. Past 5,200 digits the tightest are a burst at 23,058–23,091 digits
(ratio 1.14–1.16). *Correction:* the
ratio 0.95 that `domin.py` printed for this band measured the window in level-1 steps, an approximation; the
exact ratio never drops below 1.14 there.

## 2. Lemma A′: the ceiling is thinner

**Lemma A′.** Under the hypotheses of Lemma A, with D̄_k as there and κ = a₂(ε_n) + 1 (Lemma A's K),

  log lcm{HCN m ≤ n} − log n ≤ X̄(x) := log(2x) · (log₂(κ + 1) + 2 Σ_{2≤k≤κ} (1 + θ_k) D̄_k)
                              = O(x^{(θ₂−γ)/2} · (log x)^{3/2}),

about x^{0.2775} if γ ≈ 0.03 (Lemma A: x^{(1−γ)/2}, about x^{0.485}). X̄ is non-decreasing in x, so it also
bounds the ceiling width at every HCN y with A₁ ≤ y ≤ n. Here γ is the exponent of Nicolas's Theorem 1; his
proof builds it from Ingham's exponent for primes in short intervals and Feldman's irrationality measure for
log(3/2)/log 2, whose constant his paper leaves implicit, so the value 0.03 quoted in Lemma A needs a modern
source and is not checked here.

*Proof.* Only level 1 changes; in Lemma A it carried the large term D̄₁. For any integer A,
d(A) = Π_λ (v_λ + 1) = Π_λ Π_{k ≤ v_λ} (k+1)/k = Π_k (1 + 1/k)^{c_k(A)}, so

  log₂ d(A) = Σ_k θ_k c_k(A)   (θ₁ = 1).

Let A ≥ A₀ be an HCN with preceding SHCN N = N_ε and next SHCN N′, ε ∈ I(N), so T_k(ε) = c_k(N). All three are
HCN and N ≤ A < N′, so d(N) ≤ d(A) < d(N′). N′/N is the product of the primes crossing at the end of I(N),
at most one per level (the prime crossing level k is (1 + 1/k)^{1/ε}), at levels k ≤ κ(ε) := a₂(ε) + 1. A
crossing at level k multiplies d by (k+1)/k, so d(N′)/d(N) ≤ Π_{k≤κ(ε)} (k+1)/k = κ(ε) + 1, and
s := log₂ d(A) − log₂ d(N) ∈ [0, log₂(κ(ε) + 1)), with κ(ε) = O(log x). Then

  c_1(A) − T_1(ε) = s − Σ_{k≥2} θ_k (c_k(A) − T_k(ε)),  so
  −Σ_{k≥2} θ_k D_k(ε) ≤ c_1(A) − T_1(ε) < log₂(κ(ε) + 1) + Σ_{k≥2} θ_k D_k(ε).

Now follow Step 2 of Lemma A at level 1. An HCN A₀ ≤ m ≤ n has κ(ε_m) ≤ κ, D_k(ε_m) ≤ D̄_k and T_1(ε_m) ≤ T_1(ε_n),
so c_1(m) < T_1(ε_n) + log₂(κ + 1) + Σ_{k≥2} θ_k D̄_k, while c_1(n) ≥ T_1(ε_n) − Σ_{k≥2} θ_k D̄_k (the finitely many m < A₀
are handled by A₁ as there). Hence C_1 − c_1(n) ≤ log₂(κ + 1) + 2Σ_{k≥2} θ_k D̄_k, and C_k − c_k(n) ≤ 2D̄_k for k ≥ 2 as in
Lemma A. Step 3 (each extra prime is at most 2x, so adds at most log(2x)) gives X̄(x). Its size: D̄_2 is
O(x^{(θ₂−γ)/2}(log x)^{1/2}), and the terms k ≥ 3 together add O(x^{(θ₃−γ)/2}(log x)^{3/2}), which is smaller
since (θ₂ − θ₃)/2 ≈ 0.085 > 0. ∎

*Remark: level 1 is not monotone.* Along the 5.23 million HCN, level 1 drops 1,883,701 times (by up to 5), and
84–87% of the HCN past 22,000 digits sit below the running maximum of level 1 (by up to 7). So level 1 is a real
part of the ceiling: at the eight tightest records (23,058–23,091 digits) X is 53–59 log-units, of which level 1
gives 0–33, level 2 13–45 and the deeper levels 7–14. Arguments that treat c_1 as time are approximations.

## 3. The exchange lemma

**Exchange lemma.** Let A be an HCN, and let Down and Up be sets of levels with c_k(A) ≥ 1 for k ∈ Down and
Π_{l∈Up} (1 + 1/l) ≥ Π_{k∈Down} (1 + 1/k). Then

  Π_{l∈Up} p_{c_l(A)+1} ≥ Π_{k∈Down} p_{c_k(A)},  strictly when |Up| ≠ |Down|.

*Proof.* Let B be A with the exponent of p_{c_k(A)} lowered by one for each k ∈ Down and that of p_{c_l(A)+1}
raised by one for each l ∈ Up, so B = A · Π p_{c_l+1} / Π p_{c_k}. The prime p_{c_k} has exponent e ≥ k; the
levels k lowering one prime are distinct and at most e, so it can take them all, and taken from the largest
down, the s-th step multiplies d by (e − s + 1)/(e − s + 2) ≥ k/(k + 1), since k ≤ e − s + 1 and t/(t + 1)
increases with t. The prime p_{c_l+1} has exponent f ≤ l − 1; the levels raising one prime are distinct and above
f, and taken from the smallest up, the s-th step multiplies d by (f + s + 1)/(f + s) ≥ (l + 1)/l, since l ≥ f + s.
A prime both lowered and raised is lowered first, which only helps its raises. So
d(B) ≥ d(A) · Π_{Down} k/(k+1) · Π_{Up} (l+1)/l ≥ d(A). Every number below an HCN has fewer divisors, so B ≥ A.
If |Up| ≠ |Down|, B and A have different numbers of prime factors, so B > A. ∎

**Corollary 1 (the 1-2-3 balance).** Every HCN divisible by 8 (so c_3 ≥ 1) has

  p_{c_2} · p_{c_3} < p_{c_1+1}  and  p_{c_1} < p_{c_2+1} · p_{c_3+1}.

*Proof.* (1 + 1/2)(1 + 1/3) = 1 + 1/1. Take Down = {2, 3}, Up = {1}, then Down = {1}, Up = {2, 3}; both are
strict since |Up| ≠ |Down|. (The second needs only c_1 ≥ 1, so it holds for every HCN > 1.) ∎

All 5,229,682 HCN of the data divisible by 8 satisfy both, among them 511 with repeated levels among c_1, …, c_4,
which the first draft of this note excluded. Every inequality between products of factors 1 + 1/k gives such a
pair: (3/2) = (5/4)(6/5) ties level 2 to levels 4 and 5, 2 = (4/3)(5/4)(6/5) ties level 1 to 3, 4, 5, and
1 + 1/k = (1 + 1/2k)(1 + 1/(2k+1)) in general. At a fixed level 1, Corollary 1 puts the possible (c_2, c_3) on an
anti-diagonal staircase: c_2 ≈ π(p_r / p_{c_3}).

## 4. Which HCN can divide n

**Corollary 2 (two HCN).** For any HCN a divisible by 8 and any HCN b > 1,

  p_{c_2(a)} p_{c_3(a)} − p_{c_2(b)+1} p_{c_3(b)+1} < p_{c_1(a)+1} − p_{c_1(b)}.

*Proof.* Subtract the second inequality of Corollary 1 for b from the first for a. ∎

*An HCN with smaller level 1 can't stick out at both levels 2 and 3.* Take a = m (divisible by 8), b = n, with
c_1(m) < c_1(n). The right side is then at most 0, so p_{c_2(m)} p_{c_3(m)} < p_{c_2(n)+1} p_{c_3(n)+1}: in particular c_2(m) ≤ c_2(n) or
c_3(m) ≤ c_3(n), and the further m sticks out at one of the two levels, the further below n it must sit at the
other. It says nothing about HCN with the same level 1 as n, and since level 1 is not monotone (section 2),
not every HCN below n has a smaller level 1. In the data, none of 56,839,436 pairs (a family alive at a smaller
level 1, an h-record) sticks out at both (`classes2.py`).

*Recent divisors are pinned.* Take a = n = (r, v), b = m = (r′, u) with m | n, and let g(p) be the gap from p to
the next prime. The inequality reads p_{v_2} p_{v_3} − p_{u_2+1} p_{u_3+1} < p_{r+1} − p_{r′}, so:
- (i) if u_3 = v_3 − 1 and u_2 ≤ v_2 − 2, then p_{u_2+1} p_{u_3+1} ≤ p_{v_2−1} p_{v_3}, and
  p_{v_3} · g(p_{v_2−1}) < p_{r+1} − p_{r′};
- (ii) if u_3 ≤ v_3 − 2, then p_{u_2+1} p_{u_3+1} ≤ p_{v_2+1} p_{v_3−1} (u_2 ≤ v_2 since m | n), and since
  p_{v_2} p_{v_3} − p_{v_2+1} p_{v_3−1} = p_{v_2} g(p_{v_3−1}) − p_{v_3−1} g(p_{v_2}),
  p_{v_2} · g(p_{v_3−1}) < p_{v_3−1} · g(p_{v_2}) + p_{r+1} − p_{r′}.

*What it means.* Here p_{v_2} ≈ x^{0.585} and p_{v_3} ≈ x^{0.415}. For m in the window, r − r′ ≤ X / log p_{r′},
so p_{r+1} − p_{r′} ≤ (X / log p_{r′} + 1) · G(x), where G(x) is the largest prime gap near x: about X if the
primes near x are evenly spread, with X ≤ x^{0.2775+o(1)} by Lemma A′. Ruling out (i) needs p_{r+1} − p_{r′} below
about 2x^{0.415}; ruling out (ii) needs it below about x^{0.585}, with gaps near x^{0.585} below x^{0.17}. So if
G(x) ≤ x^{0.1375−δ} (or every interval of length X near x holds about X / log x primes) and gaps near x^{0.585}
stay below x^{0.17}, **every divisor of n in the window is in n's level-3 class (u_3 = v_3), or in the class below
with u_2 ∈ {v_2 − 1, v_2}**. All of these follow from Cramér's conjecture; none is known, not even under RH.
Part (ii) keeps its force for p_{r+1} − p_{r′} up to about x^{0.585}: over that whole stretch, an HCN two or more
classes below n is a miss. In the data
(`lclass.py`, every 20th h-record past 5,200 digits), the window divisors are 549,100 in class 0, 48,661 in
class −1 (none with v_2 − u_2 > 1) and 137 in classes ≤ −2, which (ii) allows only after a large gap at p_{v_2}.
(`classes2.py` found 159 such families among those alive at a record's own level 1; in each, the gap after
p_{v_2} is at least 1.17 times 2p_{v_2}/p_{v_3}.)

*The SHCN misses.* SHCN levels never go down, so if some SHCN N < n has c_k(N) > c_k(n), every SHCN from N up to
n is a miss of n.

## 5. Where the misses come from (data)

- **The tightest records past 5,200 digits** (23,058–23,091 digits, `tradeoff.py`): of their early misses, 870–970 exceed n first
  at level 2 (median 480–500 log-units back) and 172–190 first at a level of 10 or more, that is the exponents
  of 2 and 3 (3,300–6,200 back); none first at level 1, 3 or 4–9.
- **Small primes freeze late** (`freeze.py`, 12 exact windows per size; its output file is not in git): the
  exponent of 2 differs from its SHCN's in 51–59% of HCN at every x from 10⁶ to 10¹⁰ (3: 26–42%; 5: 2–34%;
  7: 3–32%; 11: up to 18%; 13: up to 28%). Their misses go on far past the data, but a proof can't lean on them.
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

The pinning in section 4 narrows the second piece, heuristically and under its prime-gap hypotheses: a recent
HCN can divide n only if it is in n's level-3 class, or at the bottom of the class below. So for (B) to fail, the
recent HCN outside those cells, together with those inside that exceed n at some level, must be fewer than n's
divisors in the window; if HCN are spread evenly, that is a share of only about x^{−0.14} of the recent stretch.
The data show both kinds of miss mattering (section 5): at some records all recent HCN are in n's cells and the
misses come from deeper levels; at the tightest records past 5,200 digits n is at the top of its cells and the
misses come from the class below. So level-3 classes alone
can't carry a proof (an earlier draft of this note proposed that): it has to count both kinds of miss. It would
still be a statement about shares of HCN rather than absolute counts, which may be easier.

## Scripts (in this folder; data files are not in git)

`bexact.py` (section 1), `tradeoff.py`, `lclass.py` and `anticonc.py` (sections 4–5), `classes.py` and `classes2.py`
(Corollaries 1–2), `misses.py` (misses by responsible prime and depth), `freeze.py` (small-prime exponents in
exact far windows; it overflows int8 past x = 10¹⁰), `roofs.py` (strict roofs), `worst.py` (h-records with the
least room), `domin.py` (alive families and domination; approximate window).

## Review log

- **Elegance check (31 December):** three ideas, all applied at Thomas's pick: Corollaries 2 and 3 merged into
  one inequality between two HCN; the exchange lemma stated with ≥ and no side conditions, so Corollary 1 covers
  every HCN divisible by 8; a fixed window X̄(x) from Lemma A′.
- **Adversarial review (31 December):** sound with fixes; everything called proved held up. Fixed: the prime-gap
  hypothesis for the pinning (G(x) ≤ x^{0.1375−δ}, not x^{0.41}, since the window spans many gaps); the tightest
  ratio past 5,101 digits (1.02 at 5,137 digits, not 1.14); the first use of Corollary 2 needs a smaller level 1,
  not just an earlier HCN; section 6's reduction marked heuristic, with the share stated; the fixed window is a
  sufficient condition, stronger than (B), with y ≥ A₁ justified; K(n) counts HCN > 1; Lemma A's level count
  renamed κ and the bound on s sharpened to log₂(κ + 1); γ ≈ 0.03 marked as not from Nicolas 1971 itself. The
  reviewer's own recomputation matched the section 1 table, Corollary 1 on all 5,229,682 HCN divisible by 8, the
  level-1 counts, and Corollary 2 on all 11.97 million window divisors of the 18,359 h-records past 5,200 digits
  (none in class −1 with v_2 − u_2 > 1; 3,250 in class −2). Not rechecked by the reviewer: the outputs of
  `tradeoff.py`, `freeze.py`, `anticonc.py`, `roofs.py` and `classes2.py`.
