# Night 4 (30 December 2026, 05:20–08:40): report

Thomas asked: build what can be built in Rust, since it is faster. Laptop until 9 am.

## 1. What happened to night 3
- The laptop crashed at 03:20 (Windows: "restarted without shutting down cleanly", event 41).
- The first queue (10,000–200,000 digits) and the sweep to 500,000 digits had finished; the 700,000-digit sweep
  was running on 18 threads.
- Rerun alone on 8 threads, that job peaked at **49.7 GB, leaving 0.2 GB free** (`night3/mem_rerun.log`). So the
  crash was almost certainly the laptop running out of memory.
- Nothing from night 3 had been committed. It is all committed and pushed now.

## 2. Rust: what was built
| Change | Check |
|---|---|
| Merged the teams' copies of `hun` (they lived in a temp folder): 32 levels, `hcount2` (Team B), `spectrum`, `HUN_GAP`, `HUN_DRANGE`, active family in `squares` (Team A) | `gen`, `hcount` identical to 3,000 digits; `hcount2` = `hcount`; `squares` identical; `spectrum` identical to Team A's on 88 aggregate rows |
| **Lean generator**: a front keeps only the live exponent changes (a compacted linked list), not every intermediate front | byte-identical output; peak memory at 300,000 digits **12.46 GB → 0.24 GB**; 1,000,000 digits now runs in 0.8 GB |
| **`hun certify`**: exact level-swap certificate for every h-record in a digit range (band counting) | on 614 records to 3,003 digits, every family's best gain and swap equals `squares` |
| **`hun estep`**: Team B's counting step (\|Loss\|, \|E\|, \|F\|, best S, margin) on every pure step | reproduces every figure of Team B's Python on their data to 22,002 digits |
| `night4/guard.ps1`: runs a job, logs peak memory, kills it below 6 GB free or at 08:40 | used for every job tonight |

## 3. Results
### 3.1 The jobs night 3 lost, and larger sweeps (`queue.log`)
| Job | HCN in zone | Full family fails | Active fails | Narrow fails | Time, peak memory |
|---|---|---|---|---|---|
| Sweep 700,000 (rerun, 8 threads, old generator) | 233 | 0 | 2 | 1 | 49.7 GB |
| Sweep 1,000,000 | 191 | 0 | 0 | 1 | 73 s, 0.82 GB |
| Sweep 1,500,000 | 252 | 0 | 2 (+8 unsure) | 0 | 70 s, 1.13 GB |
| Sweep 2,000,000 | 248 | 0 | 1 (+7 unsure) | 1 | 188 s, 1.45 GB |
| **Zone 100,000–101,800** | **103,442** | **0** | **2,423 (2.3%)** | **0** | 338 s, 0.31 GB |

- **The full family rules out every HCN tested, up to 2,000,000 digits.**
- In the 100,000-digit zone the active-failure share is flat: 2.0–2.9% in every 150-digit stretch (worst gain −9 to −13).
  So the large swings between night 3's single zones (0.4% at 30k, 10.1% at 40k, 8.6% at 160k) are not clustering
  inside a zone at this scale: they vary from one size to another.

- **Zone 150,000–152,200** (239,158 HCN): full family fails 0; active 462 (0.19%); narrow 1,420. 2,037 s, 0.48 GB.

### 3.4 γ, measured to 2,000,000 digits (`gamma/`, Team A's own `analyse_agg.py`)
Team A's 42 sizes (1,000–260,000 digits) plus 10 new ones from 300,000 to 2,000,000 digits, same windows
(D to D+120), same code (checked identical to Team A's build).

| Fitted from | γ (median B) | γ (90th percentile) | γ (largest B) | Team A, to 260,000 (median) |
|---|---|---|---|---|
| 1,000 digits | **0.211 ± 0.010** | 0.221 ± 0.010 | 0.225 ± 0.010 | 0.229 ± 0.014 |
| 10,030 digits | 0.200 ± 0.019 | 0.205 ± 0.019 | 0.207 ± 0.019 | 0.231 ± 0.028 |
| 34,000 digits | 0.194 ± 0.032 | 0.198 ± 0.032 | 0.199 ± 0.032 | 0.229 ± 0.050 |

- **γ is lower than Team A measured and drifts down as the fit starts further out: well below θ/2 = 0.29**, the
  bound under which RH settles C3 (Proposition G). Even the upper envelope (largest B) is 0.225.
- It is now slightly below Nicolas's expected 0.227. With ±0.01–0.03 this is not yet a disagreement.
- The median level-2 reach goes from y^0.633 (all sizes) to y^0.505 (from 34,000 digits): toward RH's gap scale y^0.5.

### 3.2 The certificate, extended past Team B's 22,001 digits (`cert_*.tsv`, `certify.log`)
- Exact data to 30,000 digits: 1,465,781 HCN. Equal to Team B's on all 1,064,888 shared rows (levels and h).
- **Every h-record from 962 to 30,000 digits is ruled out by a level swap**: Team B's 5,104 to 22,001 again, now
  by direct swaps instead of their inheritance argument, plus all 1,730 from 21,900 to 30,000.

### 3.3 Team B's counting step past 22,001 digits (`estep_22001_30000.tsv`)
- 1,645 pure steps; |E| ≤ 8 (mean 0.17); **margin |A_S| + |F| − |E| ≥ 10 and Δ_S ≥ 0 on every step.**
- At the 126 steps where Loss grows, the smallest Δ_S is 875, against 5,427 in Team B's 15,000–22,001 band. The
  minimum does not grow steadily with size.
