# Verified finite range, 1 January 2027

**107 double records through at least 553,334,726 decimal digits.**
The largest found has 961 digits. It remains unknown whether the sequence
is finite. The computations are not a formal proof in Lean.

| Quantity | Value |
|---|---:|
| Last support size | 64,000,000 |
| Prime at that index | 1,274,224,957 |
| HCN through that support, including 1 | 130,559,093,671 |
| Extension blocks after support 8,000,000 | 1,939 |
| Largest certified offset in those blocks | 55 |
| Largest observed support width there | 3,441 |
| Most frequent powers needed in one block | 3 |
| Digit lower bound, first verifier | 553,334,726 |
| Digit lower bound, second verifier | 553,363,821 |

The smaller digit bound is reported. The set counted by support can
include numbers longer than that many digits. The 107 earlier records
and the beginning of the search are documented in ../MILLION.md,
README.md and RESULTS.md. The new comparison begins strictly after
8,000,000. LOCAL.md explains why the comparisons exclude every new
candidate. The two partitions share an enumeration algorithm. Their
agreement does not protect against a shared error in the algorithm.

## Reproduce the extension

Use ordinary Python 3 and NumPy from this directory. Run with assertions
enabled. No network connection or administrator rights are needed once
Python and NumPy are present. The original support table is included.
The larger binary streams are generated locally to keep the download
small. Regeneration can take hours. The last two commands check the
coverage and the witnesses. The resulting JSON files are included for
comparison. Use a fresh copy if you want to keep those files unchanged.

```
python -I -B islands.py 400 7990001 16000000
python -I -B islands.py 525 7999991 16000000
python -I -B islands.py 400 15990001 32000000
python -I -B islands.py 525 15999991 32000000
python -I -B islands.py 400 31990001 48000000
python -I -B islands.py 525 31999991 48000000
python -I -B islands.py 400 47990001 64000000
python -I -B islands.py 525 47999991 64000000
python -I -B extension.py --large
python -I -B extension_check.py 64000000
```

## Reproduce the separate tests through eight million

The first two commands reconstruct the HCN table from support 1,000
and compare it with the older global result. The remaining commands
produce and verify the prime-only block bounds and the short-window
frequency test used in the interactive example. Files can be overwritten
when reproducing these experiments.

```
python -I -B islands.py 400 1000 8000000
python -I -B islands_check.py islands_400_1000.bin
python -I -B uniform.py
python -I -B ranges.py 800 24
python -I -B ranges_check.py ranges_800_24.txt
python -I -B chain.py ranges_800_24.txt 40 islands_400_1000.npz -5
python -I -B sale.py chain_ranges_800_24_40_w-5.npz 2
python -I -B residual.py chain_ranges_800_24_40_w-5.npz 24
python -I -B replay.py ranges_800_24.txt chain_ranges_800_24_40_w-5_sale.json 40 islands_400_1000.npz 5
python -I -B cover_degree.py
python -I -B fine.py
python -I -B triple_check.py
```

## Additional checks after generating all streams and tables

The following checks use the 64 million range. PAIR.md gives the
two-power criterion and its measured sharp window. LOCAL.md describes
the reverse-order audit of 71 selected ranges.

```
python -I -B simple.py
python -I -B radius_max.py
python -I -B radius_edge.py
python -I -B reverse.py
```

For the independent asymptotic argument read FAREY.md. Inspect sale,
squareCube and frequentPair near the end of LayerExchange.lean for the
formal prime exchange, including the assumptions it needs.
