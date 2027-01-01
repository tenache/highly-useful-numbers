# What if…

Experiments that look at highly useful numbers (HUN) from other angles. The goal here is not a proof: it's
unexpected properties and patterns, and what HUN might be good for, as material for a final site.
Shared data: `common.py` lists every HCN below 10^D with its exponents, h(n) (the number of HCN dividing n) and
the true HUN (`python -I common.py 1990`, a few seconds, cached in `data/`). It reproduces the 107 known HUN.

Each result below names the script that produced it. Run them with `python -I <script>`.

## Findings so far (Mary, 1 January 2027)

**1. Plato's 5040 is the last "perfectly useful" number.** (`mine/perfect.py`)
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

## Ideas not tried yet
- Young's lattice: an HCN's exponents form a partition, and divisibility between such numbers is containment of
  Young diagrams. So h(n) counts the HCN diagrams that fit inside n's diagram. Pictures of the HUN diagrams for the site.
- Other "useful" sets: replace HCN by superabundant or largely composite numbers and see whether their
  useful numbers also stop.
- What HUN are good for, beyond calendars: block sizes for nested subdivision (arrays, gears, schedules), where
  every highly divisible sub-unit should fit.
