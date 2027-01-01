"""Write the checked-range note from both local verification reports."""
from pathlib import Path
import json
here=Path(__file__).resolve().parent
K=max(k for k in (16000000,32000000,64000000) if (here/f'checked_{k}.json').exists())
d=json.loads((here/f'extension_{K}.json').read_text())['summary']
a=json.loads((here/f'checked_{K}.json').read_text())
assert K==d['support']==a['through'] and d['hcn']==a['total'] and d['blocks']==a['blocks']
assert d['digits']<=a['independent_digits']
extra='' if K==16000000 else """python -I -B islands.py 400 15990001 32000000
python -I -B islands.py 525 15999991 32000000
"""
args='' if K==16000000 else ' --full'
if K==64000000:
    extra+="""python -I -B islands.py 400 31990001 48000000
python -I -B islands.py 525 31999991 48000000
python -I -B islands.py 400 47990001 64000000
python -I -B islands.py 525 47999991 64000000
"""
    args=' --large'
note=f"""# Verified finite range, 1 January 2027

**107 double records through at least {d['digits']:,} decimal digits.**
The largest found has 961 digits. It remains unknown whether the sequence
is finite. The computations are not a formal proof in Lean.

| Quantity | Value |
|---|---:|
| Last support size | {K:,} |
| Prime at that index | {d['prime']:,} |
| HCN through that support, including 1 | {d['hcn']:,} |
| Extension blocks after support 8,000,000 | {d['blocks']:,} |
| Largest certified offset in those blocks | {d['max_offset']} |
| Largest observed support width there | {d['max_width']:,} |
| Most frequent powers needed in one block | {d['max_powers']} |
| Digit lower bound, first verifier | {d['digits']:,} |
| Digit lower bound, second verifier | {a['independent_digits']:,} |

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
{extra}python -I -B extension.py{args}
python -I -B extension_check.py {K}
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
"""
(here/'CHECKPOINT.md').write_text(note,encoding='utf-8')
print(note[:200])
