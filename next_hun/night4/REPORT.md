# Night 4 (30 December 2026, 05:20–08:40): report

Thomas asked: build what can be built in Rust, since it is faster. Laptop until 9 am.

## Summary
- **Night 3's crash was the laptop running out of memory** (one job alone peaked at 49.7 GB). The generator now
  keeps only what it needs: same output, about 50 times less memory, and 1,000,000 digits runs in 0.8 GB.
- **Every h-record from 962 to 95,900 digits (19,556) is ruled out by a level swap**, with exact data from 2 up.
  Team B had 22,001. New Rust commands `certify` and `estep`; every record to 70,000 digits also rechecked by
  brute force in Python, and samples past it, with no mismatch (section 3.2).
- **Team B's open counting step holds on every pure step from 22,001 to 95,900 digits** (14,084 steps, margin ≥ 10).
- **γ to 2,000,000 digits: 0.211 ± 0.010**, lower than Team A's 0.229 and drifting down, far below the 0.29 that RH
  needs.
- **C3 holds at 175 of the 176 level-2 resets from 9,000 to 95,900 digits. The one failure is at the reset that
  squares 1129, where the maximal prime gap of 22 begins** (1129 → 1151), right after a run of squares had worn the
  gain down. The small primes still rescue that record. At the next maximal gap (34, after 1327, near 94,000
  digits) a cube of 53 carries the swap and C3 holds.
- **R1b (jump form) holds four times further out**: every jump costing ≤ 0.2·B is taken (2,175 steps).
- **A prime gap 19 times the natural size breaks the small-prime-free swaps** for up to 97% of records while it is
  crossed (no effect in the real world): the first direct look at why Proposition G needs a gap bound.
- **The full swap family rules out every HCN tested, in zones and sweeps up to 2,000,000 digits.**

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
| **Zone 150,000–152,200** | **239,158** | **0** | **462 (0.19%)** | 1,420 | 2,037 s, 0.48 GB |
| **Zone 250,000–252,800** | **224,996** | **0** | **3,061 (1.36%)** | 493 | 1,546 s, 0.40 GB |
| **Zone 400,000–403,500** | **302,673** | **0** | **5,042 (1.67%)** | 0 | 3,136 s, 0.62 GB |

- **The full family rules out every HCN tested, up to 2,000,000 digits.**
- In the 100,000-digit zone the active-failure share is flat: 2.0–2.9% in every 150-digit stretch (worst gain −9 to −13).
  So the large swings between night 3's single zones (0.4% at 30k, 10.1% at 40k, 8.6% at 160k) are not clustering
  inside a zone at this scale: they vary from one size to another (2.3% at 100,000, 0.19% at 150,000, 1.36% at 250,000, 1.67% at 400,000).

### 3.2 The certificate, extended past Team B's 22,001 digits (`cert_*.tsv`, `certify.log`)
- Exact data to 50,000 digits (`hun gen`, `hun hcount2`). To 30,000 digits (1,465,781 HCN) it equals Team B's
  data on all 1,064,888 shared rows (levels and h).
- **Every h-record from 962 to 95,900 digits (19,556 records) is ruled out by a level swap**:
  - Team B's 5,104 to 22,001 again, now by direct swaps instead of their inheritance argument;
  - 1,730 from 21,900 to 30,000, 3,957 from 29,900 to 50,000 and 3,952 from 49,900 to 70,000, all by the narrow
    family.
  - 3,617 from 69,900 to 89,100 (`fill86.sh`) and 1,298 from 89,000 to 95,900 (`window96.sh`), all by the narrow
    family. Exact h for every row to 96,000 digits (5,229,690 HCN): the window's rows from 86,000 digits on, joined
    with a count from 70,000 to 86,000.
  - **Rechecked by brute force** (`verify_sample.py`: numpy, no band trick, no Rust; recounts h(n), rebuilds m from
    the listed swap, checks m < n and the gain): all 5,082 records 962–21,900, 1,730 records 21,900–30,000 and
    3,957 records 29,900–50,000 and 3,952 records 49,900–70,000 match, no mismatch; and a sample of 40 in
    89,000–95,900 (whose brute-force h also equals the window's h) and of 60 in 69,900–89,100.
- **Margins** (best swap per record, `cert_ex_962_50000.tsv`, `HUN_EXHAUSTIVE=2`):

| Band (digits) | Records | Smallest best narrow gain | Smallest best of narrow, squares, active |
|---|---|---|---|
| 962–5,200 | 1,216 | −27 (4 records need the full family) | −27 |
| 5,200–9,000 | 998 | 528 | 528 |
| 9,000–15,000 | 1,357 | 2,744 | 2,744 |
| 15,000–22,001 | 1,533 | 2,001 | 5,316 |
| 22,001–30,000 | 1,708 | 766 | 766 |
| 30,000–40,000 | 2,096 | 13,589 | 23,797 |
| 40,000–50,000 | 1,840 | 2,944 | 18,992 |
| 50,000–60,000 | 1,981 | 1,383 | 8,617 |
| 60,000–70,000 | 1,951 | 246 (64,865 digits, gap of 18 after 1069) | 710 (69,890, the gap after 1129) |

- The tightest spot past 5,200 digits is at 23,039 digits, just before 593 is squared: the best narrow swap
  (add 3, 5, 593) gains 766, and `estep`'s best level set S = {2, 10, 15} has Δ_S = 766 too (the two tools agree).
  The gain then grows along the next pure steps (782, 803, 819), as inheritance says.

### 3.3 Team B's counting step past 22,001 digits (`estep_*.tsv`)
**On every pure step from 22,001 to 70,000 digits (9,289 steps), margin |A_S| + |F| − |E| ≥ 10 and Δ_S ≥ 0**, so
Corollary A rules out each n' with the same S as n.

| Band (digits) | Pure steps | Largest \|E\| | Steps where Loss grows | Min margin there | Min Δ_S there |
|---|---|---|---|---|---|
| 15,000–22,001 (Team B) | 1,492 | 13 | 67 | 26 | 5,427 |
| 22,001–30,000 | 1,645 | 8 | 126 | 10 | 875 |
| 29,900–35,000 | 1,015 | 19 | 38 | 39 | 33,203 |
| 35,000–40,000 | 992 | 24 | 48 | 28 | 39,380 |
| 40,000–45,000 | 980 | 36 | 62 | 23 | 66,957 |
| 45,000–50,000 | 813 | 26 | 17 | 38 | 27,640 |
| 49,900–55,000 | 997 | 8 | 16 | 39 | 12,981 |
| 55,000–60,000 | 968 | 8 | 25 | 25 | 14,743 |
| 60,000–65,000 | 959 | 5 | 28 | 26 | 37,894 |
| 65,000–70,000 | 956 | 10 | 59 | 32 | 4,649 |

- The largest |E| creeps up (13 → 36) but stays far below the margin; mean |E| stays 0.17.
- The dip to Δ_S = 875 at 22,001–30,000 is a single low point; it is back above 18,000 after.

- 69,900–89,100 digits: 3,548 pure steps, margin ≥ 41, Δ_S ≥ 21,501, |E| ≤ 17.
- 89,000–95,900 digits: 1,284 pure steps, margin ≥ 63, Δ_S ≥ 99,724, |E| ≤ 5.
- **In all, 14,084 pure steps from 22,001 to 95,900 digits, every one with margin ≥ 10.**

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

### 3.5 C3 at level-2 resets, to 50,000 digits (`c3_50000.txt`, `c3_resets.py`)
- 152 level-2 resets from 962 to 50,000 digits (Team B had 88 to 22,001; this count agrees there).
- **C3 with Team A's active family (next-in-line primes at levels 2–5, no small primes) fails at 10 resets, all
  below 9,000 digits** (9 of 30 in 962–5,200, 1 of 9 in 5,200–9,000). **It holds at all 113 resets from 9,000 to
  50,000 digits.**
- At the other records the active family fails 2.4% of the time.
- The gap after the last squared prime does not predict the failures (AUC 0.55, permutation p = 0.60), as Team B
  found on 88 resets. It matters for the proof (Proposition G), not for what happens at these sizes.

- **To 70,000 digits** (`c3_70000.txt`): 180 resets; the active family fails at 11. Past 9,000 digits it fails
  once, at 69,889.9 digits, **the reset that squares 1129, where the maximal prime gap of 22 begins (1129 → 1151;
  natural gaps there are about 7)**. Best active swap: −135 (adding 149); the square of 1151 alone: −254. The small
  primes rescue the record (2, 5, 1151: +710), and the active gain then climbs by about 1 per record.
- **The mechanism, visible in the resets before it:** past about 67,000 digits the best active swap is just the next
  square, and its gain shrinks reset by reset along the run of squares (1091 → 1129: 6,006, 5,047, 3,179, 1,763,
  1,415, 807, 575, 413). A long gap at the end of a run then leaves nothing: −135.
- **The other tight spots also sit at large gaps:** the gap of 14 after 839 left an active gain of only 16
  (42,331 digits); the gap of 18 after 1069 gives the tightest narrow gain past 60,000 digits (246, at 64,865).
- **To 95,900 digits** (`c3_96000.txt`): 216 resets; failures stay at 11 (the 10 below 9,000, and 1129). From
  9,000 digits on, C3 holds at 175 of 176. Gap alone: AUC 0.58, p = 0.38.
- **The next maximal gap, 34 after 1327, does not break C3** (`window96.txt`). Its reset (94,367.5 digits) has
  best active gain 166,907, from a cube: 53 is next in line at level 3 (swap adds 53 and 1361). Even the square of
  1361 alone gains 1,351. At 1129 no higher level offered a lead (past 67,000 digits the best active swap was a
  bare square), and that is when the gap won. This is Team B's Lemma D in action: a swap only wins HCN that lead
  n at one of its levels, so C3 at a large gap needs a lead at some level (R1).
- So gaps matter together with where the record sits in a run of squares, which is why the gap alone predicts
  little across all resets (AUC 0.59, p = 0.34 on 180). This is Proposition G's gap dependence, seen in the real
  primes, and the same effect as the gap-130 world (3.7).

### 3.6 R1b, the synthetic-gap test, four times further out (`gap/`, `gap.sh`)
Team A removed the primes after 271 (5,200–13,500 digits). Here: the primes after 997, up to 1030, 1060 or 1090
(next prime 1031, 1061, 1091: gaps 34, 64, 94, where natural gaps are about 7), over 57,000–70,500 digits, plus
an unmodified control. While y is in the gap, carrying q'² is a pure jump of cost ε·ln(q'/y).

**Steps where some HCN carries q'², by the jump's cost:**

| Cost of the jump | Gap 34 | Gap 64 | Gap 94 | No gap |
|---|---|---|---|---|
| ≤ 0.1·B | 100% (356 steps) | 100% (335) | 100% (388) | 100% (2,302) |
| 0.1–0.2·B | 100% (317) | 100% (362) | 100% (417) | 100% (10) |
| 0.2–0.3·B | — | 94% (444) | 100% (240) | — |
| 0.3–0.4·B | — | 15% (119) | 49% (470) | — |
| ≥ 0.4·B | — | — | 0% (371) | — |

- **HCN jump a gap up to 13 times the natural size every time the jump costs at most 0.2·B (2,175 steps)**, the same
  allocation constant Team A found at a quarter of the size. The first HCN carrying q'² comes at 0.20, 0.32 and
  0.39·B (Team A: 0.30–0.52).
- So R1b in jump form ("the chain uses every jump of cost ≤ c·B", c ≈ 0.2) holds at this size too.

### 3.7 Does a highly useful number appear in a world with a prime gap? (`gapworld/`, `gapworld.sh`)
Three worlds, each with every HCN to 13,500 digits and exact h: the real one, gap 60 (primes 272–330 removed)
and gap 130 (272–400, about 19 times the natural gap). Team A tested gap 60 to 9,300 digits with `squares`.
- **Check:** records from 5,000 to 9,300 digits: 1,114 in the gap-60 world and 1,156 in the real one, exactly
  Team A's. (HCN counts to 9,300 digits are 22–52 lower than theirs, probably because Team A also counted the HCN
  past 9,300 digits up to the next superior HCN.)
- **Every record from 5,000 to 13,400 digits is ruled out in all three worlds** (2,100, 2,056 and 2,058 records).
- **Without the small primes, the large gap shows.** Share of records whose best active swap fails:

| Digits | Real world | Gap 60 | Gap 130 |
|---|---|---|---|
| 6,500–7,000 | 0% | 7% | 13% |
| 7,000–7,500 | 77% | 8% | 2% |
| 8,000–8,500 | 0% | 0% | 44% |
| 8,500–9,000 | 0% | 0% | **97%** |
| 9,500–10,000 | 0% | 0% | 67% |
| 10,000–10,500 | 0% | 0% | 78% |
| all other 500-digit bands from 5,500 | 0% | 0% | 0% |

- So at this size the small primes 2, 3, 5 still rescue every record, as Team A said. But in the gap-130 world the
  small-prime-free swaps fail for most records while y crosses the gap. **Once the small primes freeze (Team A's
  freezing lemma), a large enough prime gap would leave records with no active swap: this is why Proposition G
  needs a bound on prime gaps**, and it is the first direct look at it.
- Full table: `gapworld/result.txt`.

## 4. Next steps (suggested)
1. **Look at the 1129 reset closely**: which HCN does the best active swap lose and win there, and why no level 3–5
   lead exists from 67,000 digits on (Lemma D). This is C3's open case in the real primes, and a concrete target
   for R1 (a lead at some level).
2. **Extend the certificate past 96,000 digits** (`hcount2` reusing `data/h96000.npy`: roughly 20 minutes per 10,000
   digits on 22 threads at this size, growing).
3. **Freeze the small primes** in the gap worlds (the active family at larger sizes): the asymptotic test of C3's
   gap dependence that Team A asked for. The 1129 reset suggests real gaps already reach it.
4. **Write Theorem A and the certificate method up** for Lean (Team B's sketches, `certify`'s swap per record).

## 5. Files
- Code: `rust/src/` (`certify.rs`, `estep.rs`, the lean `gen.rs`), branch `next-hun-search`.
- Data kept on this computer only (ignored by git, rebuilt by `hun gen` / `hcount2`): `night4/data/` (about 1 GB).
- Scripts: `guard.ps1`, `queue.sh`, `certify.sh`, `gamma.sh`, `gap.sh`, `gapworld.sh`, `window96.sh`,
  `c3_resets.py`, `verify_sample.py`, `window96.py`.
