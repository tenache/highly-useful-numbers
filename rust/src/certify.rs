//! `hun certify <levels.npy> <h.npy> <lo_digits> <hi_digits> <out.tsv> [threads]`
//!
//! For every h-record n (an HCN dividing more HCN than every smaller HCN) with lo < digits < hi, look for a
//! level swap m = n/P * (added primes), m < n, with gain = #HCN dividing m - #HCN dividing n >= 0: then n is
//! not highly useful. The rows must hold every HCN from 2 up, in order (as `hun gen` writes them), and h
//! must be their exact counts (`hun hcount2`), so every count here is exact.
//!
//! Counting uses Team B's band: every row before f(c) = min_k (first row whose running maximum of c_k
//! exceeds c_k) divides c, so only rows from f(c) on are tested.
//!
//! Families, tried in this order until one has a swap with gain >= 0 (as in `hun squares`):
//!   narrow  next 1-3 primes in line to be squared, plus any of 2, 3, 5 (at least one square)
//!   squares the next 1-3 primes in line to be squared only
//!   active  next-in-line primes at levels 2-5 (Team A), no small primes
//!   full    1-4 primes from the first 15 and the next prime at each level
//! With HUN_EXHAUSTIVE=1 every family is searched in full and the best gain of each is written, in the
//! columns of `hun squares`, so the two can be compared. HUN_EXHAUSTIVE=2 does the same but skips the full
//! family (its columns read 0 and ()), which is most of the time.
use crate::{combos, exponents, levels_of, par_map, primes, tuple, Lev, KL};

pub struct Band<'a> {
    rows: &'a [Lev],
    pm: Vec<Lev>,
}

impl<'a> Band<'a> {
    pub fn new(rows: &'a [Lev]) -> Band<'a> {
        let mut pm = Vec::with_capacity(rows.len());
        let mut cur = [i16::MIN; KL];
        for r in rows {
            for k in 0..KL {
                cur[k] = cur[k].max(r[k]);
            }
            pm.push(cur);
        }
        Band { rows, pm }
    }

    /// f(c): every row before it divides c.
    pub fn first_not_dividing(&self, c: &Lev) -> usize {
        let mut f = self.rows.len();
        for k in 0..KL {
            let v = c[k] + 1;
            let (mut lo, mut hi) = (0usize, f);
            while lo < hi {
                let mid = (lo + hi) / 2;
                if self.pm[mid][k] >= v {
                    hi = mid
                } else {
                    lo = mid + 1
                }
            }
            f = f.min(lo);
        }
        f
    }

    /// How many of rows[..j] divide c.
    pub fn count(&self, c: &Lev, j: usize) -> i64 {
        let mut f = j;
        for k in 0..KL {
            let v = c[k] + 1;
            let (mut lo, mut hi) = (0usize, f);
            while lo < hi {
                let mid = (lo + hi) / 2;
                if self.pm[mid][k] >= v {
                    hi = mid
                } else {
                    lo = mid + 1
                }
            }
            f = f.min(lo);
        }
        let mut n = f as i64;
        for r in &self.rows[f..j] {
            let mut ok = true;
            for k in 0..KL {
                ok &= r[k] <= c[k];
            }
            n += ok as i64;
        }
        n
    }
}

pub fn run(rows: &[Lev], h: &[i64], lo: f64, hi: f64, out_path: &str, threads: usize) {
    let t0 = std::time::Instant::now();
    let ex_mode = std::env::var("HUN_EXHAUSTIVE").unwrap_or_default();
    let exhaustive = ex_mode == "1" || ex_mode == "2";
    let skip_full = ex_mode == "2";
    let np = rows.iter().map(|r| r[0].max(0) as usize).max().unwrap_or(0) + 8;
    let pr = primes(np.max(4000));
    let lpr: Vec<f64> = pr.iter().map(|&p| (p as f64).ln()).collect();
    let mut cl = vec![0.0f64; pr.len() + 1];
    for i in 0..pr.len() {
        cl[i + 1] = cl[i] + lpr[i] / std::f64::consts::LN_10;
    }
    let digits = |r: &Lev| -> f64 { r.iter().map(|&c| cl[c.max(0) as usize]).sum() };
    let band = Band::new(rows);
    let mut best = -1i64;
    let mut rec = Vec::new();
    for j in 0..rows.len() {
        if h[j] > best {
            best = h[j];
            let d = digits(&rows[j]);
            if d > lo && d < hi {
                rec.push((j, d));
            }
        }
    }
    eprintln!("certify: {} records between {lo} and {hi} digits", rec.len());
    let res = par_map(rec.len(), threads, 1, |t| {
        let (j, dg) = rec[t];
        let cn = rows[j];
        let e = exponents(&cn);
        let p = e.len() - 1;
        let lp = lpr[p];
        let lev: Vec<usize> = (1..=(e[0] as usize + 1)).map(|k| e.iter().filter(|&&x| x >= k as i32).count()).collect();
        let s0 = lev[1];
        let hn = h[j];
        let gain_of = |s: &[usize]| -> i64 {
            let mut v = e.clone();
            v[p] -= 1;
            for &q in s {
                v[q] += 1;
            }
            assert!((v[0] as usize) <= KL, "exponent of 2 past {KL} levels: widen KL");
            let c = levels_of(&v);
            band.count(&c, j) - hn
        };
        // best (gain, added primes) of a family; stops at the first gain >= 0 unless exhaustive
        let best_of = |qs: &[usize], need: Option<&[usize]>, rmax: usize| -> (i64, Vec<usize>, usize) {
            let mut b: (i64, Vec<usize>) = (i64::MIN, Vec::new());
            let mut tried = 0usize;
            for r in 1..=rmax {
                let mut cs = Vec::new();
                combos(qs, r, &mut cs);
                for s in cs {
                    if let Some(nd) = need {
                        if !s.iter().any(|q| nd.contains(q)) {
                            continue;
                        }
                    }
                    if s.iter().map(|&q| lpr[q]).sum::<f64>() >= lp {
                        continue;
                    }
                    tried += 1;
                    let g = gain_of(&s);
                    if g > b.0 {
                        b = (g, s);
                        if g >= 0 && !exhaustive {
                            return (b.0, b.1, tried);
                        }
                    }
                }
            }
            (b.0, b.1, tried)
        };
        let sq_q: Vec<usize> = [s0, s0 + 1, s0 + 2].into_iter().filter(|&q| q < p && e[q] == 1).collect();
        let mut nq = sq_q.clone();
        nq.extend([0, 1, 2]);
        nq.sort();
        nq.dedup();
        let mut act_q: Vec<usize> = Vec::new();
        for k in 2..=5usize {
            if k <= lev.len() {
                let c = lev[k - 1];
                for q in [c, c + 1, c + 2] {
                    if q < p && e[q] == (k as i32) - 1 {
                        act_q.push(q);
                    }
                }
            }
        }
        act_q.sort();
        act_q.dedup();
        let mut full_q: Vec<usize> = (0..p.min(15)).collect();
        for k in 2..=lev.len() {
            if lev[k - 1] < p {
                full_q.push(lev[k - 1]);
            }
        }
        full_q.sort();
        full_q.dedup();
        let names = |s: &[usize]| tuple(&s.iter().map(|&q| pr[q]).collect::<Vec<u64>>());
        if exhaustive {
            let f = if skip_full { (0, Vec::new(), 0) } else { best_of(&full_q, None, 4) };
            let n = best_of(&nq, Some(&sq_q), 4);
            let s = best_of(&sq_q, None, 4);
            let a = best_of(&act_q, None, 4);
            let g = |x: &(i64, Vec<usize>, usize)| if x.1.is_empty() { 0 } else { x.0 };
            return format!(
                "{:.4}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}",
                dg, pr[s0], g(&f), names(&f.1), g(&n), names(&n.1), g(&s), names(&s.1), g(&a), names(&a.1)
            );
        }
        let mut tried = 0usize;
        let mut best: (i64, Vec<usize>, &str) = (i64::MIN, Vec::new(), "none");
        for (name, qs, need) in [("narrow", &nq, Some(&sq_q[..])), ("squares", &sq_q, None), ("active", &act_q, None), ("full", &full_q, None)] {
            let r = best_of(qs, need, 4);
            tried += r.2;
            if r.0 > best.0 {
                best = (r.0, r.1, name);
            }
            if best.0 >= 0 {
                break;
            }
        }
        format!("{:.4}\t{}\t{}\t{}\t{}\t{}\t{}", dg, hn + 1, pr[p], best.2, best.0, names(&best.1), tried)
    });
    let header = if exhaustive {
        "digits\tnext_square\tfull_gain\tfull_added\tnarrow_gain\tnarrow_added\tsq_gain\tsq_added\tact_gain\tact_added\n"
    } else {
        "digits\tU\tlargest_prime\tfamily\tgain\tadded\tswaps_tried\n"
    };
    let mut out = String::from(header);
    let mut fails = 0usize;
    for l in &res {
        if !exhaustive && l.split('\t').nth(4).map_or(false, |g| g.parse::<i64>().map_or(true, |g| g < 0)) {
            fails += 1;
        }
        out.push_str(l);
        out.push('\n');
    }
    std::fs::write(out_path, out).unwrap();
    eprintln!("certify: {} records, {} not ruled out, in {:.1}s", rec.len(), fails, t0.elapsed().as_secs_f64());
}
