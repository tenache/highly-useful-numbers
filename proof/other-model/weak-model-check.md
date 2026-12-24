# Independent brute-force check by a weaker model (2026-12-24)

A separate model, with no context, wrote and ran a plain sieve up to 10,000,000 (about 50 s), with strict records.
Result: 47 HCN, 23 HNN, 17 HUN up to 10^7. The last HUN in range is 8,648,640 (h = 38).

Compared with our data/run1/hnn.txt: all 23 HNN, their h(n), and the HUN flags are identical.
HCN count and last HCN (8,648,640) match OEIS A002182.

Ties seen in its table (signed margin 0, so HCN but not HNN): 6, 36, 180, 2520, 20160, 45360, 50400, 110880, 221760.
The same program is in study/small_cases.py's spirit; its self-checks: first HCN, HNN and HUN up to 2,000,000, and
"HCN is HUN iff R(n) - h(n) < 0". All passed.
