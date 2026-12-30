//! Probe one size: generate every HCN in a window of digits, then test level swaps on the HCN in the zone.
//!
//! For an HCN n whose largest prime P appears once, and m = n/P times the added primes:
//!   lost = HCN h <= n that divide n and use P (c_1(h) = c_1(n)); they do not divide m. Independent of the swap.
//!   won  = HCN h < n that divide m but not n. They have c_1(h) < c_1(n) and exceed n at some raised level.
//! gain = won - lost >= 0 means m (smaller) is divisible by at least as many HCN, so n is not highly useful.
//! Both counts only see HCN inside the window, so won is a lower bound: a gain >= 0 is certain when lost is
//! complete (no HCN using P in the oldest tenth of the window: `lost_edge` = 0). A gain < 0 is only a real
//! failure if no swap of the family wins HCN from the oldest tenth (`touch` = 0); otherwise the window may
//! be too short for it.
use crate::gen::{self, Steps};
use std::fmt::Write as _;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::time::Instant;

pub const KL2: usize = 48;
/// i32, not i16: past about 168,000 digits there are more than 32,767 distinct primes.
pub type Lev2 = [i32; KL2];
const NDEV: usize = 5;

#[derive(Clone)]
pub struct H {
    pub dig: f64,
    pub lev: Lev2,
    /// exponent of 2, 3, 5, 7, 11 minus that of the superior HCN just below
    pub dev: [i8; NDEV],
}

#[inline(always)]
fn divides(a: &Lev2, b: &Lev2) -> bool {
    let mut ok = true;
    for k in 0..KL2 {
        ok &= a[k] <= b[k];
    }
    ok
}

fn levels_of(v: &[i32]) -> Lev2 {
    let mut c = [0i32; KL2];
    let mut m = i32::MAX;
    for &x in v {
        m = m.min(x);
        for k in 1..=(m.max(0) as usize).min(KL2) {
            c[k - 1] += 1;
        }
    }
    c
}

fn exponents(c: &Lev2) -> Vec<i32> {
    let n = c[0].max(0) as usize;
    (0..n).map(|i| c.iter().filter(|&&ck| ck as usize >= i + 1).count() as i32).collect()
}

/// Every HCN with SHCN steps from the one reaching `lo` digits up to the one reaching `hi` digits.
/// Per SHCN step in the window: (digits of S_i, eps, largest benefit among its HCN, number of HCN).
pub type StepStat = (f64, f64, f64, u32);

pub fn window(st: &Steps, lo: f64, hi: f64, threads: usize) -> Vec<H> {
    window_stats(st, lo, hi, threads).0
}

pub fn window_stats(st: &Steps, lo: f64, hi: f64, threads: usize) -> (Vec<H>, Vec<StepStat>) {
    let mut cum = Vec::with_capacity(st.nst + 1);
    let mut s = 0.0f64;
    cum.push(0.0);
    for i in 0..st.nst {
        s += st.lp[st.sti[i] as usize] / std::f64::consts::LN_10;
        cum.push(s);
    }
    let i_lo = cum.iter().position(|&c| c >= lo).unwrap_or(0).saturating_sub(1);
    let i_hi = cum.iter().position(|&c| c >= hi).expect("not enough primes: raise the limit");
    assert!(i_hi <= st.nst, "not enough primes: raise the limit");
    let nb = (threads * 8).min(i_hi - i_lo).max(1);
    let bounds: Vec<usize> = (0..=nb).map(|t| i_lo + (i_hi - i_lo) * t / nb).collect();
    let next = AtomicUsize::new(0);
    let mut parts: Vec<(usize, Vec<H>, Vec<StepStat>)> = std::thread::scope(|sc| {
        let hs: Vec<_> = (0..threads)
            .map(|_| {
                sc.spawn(|| {
                    let mut mine = Vec::new();
                    loop {
                        let t = next.fetch_add(1, Ordering::Relaxed);
                        if t >= nb {
                            break;
                        }
                        let (b0, b1) = (bounds[t], bounds[t + 1]);
                        let mut a = st.expo(b0);
                        let mut cs = levels_of(&a);
                        let mut out = Vec::new();
                        let mut stats = Vec::new();
                        let mut guess = 0.002f64;
                        for i in b0..b1 {
                            let (need, list) = step_doubling(st, i, &a, guess);
                            guess = (need * 1.15).max(1e-4);
                            let mb = list.iter().map(|t| t.1).fold(0.0f64, f64::max);
                            stats.push((cum[i], st.ste[i], mb, list.len() as u32));
                            for (x, _b, ch) in list {
                                let mut lev = cs;
                                let mut dev = [0i8; NDEV];
                                for &(p, d) in &ch {
                                    let e = a[p];
                                    if d > 0 {
                                        for k in (e + 1)..=(e + d) {
                                            lev[(k - 1) as usize] += 1;
                                        }
                                    } else {
                                        for k in (e + d + 1)..=e {
                                            lev[(k - 1) as usize] -= 1;
                                        }
                                    }
                                    if p < NDEV {
                                        dev[p] = d as i8;
                                    }
                                }
                                out.push(H { dig: cum[i] + x / std::f64::consts::LN_10, lev, dev });
                            }
                            let p = st.sti[i] as usize;
                            a[p] += 1;
                            cs[(a[p] - 1) as usize] += 1;
                        }
                        mine.push((t, out, stats));
                    }
                    mine
                })
            })
            .collect();
        hs.into_iter().flat_map(|h| h.join().unwrap()).collect()
    });
    parts.sort_by_key(|p| p.0);
    let mut hs = Vec::new();
    let mut ss = Vec::new();
    for (_, h, s) in parts {
        hs.extend(h);
        ss.extend(s);
    }
    (hs, ss)
}

/// `gen::step`, but raising the benefit bound by doubling (never past what the check asks for),
/// so a small first guess does not cost a huge front.
fn step_doubling(st: &Steps, i: usize, a: &[i32], guess: f64) -> (f64, Vec<(f64, f64, Vec<(usize, i32)>)>) {
    let mut b = guess;
    loop {
        let (need, out) = gen::step_once(st, i, a, b);
        if need <= b + 1e-9 {
            return (need, out);
        }
        b = need.min(2.0 * b);
    }
}

pub fn run(d: f64, back: f64, zone: f64, threads: usize, prefix: &str, limit: usize) {
    let t0 = Instant::now();
    let st = Steps::new(limit, 64);
    let (w, stats) = window_stats(&st, d - back, d + zone, threads);
    let mut stt = String::from("digits\teps\tx\tmax_benefit\thcn\n");
    for (dg, eps, mb, n) in &stats {
        stt.push_str(&format!("{:.4}\t{:.6e}\t{:.1}\t{:.6e}\t{}\n", dg, eps, (2f64.ln() / eps).exp(), mb, n));
    }
    std::fs::write(format!("{prefix}_steps.tsv"), stt).unwrap();
    let tg = t0.elapsed().as_secs_f64();
    eprintln!("probe {d}: {} HCN generated in {tg:.0}s", w.len());
    // prefix maxima of the levels: every HCN up to j0 divides n and avoids P once pm[j0] <= c(n) with level 1
    // lowered by one, so such HCN count neither as won nor as lost and the scan can start after j0.
    let mut pm: Vec<Lev2> = Vec::with_capacity(w.len());
    let mut cur = [i32::MIN; KL2];
    for h in &w {
        for k in 0..KL2 {
            cur[k] = cur[k].max(h.lev[k]);
        }
        pm.push(cur);
    }
    let edge_n = w.len() / 10;
    let zone_idx: Vec<usize> = (0..w.len()).filter(|&j| w[j].dig >= d && w[j].dig <= d + zone).collect();
    let lpr = &st.lp;
    let next = AtomicUsize::new(0);
    // per zone HCN: (order, tsv line, best gain per family, edge touch per family, lost_edge)
    let rows: Vec<(usize, String, [i64; 3], [bool; 3], bool)> = std::thread::scope(|sc| {
        let hs: Vec<_> = (0..threads)
            .map(|_| {
                sc.spawn(|| {
                    let mut mine = Vec::new();
                    loop {
                        let t = next.fetch_add(1, Ordering::Relaxed);
                        if t >= zone_idx.len() {
                            break;
                        }
                        let idx = zone_idx[t];
                        let cn = w[idx].lev;
                        let e = exponents(&cn);
                        let p = e.len() - 1;
                        if e[p] != 1 {
                            mine.push((t, format!("{:.4}\t{}\tP_squared", w[idx].dig, e.len()), [i64::MIN; 3], [false; 3], false));
                            continue;
                        }
                        let c1 = cn[0];
                        let mut lost = 0i64;
                        let mut lost_edge = false;
                        // won candidates grouped by their excess over n at levels >= 2: h divides m exactly when
                        // each excess is at most the swap's raise at that level (h_1 < c_1(n) is already known).
                        let mut groups: std::collections::HashMap<Vec<(u8, i32)>, (i64, bool)> = std::collections::HashMap::new();
                        let mut tgt = cn;
                        tgt[0] -= 1;
                        // largest j with pm[j] <= tgt (pm only grows), by binary search
                        let (mut lo, mut hi) = (0usize, idx + 1);
                        while lo < hi {
                            let mid = (lo + hi) / 2;
                            if divides(&pm[mid], &tgt) {
                                lo = mid + 1;
                            } else {
                                hi = mid;
                            }
                        }
                        let start = lo; // first index not covered (the edge flags below still watch the oldest tenth)
                        for j in start..=idx {
                            let h = &w[j].lev;
                            if h[0] == c1 {
                                if divides(h, &cn) {
                                    lost += 1;
                                    lost_edge |= j < edge_n;
                                }
                            } else if j < idx && h[0] < c1 && !divides(h, &cn) {
                                let mut ex = 0i32;
                                for k in 0..KL2 {
                                    ex += (h[k] - cn[k]).max(0) as i32;
                                }
                                if ex <= 4 {
                                    let key: Vec<(u8, i32)> = (1..KL2).filter(|&k| h[k] > cn[k]).map(|k| (k as u8, h[k] - cn[k])).collect();
                                    let g = groups.entry(key).or_insert((0, false));
                                    g.0 += 1;
                                    g.1 |= j < edge_n;
                                }
                            }
                        }
                        let levn: Vec<usize> = (1..=(e[0] as usize + 1)).map(|k| e.iter().filter(|&&x| x >= k as i32).count()).collect();
                        let gain = |s: &[usize]| -> (i64, bool) {
                            // levels of m without rebuilding them: dropping P lowers level 1; adding one box to q
                            // raises level e[q]+1, unless q would pass its left neighbour (the prefix minimum
                            // then cancels it). `s` is increasing with distinct primes.
                            let mut c = cn;
                            c[0] -= 1;
                            let mut prev: Option<(usize, i32)> = None; // last added prime and its new exponent
                            for &q in s {
                                let left = if q == 0 {
                                    i32::MAX
                                } else {
                                    match prev {
                                        Some((pq, pe)) if pq + 1 == q => pe,
                                        _ => e[q - 1],
                                    }
                                };
                                if e[q] + 1 <= left {
                                    c[e[q] as usize] += 1;
                                    prev = Some((q, e[q] + 1));
                                } else {
                                    prev = Some((q, e[q]));
                                }
                            }
                            let mut won = 0i64;
                            let mut touch = false;
                            for (key, (cnt, ed)) in &groups {
                                if key.iter().all(|&(k, x)| c[k as usize] - cn[k as usize] >= x) {
                                    won += cnt;
                                    touch |= *ed;
                                }
                            }
                            (won - lost, touch)
                        };
                        let best = |qs: &[usize], need: Option<&[usize]>| -> (i64, bool) {
                            let mut b = i64::MIN;
                            let mut touch = false;
                            let mut stack: Vec<(usize, Vec<usize>)> = vec![(0, vec![])];
                            while let Some((start, cur)) = stack.pop() {
                                if !cur.is_empty() {
                                    let ok_need = need.map_or(true, |nd| cur.iter().any(|q| nd.contains(q)));
                                    if ok_need && cur.iter().map(|&q| lpr[q]).sum::<f64>() < lpr[p] {
                                        let (g, tc) = gain(&cur);
                                        b = b.max(g);
                                        touch |= tc;
                                    }
                                }
                                if cur.len() < 4 {
                                    for i in start..qs.len() {
                                        let mut c2 = cur.clone();
                                        c2.push(qs[i]);
                                        stack.push((i + 1, c2));
                                    }
                                }
                            }
                            (b, touch)
                        };
                        let mut full_q: Vec<usize> = (0..p.min(15)).collect();
                        for k in 2..=levn.len() {
                            if levn[k - 1] < p {
                                full_q.push(levn[k - 1]);
                            }
                        }
                        full_q.sort();
                        full_q.dedup();
                        let mut act_q = Vec::new();
                        for k in 2..=4usize {
                            if k > levn.len() {
                                break;
                            }
                            let q0 = levn[k - 1];
                            for q in q0..q0 + 3 {
                                if q < p && e[q] == (k - 1) as i32 {
                                    act_q.push(q);
                                }
                            }
                        }
                        act_q.sort();
                        act_q.dedup();
                        let s0 = levn[1];
                        let sq_q: Vec<usize> = [s0, s0 + 1, s0 + 2].into_iter().filter(|&q| q < p && e[q] == 1).collect();
                        let mut nq = sq_q.clone();
                        nq.extend([0, 1, 2]);
                        nq.sort();
                        nq.dedup();
                        let r = [best(&full_q, None), best(&act_q, None), best(&nq, Some(&sq_q))];
                        let g = [r[0].0, r[1].0, r[2].0];
                        let tc = [r[0].1, r[1].1, r[2].1];
                        mine.push((
                            t,
                            format!("{:.4}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}", w[idx].dig, e.len(), lost, lost_edge as u8, g[0], tc[0] as u8, g[1], tc[1] as u8, g[2], tc[2] as u8, w[idx].dev.iter().map(|d| d.to_string()).collect::<Vec<_>>().join(",")),
                            g,
                            tc,
                            lost_edge,
                        ));
                    }
                    mine
                })
            })
            .collect();
        hs.into_iter().flat_map(|h| h.join().unwrap()).collect()
    });
    let mut rows = rows;
    rows.sort_by_key(|r| r.0);
    let mut tsv = String::from("digits\tprimes\tlost\tlost_edge\tbest_full\ttouch_full\tbest_active\ttouch_active\tbest_narrow\ttouch_narrow\tdev_2_3_5_7_11\n");
    for r in &rows {
        tsv.push_str(&r.1);
        tsv.push('\n');
    }
    std::fs::write(format!("{prefix}.tsv"), tsv).unwrap();
    let names = ["full", "active", "narrow"];
    let mut js = String::new();
    write!(js, "{{\"digits\": {d}, \"back\": {back}, \"zone\": {zone}, \"limit\": {limit}, \"window_hcn\": {}, \"zone_hcn\": {}, ", w.len(), zone_idx.len()).unwrap();
    let ok: Vec<&(usize, String, [i64; 3], [bool; 3], bool)> = rows.iter().filter(|r| r.2[0] != i64::MIN).collect();
    write!(js, "\"top_prime_squared\": {}, \"lost_edge\": {}, ", rows.len() - ok.len(), ok.iter().filter(|r| r.4).count()).unwrap();
    for (f, nm) in names.iter().enumerate() {
        let pass = ok.iter().filter(|r| r.2[f] >= 0 && !r.4).count();
        let fail = ok.iter().filter(|r| r.2[f] < 0 && !r.3[f]).count();
        let unsure = ok.len() - pass - fail;
        let mn = ok.iter().map(|r| r.2[f]).min().unwrap_or(0);
        write!(js, "\"{nm}_pass\": {pass}, \"{nm}_fail\": {fail}, \"{nm}_unsure\": {unsure}, \"{nm}_min_gain\": {mn}, ").unwrap();
    }
    let zs: Vec<&H> = zone_idx.iter().map(|&j| &w[j]).collect();
    let all: Vec<&H> = w.iter().collect();
    for (nm, set) in [("zone", &zs), ("window", &all)] {
        let shares: Vec<String> = (0..NDEV).map(|l| format!("{:.4}", set.iter().filter(|h| h.dev[l] != 0).count() as f64 / set.len().max(1) as f64)).collect();
        write!(js, "\"deviate_{nm}_2_3_5_7_11\": [{}], ", shares.join(", ")).unwrap();
    }
    write!(js, "\"largest_prime\": {}, \"seconds_generate\": {:.1}, \"seconds_total\": {:.1}}}", st.primes[(w[zone_idx[0]].lev[0] - 1) as usize], tg, t0.elapsed().as_secs_f64()).unwrap();
    std::fs::write(format!("{prefix}.json"), &js).unwrap();
    println!("{js}");
}

/// Team A (round 4): the benefit spectrum. For every HCN in the window, one line:
/// step index, digits of S_i, eps, benefit b, then its exponent changes against S_i as p:a:d (prime, exponent in S_i, change).
pub fn spectrum(lo: f64, hi: f64, threads: usize, limit: usize, out_path: &str) {
    let agg = out_path.ends_with(".agg");
    let st = Steps::new(limit, 64);
    let mut cum = Vec::with_capacity(st.nst + 1);
    let mut s = 0.0f64;
    cum.push(0.0);
    for i in 0..st.nst {
        s += st.lp[st.sti[i] as usize] / std::f64::consts::LN_10;
        cum.push(s);
    }
    let i_lo = cum.iter().position(|&c| c >= lo).unwrap_or(0).saturating_sub(1);
    let i_hi = cum.iter().position(|&c| c >= hi).expect("not enough primes: raise the limit");
    let nb = (threads * 8).min(i_hi - i_lo).max(1);
    let bounds: Vec<usize> = (0..=nb).map(|t| i_lo + (i_hi - i_lo) * t / nb).collect();
    let next = AtomicUsize::new(0);
    let mut parts: Vec<(usize, String)> = std::thread::scope(|sc| {
        let hs: Vec<_> = (0..threads)
            .map(|_| {
                sc.spawn(|| {
                    let mut mine = Vec::new();
                    loop {
                        let t = next.fetch_add(1, Ordering::Relaxed);
                        if t >= nb {
                            break;
                        }
                        let (b0, b1) = (bounds[t], bounds[t + 1]);
                        let mut a = st.expo(b0);
                        let mut txt = String::new();
                        let mut guess = 0.002f64;
                        for i in b0..b1 {
                            let (need, list) = step_doubling(st_ref(&st), i, &a, guess);
                            guess = (need * 1.15).max(1e-4);
                            let p_step = st.sti[i] as usize;
                            if agg {
                                let eps = st.ste[i];
                                let ly = 1.5f64.ln() / eps;
                                let y = ly.exp();
                                let mut bs: Vec<f64> = list.iter().map(|t| t.1).collect();
                                bs.sort_by(|u, v| u.partial_cmp(v).unwrap());
                                let bmax = bs.last().copied().unwrap_or(0.0);
                                let bmed = if bs.is_empty() { 0.0 } else { bs[bs.len() / 2] };
                                let (mut l2max, mut reach, mut nsq, mut nah) = (0.0f64, 0.0f64, 0usize, 0usize);
                                let mut at_max = [0.0f64; 9];
                                let mut bm = -1.0f64;
                                for (_x, b, ch) in &list {
                                    let (mut l2, mut r, mut ns) = (0.0f64, 0.0f64, 0usize);
                                    let mut lv = [0.0f64; 9];
                                    for &(pi, d) in ch {
                                        let ap = a[pi];
                                        let term = eps * d as f64 * st.lp[pi] - (((ap + d + 1) as f64) / ((ap + 1) as f64)).ln();
                                        if pi < 4 {
                                            lv[8] += term;
                                        } else {
                                            let k = if d > 0 { ap + 1 } else { ap };
                                            lv[(k.max(1).min(8) - 1) as usize] += term;
                                        }
                                        if ap == 1 && d >= 1 {
                                            l2 += eps * st.lp[pi] - 1.5f64.ln();
                                            r = r.max(st.primes[pi] as f64 - y);
                                            ns += 1;
                                        }
                                    }
                                    if ns > 0 {
                                        nah += 1;
                                    }
                                    l2max = l2max.max(l2);
                                    reach = reach.max(r);
                                    nsq = nsq.max(ns);
                                    if *b > bm {
                                        bm = *b;
                                        at_max = lv;
                                    }
                                }
                                // next prime after y and the gap before it
                                let mut q = 0usize;
                                while (st.primes[q] as f64) <= y {
                                    q += 1;
                                }
                                let _ = write!(txt, "{}\t{:.4}\t{:.9e}\t{}\t{}\t{}\t{:.6e}\t{:.6e}\t{:.6e}\t{:.3}\t{}\t{}\t{}\t{}",
                                    i, cum[i], eps, st.primes[p_step], a[p_step], list.len(), bmax, bmed, l2max, reach, nsq, nah, st.primes[q], st.primes[q] - st.primes[q - 1]);
                                for v in at_max {
                                    let _ = write!(txt, "\t{:.4e}", v);
                                }
                                txt.push('\n');
                                a[p_step] += 1;
                                continue;
                            }
                            let _ = write!(txt, "S\t{}\t{:.4}\t{:.9e}\t{}\t{}\t{}\n", i, cum[i], st.ste[i], st.primes[p_step], a[p_step], list.len());
                            for (x, b, ch) in list {
                                let _ = write!(txt, "H\t{}\t{:.4}\t{:.9e}\t", i, cum[i] + x / std::f64::consts::LN_10, b);
                                for (p, d) in &ch {
                                    let _ = write!(txt, "{}:{}:{};", st.primes[*p], a[*p], d);
                                }
                                txt.push('\n');
                            }
                            a[p_step] += 1;
                        }
                        mine.push((t, txt));
                    }
                    mine
                })
            })
            .collect();
        hs.into_iter().flat_map(|h| h.join().unwrap()).collect()
    });
    parts.sort_by_key(|p| p.0);
    let mut all = String::new();
    for (_, t) in parts {
        all.push_str(&t);
    }
    std::fs::write(out_path, all).unwrap();
}

#[inline(always)]
fn st_ref(s: &Steps) -> &Steps {
    s
}
