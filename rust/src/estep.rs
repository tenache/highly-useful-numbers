//! `hun estep <levels.npy> <h.npy> <lo_digits> <hi_digits> <out.tsv> [threads]`
//!
//! Team B's open counting step, measured on every pure step n -> n' = n*P' between consecutive h-records
//! (c_1(n') = c_1(n) + 1, every other level equal) with lo < digits(n) < hi. With r = c_1(n):
//!   Loss(n)  = {d in HCN : c_1(d) = r, c_k(d) <= c_k(n) for k >= 2}
//!   E(n')    = {d in Loss(n') : d/P' not an HCN}
//!   F(n)     = {g in Loss(n)  : g*P' not an HCN}
//! One line per pure step: digits of n, r, |Loss(n)|, |Loss(n')|, |E|, |F|, whether the identity
//! |Loss(n')| - |Loss(n)| = |E| - |F| (Theorem A3, a check of the code) holds, and for the admissible level
//! set S (at most 3 levels k >= 2 with c_{k-1}(n) > c_k(n), product of the boundary primes p_{c_k(n)+1} < P)
//! with the largest Delta_S(n) = |Box(n,S)| - |Loss(n)|: that Delta_S(n), |A_S(n)| and the margin
//! |A_S(n)| + |F| - |E| (Corollary A: Delta_S(n) >= 0 and margin >= 0 rule n' out with the same S).
//! Box(n,S) = HCN d with c_1(d) < r, c(d) <= c(n) + e_S at levels >= 2, and c(d) not <= c(n) there;
//! A_S(n) = the same with c_1(d) = r. The rows must hold every HCN
//! from 2 up past the last record tested, in order, as `hun gen` writes them.
use crate::certify::Band;
use crate::{combos, par_map, primes, Lev, KL};
use std::collections::HashSet;

pub fn run(rows: &[Lev], h: &[i64], lo: f64, hi: f64, out_path: &str, threads: usize) {
    let t0 = std::time::Instant::now();
    let np = rows.iter().map(|r| r[0].max(0) as usize).max().unwrap_or(0) + 8;
    let pr = primes(np.max(4000));
    let mut cl = vec![0.0f64; pr.len() + 1];
    for i in 0..pr.len() {
        cl[i + 1] = cl[i] + (pr[i] as f64).log10();
    }
    let digits = |r: &Lev| -> f64 { r.iter().map(|&c| cl[c.max(0) as usize]).sum() };
    let set: HashSet<Lev> = rows.iter().copied().collect();
    let band = Band::new(rows);
    let lpr: Vec<f64> = pr.iter().map(|&p| (p as f64).ln()).collect();
    // first row with c_1 >= r, for every r (c_1 of the rows' running maximum only grows)
    let rmax = rows.iter().map(|r| r[0]).max().unwrap_or(0).max(0) as usize;
    let mut first = vec![rows.len(); rmax + 2];
    let mut cur = -1i32;
    for (i, row) in rows.iter().enumerate() {
        let c = row[0] as i32;
        while cur < c {
            cur += 1;
            first[cur as usize] = i;
        }
    }
    let mut best = -1i64;
    let mut rec = Vec::new();
    for j in 0..rows.len() {
        if h[j] > best {
            best = h[j];
            rec.push(j);
        }
    }
    // pure steps between consecutive records
    let mut steps = Vec::new();
    for w in rec.windows(2) {
        let (a, b) = (rows[w[0]], rows[w[1]]);
        let pure = b[0] == a[0] + 1 && (1..KL).all(|k| a[k] == b[k]);
        if pure {
            let d = digits(&a);
            if d > lo && d < hi {
                steps.push((w[0], w[1], d));
            }
        }
    }
    eprintln!("estep: {} records, {} pure steps between {lo} and {hi} digits", rec.len(), steps.len());
    // Loss(n) for the record at j with c = levels of n: rows (up to j) with c_1 = r and c_k <= c_k(n), k >= 2
    let loss = |c: &Lev, j: usize| -> Vec<usize> {
        let r = c[0];
        let start = first[r as usize];
        (start..=j).filter(|&i| rows[i][0] == r && (1..KL).all(|k| rows[i][k] <= c[k])).collect()
    };
    let res = par_map(steps.len(), threads, 1, |t| {
        let (j, j2, dg) = steps[t];
        let (cn, cn2) = (rows[j], rows[j2]);
        let ln = loss(&cn, j);
        let ln2 = loss(&cn2, j2);
        let e = ln2
            .iter()
            .filter(|&&i| {
                let mut v = rows[i];
                v[0] -= 1;
                !set.contains(&v)
            })
            .count();
        let f = ln
            .iter()
            .filter(|&&i| {
                let mut v = rows[i];
                v[0] += 1;
                !set.contains(&v)
            })
            .count();
        let ok = ln2.len() as i64 - ln.len() as i64 == e as i64 - f as i64;
        // best admissible S (<= 3 levels) by Delta_S(n). One scan collects the HCN d below n' with c(d) <= c(n)
        // + 1 at admissible levels k >= 2, <= c(n) at the others, c_1(d) <= r, and c(d) not <= c(n): each gets
        // the mask of levels where it exceeds n. Then d is in Box(n,S) (c_1 < r) or A_S(n) (c_1 = r) exactly
        // when its mask is a subset of S. Rows before f(c(n)) all divide c(n), so the scan starts there; rows
        // past n' cannot divide anything below n'.
        let r = cn[0] as usize;
        let nlev = cn.iter().rposition(|&x| x > 0).map_or(0, |k| k + 1);
        let adm: Vec<usize> = (1..=nlev.min(KL - 1)).filter(|&k| cn[k - 1] > cn[k]).collect(); // 0-based index k = level k+1
        let mut admit = [false; KL];
        for &k in &adm {
            admit[k] = true;
        }
        let fstart = band.first_not_dividing(&cn);
        let mut cand: Vec<(u64, bool)> = Vec::new(); // (mask over 0-based level index, c_1(d) < r)
        for d in &rows[fstart..j2] {
            if d[0] as usize > r {
                continue;
            }
            let mut mask = 0u64;
            let mut ok = true;
            for kk in 1..KL {
                if d[kk] > cn[kk] {
                    if admit[kk] && d[kk] == cn[kk] + 1 {
                        mask |= 1u64 << kk;
                    } else {
                        ok = false;
                        break;
                    }
                }
            }
            if ok && mask != 0 {
                cand.push((mask, (d[0] as usize) < r));
            }
        }
        let mut best: Option<(i64, i64, String)> = None;
        for size in 1..=3usize {
            let mut cs = Vec::new();
            combos(&adm, size, &mut cs);
            for sl in cs {
                if sl.iter().map(|&k| lpr[cn[k] as usize]).sum::<f64>() >= lpr[r - 1] {
                    continue;
                }
                let sm: u64 = sl.iter().map(|&k| 1u64 << k).sum();
                let (mut box_n, mut a_s) = (0i64, 0i64);
                for &(m, lowc1) in &cand {
                    if m & !sm == 0 {
                        if lowc1 {
                            box_n += 1
                        } else {
                            a_s += 1
                        }
                    }
                }
                let delta = box_n - ln.len() as i64;
                if best.as_ref().map_or(true, |b| delta > b.0) {
                    let name: Vec<String> = sl.iter().map(|&k| (k + 1).to_string()).collect();
                    best = Some((delta, a_s, name.join("+")));
                }
            }
        }
        let (delta, a_s, sname) = best.unwrap_or((i64::MIN, 0, "-".into()));
        let margin = a_s + f as i64 - e as i64;
        format!("{:.4}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}", dg, cn[0], ln.len(), ln2.len(), e, f, ok as u8, sname, delta, a_s, margin)
    });
    let mut out = String::from("digits\tr\tloss_n\tloss_n2\tE\tF\tidentity_ok\tbest_S\tdelta_S\tA_S\tmargin\n");
    let (mut ne, mut se, mut bad, mut neg) = (0usize, 0usize, 0usize, 0usize);
    for l in &res {
        let v: Vec<&str> = l.split('\t').collect();
        let e: usize = v[4].parse().unwrap();
        ne += (e > 0) as usize;
        se += e;
        bad += (v[6] != "1") as usize;
        neg += (v[8].parse::<i64>().unwrap() < 0 || v[10].parse::<i64>().unwrap() < 0) as usize;
        out.push_str(l);
        out.push('\n');
    }
    std::fs::write(out_path, out).unwrap();
    eprintln!(
        "estep: {} pure steps, E nonempty in {}, {} elements, identity fails {}, best S with Delta < 0 or margin < 0: {}, in {:.1}s",
        steps.len(),
        ne,
        se,
        bad,
        neg,
        t0.elapsed().as_secs_f64()
    );
}
