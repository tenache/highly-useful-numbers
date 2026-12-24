# Are there only finitely many "highly useful numbers"? A brief for an independent attempt

You are being asked for an **independent** opinion on an open question in elementary number theory. Another model has worked on it already; its findings are below, clearly marked. Please don't simply adopt its view. Check the facts, try both directions (finite and infinite), and say plainly what you can prove, what you only believe, and how confident you are.

## 1. Definitions
- **HCN (highly composite number, OEIS A002182):** n has more divisors than every smaller positive integer. 1, 2, 4, 6, 12, 24, 36, 48, 60, 120, 180, 240, 360, 720, 840, 1260, 1680, 2520, 5040, …
- **h(n) (OEIS A181801):** the number of HCN that divide n.
- **HNN ("highly nested number", OEIS A181806, Vandermast 2010):** h(n) > h(m) for every m < n. 1, 2, 4, 12, 24, 48, 120, 240, 360, 720, 5040, 10080, 15120, 30240, 60480, 151200, 166320, 332640, 665280, 1663200, 1995840, …
- **HUN ("highly useful number"):** a number that is both an HCN and an HNN. 1, 2, 4, 12, 24, 48, 120, 240, 360, 720, 5040, 10080, 15120, 166320, 332640, 665280, …

The names HNN and HUN are ours; the literature has no names for these. 30240 = 2⁵·3³·5·7 is the first HNN that isn't an HCN.

**The question:** are there only finitely many HUN? Equivalently: is there a size beyond which no HCN is also an HNN?

## 2. Facts (certain)
1. **Every HNN is the lcm of the HCN dividing it.** If not, that lcm is smaller and has the same h, contradicting the record.
2. **HNN are infinite.** The lcm of the first k HCN has h ≥ k, so records never stop.
3. **Ramanujan (1915), HCN shape:** n = 2^a₂·3^a₃·…·P^{a_P} with a₂ ≥ a₃ ≥ … ≥ a_P ≥ 1, with no prime skipped, and a_P = 1 except for n = 4 and 36. Exponents sit close to an ideal profile.
4. **Superior HCN (SHCN):** for ε > 0, the number maximising d(n)/n^ε. The exponent of p is ⌊1/(p^ε − 1)⌋. As ε decreases, exponents go up one step at a time, at ε = log(1 + 1/k)/log p. Every HCN lies between two consecutive SHCN, and can be described by small changes to the SHCN exponents. Nicolas measures how far an HCN is from the ideal with a "bénéfice" (benefit).
5. **A136253 (finite, proved):** the HCN divisible by **all** smaller HCN are exactly 1, 2, 4, 12, 24, 720, 5040. This follows from A072938: the HCN whose next HCN is exactly double are 1, 2, 6, 12, 60, 360, 2520 and no others (proof credited to W. Brefeld).

## 3. What has been computed (exact search, 2026-12-24)
- Every HNN and HUN up to **45,798 digits**, which is about 2.3 million HCN and 23,500 HNN.
- **107 HUN**, the largest with **961 digits**. **None between 961 and 45,798 digits.**
- Checks: matches all 153 HNN on OEIS (A181806 b-file), OEIS's first 10,000 HCN, and an earlier independent program up to 2,000 digits. Beyond that there is no outside list to compare with.
- The HUN come in three bursts: **70** (1 to 101 digits), **25** (224 to 298), **12** (866 to 961). Then none.
- **Shortfall** = (HNN record h at that size) − (largest h of any HCN of that size). Every HUN gives 0, but 0 can also be a tie with the earlier record, which is not a HUN. That happens at one size with no HUN, 289 digits. Low points, in Appendix B: 0, 0, 0 at the bursts, then **28 at 4,861 digits**, then at least 608 at 22,881, at least 4,381 at 38,661. From 540 digits on, most sizes have only a lower bound for the shortfall; the low points listed below 6,000 digits are exact. That's enough to show it isn't 0, but the true value may be larger.

Growth up to 45,798 digits (D = number of digits):
| Quantity | Grows like |
|---|---|
| HCN up to D digits | D^1.16 |
| HCN below it that the HNN record **misses** | D^0.40 (768 at 45,000 digits) |
| Fewest HCN missed by an HCN of that size (lower envelope) | roughly D^0.6 to D^0.8, depending on how sizes are grouped |

## 4. The other model's view (a hypothesis, not established)
**Why bursts happen.** At each size there is an ideal exponent for each prime, and it rises in steps. Near a step, that prime is "undecided": some nearby HCN carry the extra copy and some don't. An HCN must be balanced, so it can't carry the extra copies of every undecided prime. The HNN record isn't bound by that, so it can. A burst needs a moment when almost every prime is settled at once. As numbers grow, more primes are undecided at any time, so such moments get rarer and weaker.

**Evidence from what an HCN misses.** Take the HCN of a given size that misses the fewest HCN below it:
| Size | Misses | Why |
|---|---|---|
| 300 digits | 113 | 60 have an extra 3, 27 use a prime it lacks, 14 an extra 2, 12 an extra 5 |
| 1,000 digits | 339 | 128 have an extra 13, 121 an extra 5, 67 an extra 97, 20 use a prime it lacks |
| 2,000 digits | 2,426 | **1,942 have an extra 7**, 360 an extra 2, 58 use a prime it lacks |

The missed HCN lie up to about 600 digits back (median 187 at 2,000 digits). So misses come in blocks, one undecided prime at a time.

**A heuristic score** (the sum over primes of how undecided each one is) was fitted on sizes up to 3,000 digits. On larger sizes it tracked the shortfall only moderately (correlation 0.63, or 0.51 with the trend removed), and it placed the later low points only roughly. Treat it as a hint.

**Bet:** the HUN are finite and the list of 107 is complete, about 85% confidence. There is no proof.

## 5. Suggested proof outline (yours to change)
Show, for all sizes x beyond some X₀:
- **(a)** every HCN of size about x misses at least F(x) of the HCN below it;
- **(b)** some number up to x (not necessarily an HCN) misses fewer than F(x).

Then no HCN past X₀ is an HNN. If X₀ is at most 45,798 digits, the computation finishes the job.

Known difficulty: (a) can fail only if many primes are settled at the same moment. Whether the step points ε = log(1+1/k)/log p for different primes can nearly coincide is a question about how well log p / log q can be approximated. That may need Baker-type bounds on linear forms in logarithms, or may meet open problems (the six/four exponentials theorems appear in the Alaoglu–Erdős work on SHCN). A proof that assumes a standard conjecture would still be worth having, if labelled as such.

## 6. Sources
- OEIS: A002182, A181801, A181806, A136253, A072938, A189394, A025487, A181804.
- Ramanujan, "Highly composite numbers", Proc. London Math. Soc. 1915; the unpublished part was annotated by Nicolas and Robin (Ramanujan J. 1997).
- Alaoglu and Erdős, "On highly composite and similar numbers", Trans. AMS 56 (1944).
- Nicolas, survey on highly composite numbers (1988).
- arXiv 2305.14350: proves only finitely many n with n and d(n) both HCN (A189394), using "large HCN have many primes with exponent 1". A good model for this kind of finiteness argument.
- arXiv 2608.17045: preprint on how exponents change between consecutive HCN. Not checked.
- Fink, "Recursively divisible numbers", J. Number Theory 256 (2024), arXiv 1912.07979. Related idea (splitting repeatedly), not this question.

## 7. Check your understanding (runs in seconds)
```python
import numpy as np
LIMIT = 2_000_000
d = np.zeros(LIMIT + 1, np.int32)
for k in range(1, LIMIT + 1):
    d[k::k] += 1                       # d[n] = number of divisors of n
hcn, best = [], 0
for n in range(1, LIMIT + 1):
    if d[n] > best: best = d[n]; hcn.append(n)
c = np.zeros(LIMIT + 1, np.int32)      # c[n] = number of HCN dividing n
for h in hcn: c[h::h] += 1
hnn, best = [], 0
for n in range(1, LIMIT + 1):
    if c[n] > best: best = c[n]; hnn.append(n)
S = set(hcn)
print("HNN:", hnn)
print("HUN:", [n for n in hnn if n in S])
```
Expected: the HNN and HUN lists in section 1, up to 1995840 and 665280.

## 8. What we'd like back
1. Anything in the literature that settles it or comes close.
2. Errors in sections 2 to 4.
3. Your own view, finite or infinite, with your confidence and reasons.
4. For any proof attempt: each lemma stated precisely, with its proof or marked "unproved". Say which ones could be tested numerically, and how.
5. If you think it's infinite: what mechanism produces new HUN, and where would you expect the next one?

## Appendix: data
Factorisations write p^a for each prime with a > 1, then "every prime p..q" for the primes that appear once.
## A. All 107 HUN (digits | HCN dividing it | HCN below it that it misses | factorisation)
1. 1 | 1 | 0 | 1
2. 1 | 2 | 0 | 2
3. 1 | 3 | 0 | 2^2
4. 2 | 5 | 0 | 2^2 3
5. 2 | 6 | 0 | 2^3 3
6. 2 | 7 | 1 | 2^4 3
7. 3 | 8 | 2 | 2^3 every prime 3..5
8. 3 | 10 | 2 | 2^4 every prime 3..5
9. 3 | 11 | 2 | 2^3 3^2 5
10. 3 | 14 | 0 | 2^4 3^2 5
11. 4 | 19 | 0 | 2^4 3^2 every prime 5..7
12. 5 | 20 | 1 | 2^5 3^2 every prime 5..7
13. 5 | 21 | 1 | 2^4 3^3 every prime 5..7
14. 6 | 25 | 6 | 2^4 3^3 every prime 5..11
15. 6 | 28 | 6 | 2^5 3^3 every prime 5..11
16. 6 | 31 | 6 | 2^6 3^3 every prime 5..11
17. 7 | 38 | 9 | 2^6 3^3 every prime 5..13
18. 8 | 39 | 11 | 2^7 3^3 every prime 5..13
19. 8 | 41 | 10 | 2^5 3^3 5^2 every prime 7..13
20. 8 | 48 | 6 | 2^6 3^3 5^2 every prime 7..13
21. 9 | 57 | 9 | 2^6 3^3 5^2 every prime 7..17
22. 10 | 65 | 5 | 2^6 3^4 5^2 every prime 7..17
23. 11 | 69 | 11 | 2^7 3^3 5^2 every prime 7..19
24. 11 | 77 | 4 | 2^6 3^4 5^2 every prime 7..19
25. 12 | 82 | 9 | 2^6 3^4 5^2 7^2 every prime 11..19
26. 13 | 91 | 8 | 2^7 3^4 5^2 every prime 7..23
27. 13 | 94 | 10 | 2^6 3^4 5^2 7^2 every prime 11..23
28. 14 | 103 | 4 | 2^7 3^4 5^2 7^2 every prime 11..23
29. 14 | 105 | 4 | 2^8 3^4 5^2 7^2 every prime 11..23
30. 15 | 114 | 8 | 2^7 3^4 5^2 7^2 every prime 11..29
31. 15 | 118 | 6 | 2^8 3^4 5^2 7^2 every prime 11..29
32. 17 | 125 | 12 | 2^7 3^4 5^2 7^2 every prime 11..31
33. 17 | 131 | 9 | 2^8 3^4 5^2 7^2 every prime 11..31
34. 17 | 132 | 11 | 2^9 3^4 5^2 7^2 every prime 11..31
35. 17 | 135 | 9 | 2^7 3^4 5^3 7^2 every prime 11..31
36. 19 | 154 | 10 | 2^8 3^4 5^3 7^2 every prime 11..37
37. 19 | 157 | 9 | 2^9 3^4 5^3 7^2 every prime 11..37
38. 21 | 166 | 14 | 2^8 3^4 5^3 7^2 every prime 11..41
39. 21 | 171 | 11 | 2^9 3^4 5^3 7^2 every prime 11..41
40. 23 | 184 | 14 | 2^9 3^4 5^3 7^2 every prime 11..43
41. 23 | 192 | 9 | 2^8 3^5 5^3 7^2 every prime 11..43
42. 25 | 206 | 14 | 2^8 3^5 5^3 7^2 every prime 11..47
43. 31 | 283 | 17 | 2^9 3^5 5^3 7^2 11^2 every prime 13..61
44. 31 | 291 | 13 | 2^10 3^5 5^3 7^2 11^2 every prime 13..61
45. 33 | 305 | 22 | 2^10 3^5 5^3 7^2 11^2 every prime 13..67
46. 38 | 360 | 30 | 2^10 3^5 5^3 7^2 11^2 13^2 every prime 17..73
47. 39 | 376 | 22 | 2^10 3^6 5^3 7^2 11^2 13^2 every prime 17..73
48. 41 | 398 | 26 | 2^10 3^6 5^3 7^2 11^2 13^2 every prime 17..79
49. 42 | 420 | 29 | 2^10 3^6 5^3 7^2 11^2 13^2 every prime 17..83
50. 45 | 463 | 22 | 2^10 3^6 5^4 7^2 11^2 13^2 every prime 17..89
51. 52 | 561 | 23 | 2^10 3^6 5^4 7^3 11^2 13^2 every prime 17..103
52. 54 | 586 | 31 | 2^10 3^6 5^4 7^3 11^2 13^2 every prime 17..107
53. 56 | 611 | 39 | 2^10 3^6 5^4 7^3 11^2 13^2 every prime 17..109
54. 59 | 685 | 19 | 2^10 3^6 5^4 7^3 11^2 13^2 17^2 every prime 19..113
55. 61 | 718 | 20 | 2^10 3^6 5^4 7^3 11^2 13^2 17^2 every prime 19..127
56. 63 | 749 | 24 | 2^10 3^6 5^4 7^3 11^2 13^2 17^2 every prime 19..131
57. 65 | 767 | 26 | 2^10 3^6 5^4 7^3 11^2 13^2 17^2 19^2 every prime 23..131
58. 67 | 800 | 29 | 2^10 3^6 5^4 7^3 11^2 13^2 17^2 19^2 every prime 23..137
59. 69 | 835 | 30 | 2^10 3^6 5^4 7^3 11^2 13^2 17^2 19^2 every prime 23..139
60. 71 | 869 | 32 | 2^10 3^6 5^4 7^3 11^2 13^2 17^2 19^2 every prime 23..149
61. 73 | 904 | 35 | 2^10 3^6 5^4 7^3 11^2 13^2 17^2 19^2 every prime 23..151
62. 74 | 923 | 20 | 2^11 3^6 5^4 7^3 11^2 13^2 17^2 19^2 every prime 23..151
63. 74 | 931 | 18 | 2^12 3^6 5^4 7^3 11^2 13^2 17^2 19^2 every prime 23..151
64. 76 | 955 | 24 | 2^11 3^6 5^4 7^3 11^2 13^2 17^2 19^2 every prime 23..157
65. 76 | 967 | 18 | 2^12 3^6 5^4 7^3 11^2 13^2 17^2 19^2 every prime 23..157
66. 78 | 980 | 35 | 2^11 3^6 5^4 7^3 11^2 13^2 17^2 19^2 every prime 23..163
67. 78 | 996 | 25 | 2^12 3^6 5^4 7^3 11^2 13^2 17^2 19^2 every prime 23..163
68. 81 | 1025 | 33 | 2^12 3^6 5^4 7^3 11^2 13^2 17^2 19^2 every prime 23..167
69. 98 | 1318 | 28 | 2^12 3^7 5^4 7^3 11^2 13^2 17^2 19^2 23^2 every prime 29..199
70. 101 | 1349 | 37 | 2^12 3^7 5^4 7^3 11^2 13^2 17^2 19^2 23^2 every prime 29..211
71. 224 | 4352 | 81 | 2^13 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 every prime 41..479
72. 226 | 4418 | 88 | 2^13 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 every prime 41..487
73. 237 | 4768 | 46 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 every prime 41..509
74. 240 | 4830 | 54 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 every prime 41..521
75. 243 | 4892 | 60 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 every prime 41..523
76. 244 | 4956 | 36 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 every prime 43..523
77. 247 | 5025 | 35 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 every prime 43..541
78. 250 | 5090 | 38 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 every prime 43..547
79. 253 | 5153 | 43 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 every prime 43..557
80. 254 | 5177 | 59 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 43^2 every prime 47..557
81. 255 | 5207 | 57 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 every prime 43..563
82. 257 | 5244 | 60 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 43^2 every prime 47..563
83. 258 | 5260 | 74 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 every prime 43..569
84. 260 | 5312 | 62 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 43^2 every prime 47..569
85. 262 | 5380 | 59 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 43^2 every prime 47..571
86. 265 | 5445 | 62 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 43^2 every prime 47..577
87. 268 | 5522 | 57 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 43^2 every prime 47..587
88. 271 | 5590 | 60 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 43^2 every prime 47..593
89. 274 | 5657 | 62 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 43^2 every prime 47..599
90. 276 | 5724 | 59 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 43^2 every prime 47..601
91. 279 | 5784 | 60 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 43^2 every prime 47..607
92. 282 | 5833 | 68 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 43^2 every prime 47..613
93. 292 | 6025 | 88 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 43^2 47^2 every prime 53..631
94. 295 | 6082 | 92 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 43^2 47^2 every prime 53..641
95. 298 | 6139 | 94 | 2^14 3^8 5^5 7^4 11^3 13^3 17^2 19^2 23^2 29^2 31^2 37^2 41^2 43^2 47^2 every prime 53..643
96. 866 | 22239 | 133 | 2^16 3^10 5^6 7^5 11^4 13^3 17^3 19^3 23^3 29^2 31^2 37^2 41^2 43^2 47^2 53^2 59^2 61^2 67^2 71^2 73^2 79^2 83^2 every prime 89..1931
97. 869 | 22342 | 140 | 2^16 3^10 5^6 7^5 11^4 13^3 17^3 19^3 23^3 29^2 31^2 37^2 41^2 43^2 47^2 53^2 59^2 61^2 67^2 71^2 73^2 79^2 83^2 every prime 89..1933
98. 918 | 23946 | 103 | 2^16 3^10 5^6 7^5 11^4 13^3 17^3 19^3 23^3 29^2 31^2 37^2 41^2 43^2 47^2 53^2 59^2 61^2 67^2 71^2 73^2 79^2 83^2 89^2 every prime 97..2039
99. 921 | 24048 | 102 | 2^16 3^10 5^6 7^5 11^4 13^3 17^3 19^3 23^3 29^2 31^2 37^2 41^2 43^2 47^2 53^2 59^2 61^2 67^2 71^2 73^2 79^2 83^2 89^2 every prime 97..2053
100. 924 | 24146 | 105 | 2^16 3^10 5^6 7^5 11^4 13^3 17^3 19^3 23^3 29^2 31^2 37^2 41^2 43^2 47^2 53^2 59^2 61^2 67^2 71^2 73^2 79^2 83^2 89^2 every prime 97..2063
101. 928 | 24244 | 103 | 2^16 3^10 5^6 7^5 11^4 13^3 17^3 19^3 23^3 29^2 31^2 37^2 41^2 43^2 47^2 53^2 59^2 61^2 67^2 71^2 73^2 79^2 83^2 89^2 every prime 97..2069
102. 931 | 24334 | 109 | 2^16 3^10 5^6 7^5 11^4 13^3 17^3 19^3 23^3 29^2 31^2 37^2 41^2 43^2 47^2 53^2 59^2 61^2 67^2 71^2 73^2 79^2 83^2 89^2 every prime 97..2081
103. 934 | 24424 | 115 | 2^16 3^10 5^6 7^5 11^4 13^3 17^3 19^3 23^3 29^2 31^2 37^2 41^2 43^2 47^2 53^2 59^2 61^2 67^2 71^2 73^2 79^2 83^2 89^2 every prime 97..2083
104. 938 | 24514 | 121 | 2^16 3^10 5^6 7^5 11^4 13^3 17^3 19^3 23^3 29^2 31^2 37^2 41^2 43^2 47^2 53^2 59^2 61^2 67^2 71^2 73^2 79^2 83^2 89^2 every prime 97..2087
105. 941 | 24604 | 127 | 2^16 3^10 5^6 7^5 11^4 13^3 17^3 19^3 23^3 29^2 31^2 37^2 41^2 43^2 47^2 53^2 59^2 61^2 67^2 71^2 73^2 79^2 83^2 89^2 every prime 97..2089
106. 958 | 25120 | 121 | 2^17 3^10 5^6 7^5 11^4 13^3 17^3 19^3 23^3 29^2 31^2 37^2 41^2 43^2 47^2 53^2 59^2 61^2 67^2 71^2 73^2 79^2 83^2 89^2 every prime 97..2131
107. 961 | 25209 | 133 | 2^17 3^10 5^6 7^5 11^4 13^3 17^3 19^3 23^3 29^2 31^2 37^2 41^2 43^2 47^2 53^2 59^2 61^2 67^2 71^2 73^2 79^2 83^2 89^2 every prime 97..2137

## B. Lowest shortfall per stretch (record h minus best HCN h; ">=" = lower bound). The small values at 103, 300 and 964 digits sit just after a burst.
1-101 digits: 0 at 1 digits
102-223 digits: 3 at 103 digits
224-298 digits: 0 at 224 digits
299-865 digits: 15 at 300 digits
866-961 digits: 0 at 866 digits
962-1999 digits: 10 at 964 digits
2000-3999 digits: 745 at 2758 digits
4000-5999 digits: 28 at 4861 digits
6000-11999 digits: >= 1344 at 7156 digits
12000-19999 digits: >= 2203 at 19346 digits
20000-25999 digits: >= 608 at 22881 digits
26000-33999 digits: >= 9725 at 26473 digits
34000-40999 digits: >= 4381 at 38661 digits
41000-45798 digits: >= 5501 at 42619 digits
