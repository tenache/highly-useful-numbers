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
(filled in below as the runs finish)
