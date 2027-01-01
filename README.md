# Highly useful numbers

- **HCN**, highly composite number: more divisors than any smaller number (OEIS A002182).
- **HNN**, highly nested number: divisible by more HCN than any smaller number (OEIS A181806).
- **HUN**, highly useful number: both.

Question: do HUN go on forever? They come in bursts, with long gaps.

To explain anything here to Thomas, use the tree language in `study/tree_language.md`.

## Files
- `search.py <minutes> <outdir> [workers]`: exact search. Writes `hnn.txt`, `digits.csv` and a log line per batch.
- `check.py <outdir>`: checks a run against OEIS and the first search.
- `first_search.py`: the earlier, slower search (kept because it is independent code for the HNN step).
- `reference/`: OEIS b-files (CC BY-SA 4.0, https://oeis.org) and the first search's output.
- `avance_2027/`: the exact 107-HUN calculation through 1,000,000 digits (`MILLION.md`), and the layer certificates that extend it: **no other HUN through 61,506,596 digits** (`avance_2027/layers/RESULTS.md`). To recheck it: in `avance_2027/`, the supports below 10,000 primes with `python -I -B million.py`, `cover.py`, `audit_million.py`, `lcm_bridge.py` (`MILLION.md`); then in `avance_2027/layers/`, `python -I -B fast.py 8000000`, `scan.py 8000000`, `verify.py 8000000` (`layers/README.md`; logs `*_8000000.log`). `verify.py` alone checks the certificates against the stored HCN table, not the table itself. Not committed because of their size: the `islands_*` and `chain_*` files (about 160 MB) of the January extension to 553,334,726 digits (`layers/CHECKPOINT.md`). `islands.py` can regenerate them (hours); nobody has rerun that extension from this repo yet.

`hnn.txt` columns: digits, log10, HCN divisors, HCN missed, 1 if HUN, shape.
Shape `9,5,3` means: the first 9 primes appear at least once, the first 5 at least twice, the first 3 at least three times.
`digits.csv` columns: digits, HCN of that size, how close the best one comes to the record, fewest HCN missed by one.

## Why the search is exact
1. If X <= n < 2X, no HCN above X divides n except n itself.
2. An HNN is the lcm of the HCN dividing it, so only exponents seen in HCN matter.
3. HCN between two consecutive superior HCN have bounded "benefit" (Ramanujan, Nicolas), so they can be listed completely.
4. Old HCN are dropped only while a check shows they divide every candidate; otherwise the run stops with an error.

Logs use floating point, so this is a careful computation, not a formal proof.

## The Lean proof
`hunlean/Hunlean/HunV2.lean` proves: **if** the level-swap conjecture holds, there are finitely many HUN, all below 10^961.
The conjecture is its only `sorry`, and it is an open question. `lake build` in `hunlean/` checks it.

## Credits
- **Tyler Wildberger and Anugya Sood**: our proof of Ramanujan's theorem on the shape of HCN (a larger prime never appears more
  often than a smaller one) is adapted from their [Erdős Problem 381 formalization](https://github.com/TWildberger/jsp-000315-erdos381),
  registered on Palomar as PALOMAR-2026-12-21-000089. Apache-2.0; their licence and citation file are in `third_party/jsp-000315-erdos381/`.
- **OEIS** (https://oeis.org, CC BY-SA 4.0): the b-files in `reference/`. A181806 is by Matthew Vandermast.
