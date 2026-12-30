# hcount2: exact h(n) for every row, banded (how to port it)

Source: `C:\Users\thibbard\AppData\Local\Temp\claude\s\477360607333\scratchpad\plan\agentB\rust_b\src\main.rs`, command
`hcount2 <levels.npy> <out_h.npy> [threads]`. Output is the same as `hcount`: h[j] = #{i ≤ j : row i ≤ row j componentwise}.

**Idea.** Row i divides row j iff c_k(i) ≤ c_k(j) for every level k.
- pm[i][k] = max over i′ ≤ i of c_k(i′) is the running maximum of each level column.
- For row j and level k, first_k(j) is the first row i with pm[i][k] ≥ c_k(j) + 1, found by binary search on the
  nondecreasing column pm[·][k].
- Before that row, no row exceeds c_k(j) at level k.
- So every row i < f(j) := min(j, min_k first_k(j)) divides row j, and only the band [f(j), j] needs the
  componentwise test:

  h[j] = f(j) + #{f(j) ≤ i ≤ j : row i ≤ row j}.

**Code (about 25 lines; reuses `load_levels`, `count_div`, `par_map`):**
```rust
"hcount2" => {
    let rows = load_levels(&a[2]);
    let th: usize = a.get(4).map(|s| s.parse().unwrap()).unwrap_or(2);
    let n = rows.len();
    let mut pm = vec![[0i16; KL]; n];
    let mut cur = [i16::MIN; KL];
    for j in 0..n { for k in 0..KL { cur[k] = cur[k].max(rows[j][k]); } pm[j] = cur; }
    let h = par_map(n, th, 256, |j| {
        let mut f = j;
        for k in 0..KL {
            let v = rows[j][k] + 1;
            let (mut lo, mut hi) = (0usize, n);
            while lo < hi { let mid = (lo + hi) / 2; if pm[mid][k] >= v { hi = mid } else { lo = mid + 1 } }
            if lo < f { f = lo; }
        }
        f as i64 + count_div(&rows[f..=j], &rows[j])
    });
    npy::write_i64_1d(&a[3], &h).unwrap();
}
```

**Checks and cost.**
- 363,962 rows (9,000 digits): 31 s on 2 threads, and the output equals `hcount` exactly.
- 1,064,888 rows (22,002 digits): 569 s on 2 threads. The old `hcount` did not finish in 840 s.
- Memory: one extra copy of the level array (pm).

**Why it is still slowish, and the next step.** The band is set by the most overdue level, often the exponent of 2.
An earlier HCN with a higher power of 2 pushes f(j) far back.
- Speed-up 1: replace the scan with a count over the band of rows that exceed some level, using per-level sorted
  lists.
- Speed-up 2 (simpler): process rows in order and keep, per level k, the list of band rows with c_k above the
  current value.

Not needed below about 30,000 digits.
