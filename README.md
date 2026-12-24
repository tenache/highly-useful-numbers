# Highly useful numbers

- **HCN**, highly composite number: more divisors than any smaller number (OEIS A002182).
- **HNN**, highly nested number: divisible by more HCN than any smaller number (OEIS A181806).
- **HUN**, highly useful number: both.

Question: do HUN go on forever? They come in bursts, with long gaps.

## Files
- `search.py <minutes> <outdir> [workers]`: exact search. Writes `hnn.txt`, `digits.csv` and a log line per batch.
- `check.py <outdir>`: checks a run against OEIS and the first search.
- `first_search.py`: the earlier, slower search (kept because it is independent code for the HNN step).
- `reference/`: OEIS b-files (CC BY-SA 4.0, https://oeis.org) and the first search's output.

`hnn.txt` columns: digits, log10, HCN divisors, HCN missed, 1 if HUN, shape.
Shape `9,5,3` means: the first 9 primes appear at least once, the first 5 at least twice, the first 3 at least three times.
`digits.csv` columns: digits, HCN of that size, how close the best one comes to the record, fewest HCN missed by one.

## Why the search is exact
1. If X <= n < 2X, no HCN above X divides n except n itself.
2. An HNN is the lcm of the HCN dividing it, so only exponents seen in HCN matter.
3. HCN between two consecutive superior HCN have bounded "benefit" (Ramanujan, Nicolas), so they can be listed completely.
4. Old HCN are dropped only while a check shows they divide every candidate; otherwise the run stops with an error.

Logs use floating point, so this is a careful computation, not a formal proof.
