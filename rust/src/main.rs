//! hun: fast kernels for highly composite numbers (HCN) and their HCN divisors.
//!
//! An HCN is stored by its levels: c_k = how many primes have exponent >= k (k = 1..32).
//! For HCN a and b, a divides b exactly when every level of a is <= the same level of b.
//!
//!   hun hcount  <levels.npy> <out_h.npy> [threads]
//!       h[j] = how many table rows i <= j divide row j (the table starts at 2, so U = h + 1).
//!   hun hcount2 <levels.npy> <out_h.npy> [threads] [prev_levels.npy prev_h.npy]
//!       The same h, exact and much faster (Team B): every row before f(j) = min_k (first row whose running
//!       maximum of c_k exceeds c_k(j)) divides row j, so only the band [f(j), j] is scanned. With a previous
//!       run's levels and h (a prefix of these rows, checked), only the new rows are counted.
//!   hun squares <levels.npy> <h.npy> <dg.npy> <out.tsv> [threads]
//!       For every h-record past 961 digits, the best level swap of three kinds (as squares.py):
//!       full (1-4 added primes from the first 15 and the next prime at each level), narrow (next 1-3
//!       primes in line to be squared plus any of 2, 3, 5), squares only, and active (Team A: the next 1-3
//!       primes in line at levels 2-5, no small primes). HUN_DRANGE="lo,hi" limits the records' digits.
//!   hun gen <digits> <limit> <out_levels.npy> [threads]
//!       Every HCN from 2 up to the superior HCN past <digits> digits, by the generator in gen.rs.
//!   hun probe <D> <back> <zone> <threads> <out_prefix> [limit]
//!       Every HCN between D-back and D+zone digits; for each HCN in the zone [D, D+zone], the best
//!       level swap of three families (full, active = next-in-line primes at levels 2-4 only, narrow),
//!       counted over the window, and how often 2, 3, 5, 7, 11 deviate from the superior HCN's exponent.
//!   hun certify <levels.npy> <h.npy> <lo> <hi> <out.tsv> [threads]
//!       For every h-record between lo and hi digits, a level swap with gain >= 0 (see certify.rs).
//!   hun estep <levels.npy> <h.npy> <lo> <hi> <out.tsv> [threads]
//!       Team B's counting step on every pure step between records: |Loss|, |E|, |F| (see estep.rs).
//!   hun spectrum <lo> <hi> <threads> <out> [limit]
//!       Team A: the benefit spectrum of every HCN between lo and hi digits (one line each), or with an
//!       out path ending in .agg one line per superior step (largest and median benefit, level-2 spend, ...).
//!   HUN_GAP="lo,hi" (any command): the primes in [lo, hi] are dropped, a synthetic prime gap (Team A).
mod certify;
mod estep;
mod gen;
mod npy;
mod probe;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::time::Instant;

const KL: usize = 32;
type Lev = [i16; KL];

fn load_levels(path: &str) -> Vec<Lev> {
    let (v, rows, cols) = npy::read_i16_2d(path).expect("read levels");
    assert!(cols <= KL, "more than {KL} levels");
    (0..rows)
        .map(|r| {
            let mut a = [0i16; KL];
            a[..cols].copy_from_slice(&v[r * cols..(r + 1) * cols]);
            a
        })
        .collect()
}

#[inline(always)]
fn divides(a: &Lev, b: &Lev) -> bool {
    let mut ok = true;
    for k in 0..KL {
        ok &= a[k] <= b[k];
    }
    ok
}

/// How many rows divide c.
fn count_div(rows: &[Lev], c: &Lev) -> i64 {
    let mut n = 0i64;
    for r in rows {
        n += divides(r, c) as i64;
    }
    n
}

/// Runs f on 0..n with `threads` workers taking blocks of `block` indices; results in index order.
fn par_map<R: Send + Default + Clone, F: Fn(usize) -> R + Sync>(n: usize, threads: usize, block: usize, f: F) -> Vec<R> {
    let next = AtomicUsize::new(0);
    let mut out = vec![R::default(); n];
    let parts: Vec<Vec<(usize, R)>> = std::thread::scope(|s| {
        let hs: Vec<_> = (0..threads)
            .map(|_| {
                s.spawn(|| {
                    let mut mine = Vec::new();
                    loop {
                        let b = next.fetch_add(block, Ordering::Relaxed);
                        if b >= n {
                            break;
                        }
                        for i in b..(b + block).min(n) {
                            mine.push((i, f(i)));
                        }
                    }
                    mine
                })
            })
            .collect();
        hs.into_iter().map(|h| h.join().unwrap()).collect()
    });
    for p in parts {
        for (i, r) in p {
            out[i] = r;
        }
    }
    out
}

/// The synthetic gap from HUN_GAP="lo,hi", if set.
pub fn synthetic_gap() -> Option<(u64, u64)> {
    let g = std::env::var("HUN_GAP").ok()?;
    let v: Vec<u64> = g.split(',').map(|t| t.trim().parse().unwrap()).collect();
    Some((v[0], v[1]))
}

/// The first n primes (leaving out those in the synthetic gap, if any).
fn primes(n: usize) -> Vec<u64> {
    let gap = synthetic_gap();
    let mut all: Vec<u64> = Vec::new();
    let mut p: Vec<u64> = Vec::with_capacity(n);
    let mut k = 2u64;
    while p.len() < n {
        if all.iter().take_while(|&&q| q * q <= k).all(|&q| k % q != 0) {
            all.push(k);
            if gap.map_or(true, |(lo, hi)| k < lo || k > hi) {
                p.push(k);
            }
        }
        k += 1;
    }
    p
}

/// Exponent vector (nonincreasing) from levels: e_i = #{k : c_k >= i+1}.
fn exponents(c: &Lev) -> Vec<i32> {
    let n = c[0].max(0) as usize;
    (0..n).map(|i| c.iter().filter(|&&ck| ck as usize >= i + 1).count() as i32).collect()
}

/// Levels of an exponent vector after making it nonincreasing (prefix minimum): an HCN divides v iff it divides that.
fn levels_of(v: &[i32]) -> Lev {
    let mut c = [0i16; KL];
    let mut m = i32::MAX;
    for &x in v {
        m = m.min(x);
        for k in 1..=(m.max(0) as usize).min(KL) {
            c[k - 1] += 1;
        }
    }
    c
}

fn combos(qs: &[usize], r: usize, out: &mut Vec<Vec<usize>>) {
    fn go(qs: &[usize], r: usize, start: usize, cur: &mut Vec<usize>, out: &mut Vec<Vec<usize>>) {
        if cur.len() == r {
            out.push(cur.clone());
            return;
        }
        for i in start..qs.len() {
            cur.push(qs[i]);
            go(qs, r, i + 1, cur, out);
            cur.pop();
        }
    }
    go(qs, r, 0, &mut Vec::new(), out);
}

fn tuple(ps: &[u64]) -> String {
    match ps.len() {
        0 => "()".into(),
        1 => format!("({},)", ps[0]),
        _ => format!("({})", ps.iter().map(|p| p.to_string()).collect::<Vec<_>>().join(", ")),
    }
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let cmd = a.get(1).map(|s| s.as_str()).unwrap_or("");
    let t0 = Instant::now();
    match cmd {
        "hcount" => {
            let rows = load_levels(&a[2]);
            let th: usize = a.get(4).map(|s| s.parse().unwrap()).unwrap_or(8);
            let h = par_map(rows.len(), th, 256, |j| count_div(&rows[..=j], &rows[j]));
            npy::write_i64_1d(&a[3], &h).unwrap();
            eprintln!("hcount: {} rows in {:.1}s", rows.len(), t0.elapsed().as_secs_f64());
        }
        "hcount2" => {
            let rows = load_levels(&a[2]);
            let th: usize = a.get(4).map(|s| s.parse().unwrap()).unwrap_or(8);
            let n = rows.len();
            let mut pm = vec![[0i16; KL]; n];
            let mut cur = [i16::MIN; KL];
            for j in 0..n {
                for k in 0..KL {
                    cur[k] = cur[k].max(rows[j][k]);
                }
                pm[j] = cur;
            }
            let mut start = 0usize;
            let mut prev_h: Vec<i64> = Vec::new();
            if let (Some(pl), Some(ph)) = (a.get(5), a.get(6)) {
                let prows = load_levels(pl);
                prev_h = npy::read_i64_1d(ph).unwrap();
                assert_eq!(prows.len(), prev_h.len(), "previous levels and h differ in length");
                assert!(prows.len() <= n && prows.iter().zip(rows.iter()).all(|(x, y)| x == y), "previous levels are not a prefix of these");
                start = prows.len();
                eprintln!("hcount2: reusing h of the first {start} rows");
            }
            let hn = par_map(n - start, th, 256, |t| {
                let j = start + t;
                let mut f = j;
                for k in 0..KL {
                    let v = rows[j][k] + 1;
                    let (mut lo, mut hi) = (0usize, n);
                    while lo < hi {
                        let mid = (lo + hi) / 2;
                        if pm[mid][k] >= v {
                            hi = mid
                        } else {
                            lo = mid + 1
                        }
                    }
                    f = f.min(lo);
                }
                f as i64 + count_div(&rows[f..=j], &rows[j])
            });
            let mut h = prev_h;
            h.extend(hn);
            npy::write_i64_1d(&a[3], &h).unwrap();
            eprintln!("hcount2: {} rows in {:.1}s", n, t0.elapsed().as_secs_f64());
        }
        "squares" => {
            let rows = load_levels(&a[2]);
            let h = npy::read_i64_1d(&a[3]).unwrap();
            let dg = npy::read_f64_1d(&a[4]).unwrap();
            let th: usize = a.get(6).map(|s| s.parse().unwrap()).unwrap_or(8);
            let pr = primes(4000);
            let lpr: Vec<f64> = pr.iter().map(|&p| (p as f64).ln()).collect();
            let mut best = -1i64;
            let mut rec = Vec::new();
            for j in 0..rows.len() {
                if h[j] > best {
                    best = h[j];
                    rec.push(j);
                }
            }
            let (dlo, dhi) = match std::env::var("HUN_DRANGE") {
                Ok(g) => {
                    let v: Vec<f64> = g.split(',').map(|t| t.trim().parse().unwrap()).collect();
                    (v[0], v[1])
                }
                Err(_) => (960.6, f64::INFINITY),
            };
            let rec: Vec<usize> = rec.into_iter().filter(|&j| dg[j] > dlo && dg[j] < dhi).collect();
            eprintln!("records past 961 digits: {}", rec.len());
            let res = par_map(rec.len(), th, 1, |t| {
                let j = rec[t];
                let cn = rows[j];
                let e = exponents(&cn);
                let p = e.len() - 1;
                let lp = lpr[p];
                let lev: Vec<usize> = (1..=(e[0] as usize + 1)).map(|k| e.iter().filter(|&&x| x >= k as i32).count()).collect();
                let s0 = lev[1];
                let mut full_q: Vec<usize> = (0..p.min(15)).collect();
                for k in 2..=lev.len() {
                    if lev[k - 1] < p {
                        full_q.push(lev[k - 1]);
                    }
                }
                full_q.sort();
                full_q.dedup();
                let sq_q: Vec<usize> = [s0, s0 + 1, s0 + 2].into_iter().filter(|&q| q < p && e[q] == 1).collect();
                let hn = h[j];
                let gain_of = |s: &[usize]| -> (i64, Lev) {
                    let mut v = e.clone();
                    v[p] -= 1;
                    for &q in s {
                        v[q] += 1;
                    }
                    let c = levels_of(&v);
                    (count_div(&rows[..j], &c) - hn, c)
                };
                let best_of = |qs: &[usize], need: Option<&[usize]>| -> (i64, i64, String) {
                    let mut b: Option<(i64, Vec<usize>, Lev)> = None;
                    for r in 1..=4 {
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
                            let (g, c) = gain_of(&s);
                            if b.as_ref().map_or(true, |x| g > x.0) {
                                b = Some((g, s, c));
                            }
                        }
                    }
                    match b {
                        None => (0, 0, "()".into()),
                        Some((g, s, c)) => {
                            // lost = HCN dividing n but not m
                            let lost = rows[..=j].iter().filter(|r| divides(r, &cn) && !divides(r, &c)).count() as i64;
                            let ps: Vec<u64> = s.iter().map(|&q| pr[q]).collect();
                            (g + lost, lost, tuple(&ps))
                        }
                    }
                };
                let mut nq = sq_q.clone();
                nq.extend([0, 1, 2]);
                nq.sort();
                nq.dedup();
                let f = best_of(&full_q, None);
                let n = best_of(&nq, Some(&sq_q));
                let s = best_of(&sq_q, None);
                // Team A: "active" family, next-in-line primes at levels 2..5 only (no small primes), up to 4 primes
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
                let ac = best_of(&act_q, None);
                format!(
                    "{:.4}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}",
                    dg[j], pr[s0], f.0 - f.1, f.0, f.1, f.2, n.0 - n.1, n.0, n.2, s.0 - s.1, s.0, s.2, ac.0 - ac.1, ac.2
                )
            });
            let mut out = String::from("digits\tnext_square\tfull_gain\tfull_won\tlost\tfull_added\tnarrow_gain\tnarrow_won\tnarrow_added\tsq_gain\tsq_won\tsq_added\tact_gain\tact_added\n");
            for l in res {
                out.push_str(&l);
                out.push('\n');
            }
            std::fs::write(&a[5], out).unwrap();
            eprintln!("squares: {} records in {:.1}s", rec.len(), t0.elapsed().as_secs_f64());
        }
        "gen" => {
            let d: f64 = a[2].parse().unwrap();
            let limit: usize = a[3].parse().unwrap();
            let th: usize = a.get(5).map(|s| s.parse().unwrap()).unwrap_or(8);
            let st = gen::Steps::new(limit, 64);
            let w = probe::window(&st, 0.0, d, th);
            // as many level columns as the highest level used (at least 23, the width of levels.npy)
            let used = w.iter().map(|h| h.lev.iter().rposition(|&x| x != 0).map_or(0, |k| k + 1)).max().unwrap_or(0);
            let cols = used.max(23);
            let mut v = Vec::with_capacity(w.len() * cols);
            for h in &w {
                v.extend(h.lev[..cols].iter().map(|&x| i16::try_from(x).expect("level too large for int16")));
            }
            npy::write_i16_2d(&a[4], &v, w.len(), cols).unwrap();
            eprintln!("gen: {} HCN to {:.1} digits in {:.1}s", w.len(), w.last().map_or(0.0, |h| h.dig), t0.elapsed().as_secs_f64());
        }
        "probe" => {
            let d: f64 = a[2].parse().unwrap();
            let back: f64 = a[3].parse().unwrap();
            let zone: f64 = a[4].parse().unwrap();
            let th: usize = a[5].parse().unwrap();
            let limit: usize = a.get(7).map(|s| s.parse().unwrap()).unwrap_or(((d + zone) * 2.3026 * 1.6) as usize + 20000);
            probe::run(d, back, zone, th, &a[6], limit);
        }
        "certify" => {
            let rows = load_levels(&a[2]);
            let h = npy::read_i64_1d(&a[3]).unwrap();
            assert_eq!(rows.len(), h.len(), "levels and h differ in length");
            let lo: f64 = a[4].parse().unwrap();
            let hi: f64 = a[5].parse().unwrap();
            let th: usize = a.get(7).map(|s| s.parse().unwrap()).unwrap_or(4);
            certify::run(&rows, &h, lo, hi, &a[6], th);
        }
        "estep" => {
            let rows = load_levels(&a[2]);
            let h = npy::read_i64_1d(&a[3]).unwrap();
            assert_eq!(rows.len(), h.len(), "levels and h differ in length");
            let lo: f64 = a[4].parse().unwrap();
            let hi: f64 = a[5].parse().unwrap();
            let th: usize = a.get(7).map(|s| s.parse().unwrap()).unwrap_or(4);
            estep::run(&rows, &h, lo, hi, &a[6], th);
        }
        "spectrum" => {
            let lo: f64 = a[2].parse().unwrap();
            let hi: f64 = a[3].parse().unwrap();
            let th: usize = a[4].parse().unwrap();
            let limit: usize = a.get(6).map(|s| s.parse().unwrap()).unwrap_or((hi * 2.3026 * 1.6) as usize + 20000);
            probe::spectrum(lo, hi, th, limit, &a[5]);
            eprintln!("spectrum {lo}-{hi} in {:.1}s", t0.elapsed().as_secs_f64());
        }
        _ => eprintln!("usage: hun hcount|squares ... (see the comment at the top of src/main.rs)"),
    }
}
