# What if…

Experiments that look at highly useful numbers (HUN) from other angles. The goal here is not a proof: it's
unexpected properties and patterns, and what HUN might be good for, as material for a final site.
Shared data: `common.py` lists every HCN below 10^D with its exponents, h(n) (the number of HCN dividing n) and
the true HUN (`python -I common.py 1990`, a few seconds, cached in `data/`). It reproduces the 107 known HUN.

Each result below names the script that produced it. Run them with `python -I <script>`.

## Findings so far (Mary, 1 January 2027)

**1. Plato's 5040 is the last "perfectly useful" number.** (`mine/perfect.py`; the list itself is OEIS A136253, marked finite there with no argument)
The HCN that are divisible by *every* smaller HCN are exactly 1, 2, 4, 12, 24, 720 and 5040. There are no
others below 10^1990. Plato chose 5040 citizens for his city in the *Laws* because it divides evenly in so many ways.
Why the list stops (sketch): if n is divisible by every smaller HCN, it's divisible by the previous one, m.
There is always an HCN in (m, 2m], so n = 2m exactly. The HCN that are exactly twice the previous one are
2, 4, 12, 24, 120, 720 and 5040, and none after that below 10^1990. For large m, 3m/2 already has more
divisors than m (the exponent of 2 outruns that of 3 by at least 2), so the next HCN comes before 2m.
A complete proof needs explicit exponent bounds for the range 10^4 to 10^54, where 3m/2 alone isn't
enough. Up to 10^1990 the data covers it: after 10^4, consecutive HCN never differ by a factor above 1.64.

**2. Numbers people chose to divide things up are HUN.** (`mine/famous.py`)
12 (months), 24 (hours), 360 (degrees), 720, 5040 (Plato) and 10080 (minutes in a week) are all HUN.
60 is an HCN but not a HUN, and 2520 and 720720 aren't either.

**3. A HUN is divisible by almost every smaller HCN.** (`mine/towers.py`)
Past 100 digits, every HUN is divisible by at least 97.3% of the HCN below it. The last HUN (961 digits) is
divisible by all but 133 of the 25,341 HCN below it. For a typical HCN the share is about 64%.
HUN also carry the tallest "towers" (chains 1 | a | b | … | n of HCN): 60% of HUN set a tower-height record,
against 45% of the plain h-records.

**4. On Robin's criterion (the divisor form of the Riemann hypothesis), HUN keep their distance.** (`riemann/robin.py`, `riemann/robin.png`)
Robin: σ(n) < e^γ n ln ln n for every n > 5040 (equivalent to RH, a theorem since November 2026). The
colossally abundant numbers come closest to the bound. HUN do the opposite: among the 200 HCN nearest in size,
a HUN's normalized gap is typically at the 92nd percentile, never in the closest 10%. The reason is their shape:
a HUN has more 2s than its neighbours (96% of the time) and fewer distinct primes (77%). Extra 2s buy HCN
divisors but add little to σ(n)/n. Also, only 8 HUN are superior HCN and 6 are colossally abundant.
And colossally abundant numbers stop being HCN at all after about 150 digits.

**5. Relaxing the definition doesn't bring HUN back. Dropping the rival condition does.** (`relax/relax.py 1990`)
deficit(n) = (the most HCN divisors of any smaller integer) − h(n), so a HUN has deficit ≤ −1.
- Even allowing a deficit up to 100, no HCN qualifies after 988 digits, all the way to 1,990 digits. After
  1,000 digits the best HCN trails the best integer by at least 172, and the gap grows (median 17,729 near 1,990 digits).
- HUN come in bursts: the smallest deficit is negative below 300 digits and at 800–1,000 digits, but between them
  (300–800 digits) every HCN trails by 27 to 831.
- Drop "HNN" and keep only "record among HCN": these h-records keep coming, about 30 per 100 digits
  (819 below 10^1990). Drop "HCN" and keep HNN: 1,904 below 10^2000, also steady. So it's the combination
  that makes HUN rare: each half alone looks infinite.

**6. One HUN usually leads to the next by a single prime.** (`mine/chain.py`)
In 76 of the 106 steps, the next HUN is the previous one times one prime (often the next new prime: the last
HUN is the one before times 2137). In 17 steps the next HUN is not a multiple: a small prime is traded for a
bigger one (times 5/2, say).

**7. Convex geometry: the HUN are many of the corners.** (`lenses/hull.py`)
Plot each HCN as (ln n, ln h(n)). The upper convex hull has 66 corners; 65 are h-records and 43 are HUN
(43 of the 107 HUN).

## Round 2: curious properties (Mary, 1 January 2027)

Scripts: `mine/curious.py` (a sweep of 13 tests), `mine/lattice.py`, `mine/last_hun.py`, `mine/bursts.py`, `mine/hnn.py`, `riemann/zeros.py`.

**A. HUN sit inside a lattice.** The gcd of any two HUN is an HCN, and the lcm of any two HUN is an HNN: all 5,671 pairs.
For random HCN of the same count, the gcd is an HCN in 91.6% of pairs and the lcm an HNN in 0.3%. For the
h-champions among HCN, the gcd is always an HCN (334,971 pairs) but the lcm is an HNN in only 4.2%.

**B. The last HUN is a multiple of every HUN** (the lcm of all 107), and 86 of the 107 HUN divide every later one.

**C. A HUN never misses a smaller HCN by much.** When a smaller HCN doesn't divide a HUN, the HCN is ahead in
exactly one prime (3,876 cases) or two (80), never three.

**D. Symmetric diagrams.** The HCN whose exponent list is its own conjugate partition are 1, 2, 12, 36, 120, 360,
1680, 5040, 110880, 2882880 and 43243200, with no others below 10^1990 (past that, an HCN has far more primes
than its exponent of 2). The largest, 43243200 = 2^6·3^3·5^2·7·11·13, with diagram (6,3,2,1,1,1), is a HUN, and so are
7 of the 11. This list isn't in OEIS.

**E. Robin's exceptions.** The ten HUN from 2 to 5040 are all exceptions to Robin's inequality σ(n) < e^γ n ln ln n,
and 5040 is the last exception of all. The HCN exceptions that aren't HUN are 6, 36, 60, 180, 840 and 2520.

**F. Small curiosities.** 4, 12, 240 and a 17-digit HUN sit between twin primes. HUN − 1 is prime for 17 HUN
(one has 247 digits), and HUN + 1 for 13 (one has 265 digits). The HUN 293318625600 has exactly 5040 divisors, and
6746328388800 has 10080; a HUN's divisor count is an HCN 8 times, against 0.1% for HCN in general.

**G. Bursts, defined strictly.** Measure the gap between consecutive HUN in ladder steps: one step multiplies by
the next prime, about ln n, so a gap is ln(next/previous) / ln ln(previous). Inside runs the gaps are at most 1.6
steps; every other gap is at least 2.6 (up to 200.6). So: **a burst is a maximal run of HUN whose gaps are at most
2 ladder steps.** That gives 12 bursts, and three eras separated by gaps of 52 and 200 steps: 0-100 digits
(70 HUN), 223-297 digits (25 HUN) and 866-961 digits (12 HUN).

**H. The last era, exactly.** Let L be the lcm of all 22,748 HCN below 877 digits. The last 12 HUN are
L / (2·89·1933·1949·1951·1973·1979), then L / (2·89·1949·1951·1973·1979), then L·1987·1993·…·2039 / 2 and that
times 2053, 2063, … 2089 one prime at a time, then L·1987·…·2131, and finally
**the last HUN = L × 1987 × 1993 × … × 2137, the lcm of every HCN below 10^877 times the 23 primes after 1979.**

**I. Uses of the last HUN N (961 digits).** Nothing physical: 10^961 is far beyond anything that can be counted. Mathematically:
- A universal period: every HUN and every HCN below 877 digits divides N, so cycles of all those lengths realign after N steps.
- A proven prime for free: p = 43·N + 1 (963 digits) is prime. N + 1 has no prime factor up to 2137, so primes
  turn up about 14 times more often than at random (k = 43 was the first hit). And p − 1 is completely factored,
  so Pocklington's theorem proves p prime in 35 seconds. The certificate is in `mine/last_hun_prime.txt`.
- In arithmetic mod p, every number from 1 to 2152 is a perfect square (the least non-residue is 2153). There are
  roots of unity of every order dividing N, so exact Fourier transforms of every HCN length below 10^877 work mod p.
  The flip side: p is a textbook bad prime for cryptography, since discrete logarithms mod p are easy when p − 1 is this smooth.

**J. HNN, and divisor champions among HNN.** HNN are provably infinite: h is unbounded, so records keep coming.
There are 1,904 below 10^2000, at a steady rate. The next HNN is a multiple of the previous in 976 of 1,903 steps, and 600
HNN divide every later one. Taking the **divisor champions among HNN** instead of requiring "HCN": 1,888 of the 1,904
HNN are champions, and the first that isn't is 1995840. So this relaxation is essentially the HNN, and infinite.
Past the last HUN, an HNN has between 95.8% and 99.8% of the record number of divisors (median 98%), never 100%.
The other half-relaxation, the h-champions among HCN (819 below 10^1990, not in OEIS), also looks infinite.
The HUN are exactly the numbers in both.

**K. HUN on the Riemann zeros.** `riemann/zeros.png` draws ψ(x) − x twice: from the primes, and from 649 zeta
zeros computed here with the Riemann–Siegel formula. It marks each HUN at its largest prime. The HUN sit at the 30th
percentile of the wave (slightly where primes had been scarce), but they cluster in ladders, so that is weak. It fits
the made-up-primes finding: bursts come from the exponents of 2, 3 and 5, not from irregularities in the primes.
`riemann/robin.png` is the other bridge: how close each HCN comes to Robin's bound.

## Ideas not tried yet
- Young's lattice: an HCN's exponents form a partition, and divisibility between such numbers is containment of
  Young diagrams. So h(n) counts the HCN diagrams that fit inside n's diagram. Pictures of the HUN diagrams for the site.
- Other "useful" sets: replace HCN by superabundant or largely composite numbers and see whether their
  useful numbers also stop.
- What HUN are good for, beyond calendars: block sizes for nested subdivision (arrays, gears, schedules), where
  every highly divisible sub-unit should fit.
