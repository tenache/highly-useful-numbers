//! Generator of highly composite numbers (HCN), a port of `step`/`front` in search.py.
//!
//! Superior HCN (SHCN) come in steps: the critical values e(p,k) = ln(1+1/k)/ln p, sorted decreasingly;
//! step i multiplies the SHCN S_i by the prime of the i-th value. The HCN in (S_i, S_{i+1}] are the
//! records of d(n) among numbers S_i * r/s whose "benefit" b = eps*ln(n/S_i) - ln(d(n)/d(S_i)) is small:
//! `front` lists every exponent change with benefit <= B and keeps the Pareto front (size, d); `step`
//! raises B until the list provably holds every record (no number with a larger benefit can be one).
pub const TOL: f64 = 1e-11;

pub struct Steps {
    pub primes: Vec<u64>,
    pub lp: Vec<f64>,
    pub ste: Vec<f64>,
    pub sti: Vec<u32>,
    /// Steps for which the primes below `limit` suffice.
    pub nst: usize,
}

impl Steps {
    pub fn new(limit: usize, kmax: usize) -> Steps {
        let mut s = vec![true; limit];
        s[0] = false;
        if limit > 1 {
            s[1] = false;
        }
        let mut q = 2;
        while q * q < limit {
            if s[q] {
                let mut m = q * q;
                while m < limit {
                    s[m] = false;
                    m += q;
                }
            }
            q += 1;
        }
        // HUN_GAP="lo,hi" removes the primes in [lo, hi] (a synthetic prime gap, Team A)
        if let Some((lo, hi)) = crate::synthetic_gap() {
            for m in (lo as usize)..=(hi as usize).min(limit.saturating_sub(1)) {
                s[m] = false;
            }
        }
        let primes: Vec<u64> = (0..limit).filter(|&i| s[i]).map(|i| i as u64).collect();
        let lp: Vec<f64> = primes.iter().map(|&p| (p as f64).ln()).collect();
        let floor = 2f64.ln() / (limit as f64).ln();
        let mut v: Vec<(f64, u32, u32)> = Vec::new();
        for (i, &l) in lp.iter().enumerate() {
            for k in 1..=kmax {
                let e = (1.0 + 1.0 / k as f64).ln() / l;
                if e < floor * 0.999 {
                    break;
                }
                v.push((e, i as u32, k as u32));
            }
        }
        // decreasing value; ties as numpy's stable argsort of the (prime, k) raveled array
        v.sort_by(|a, b| b.0.partial_cmp(&a.0).unwrap().then(a.1.cmp(&b.1)).then(a.2.cmp(&b.2)));
        let nst = v.iter().take_while(|t| t.0 > floor).count();
        Steps { primes, lp, ste: v.iter().map(|t| t.0).collect(), sti: v.iter().map(|t| t.1).collect(), nst }
    }

    /// Exponent vector of S_i.
    pub fn expo(&self, i: usize) -> Vec<i32> {
        let mut a = vec![0i32; self.primes.len()];
        for &p in &self.sti[..i] {
            a[p as usize] += 1;
        }
        a
    }
}

const NIL: u32 = u32::MAX;

pub struct Front {
    pub x: Vec<f64>,
    pub b: Vec<f64>,
    /// Each entry's exponent changes, as the head of a linked list in the node arena (NIL: no change).
    /// Only nonzero changes make nodes, and entries share their common past, so the arena holds what the
    /// live entries need; `compact` drops the nodes no entry reaches (memory stays near the front's size,
    /// where a full history of every intermediate front grew to about 6 GB per thread at 700,000 digits).
    pub head: Vec<u32>,
    /// node arena: prime index, exponent change, previous node (an older change, or NIL)
    pub np: Vec<u32>,
    pub nd: Vec<i8>,
    pub nprev: Vec<u32>,
}

/// Keeps only the nodes reachable from `head`, in their old order (a node's previous node is always older,
/// so it keeps a smaller index), and renumbers them.
fn compact(head: &mut [u32], np: &mut Vec<u32>, nd: &mut Vec<i8>, nprev: &mut Vec<u32>) {
    let n = np.len();
    let mut live = vec![false; n];
    for &h in head.iter() {
        let mut v = h;
        while v != NIL && !live[v as usize] {
            live[v as usize] = true;
            v = nprev[v as usize];
        }
    }
    let mut map = vec![NIL; n];
    let mut w = 0usize;
    for v in 0..n {
        if live[v] {
            map[v] = w as u32;
            np[w] = np[v];
            nd[w] = nd[v];
            let pv = nprev[v];
            nprev[w] = if pv == NIL { NIL } else { map[pv as usize] };
            w += 1;
        }
    }
    np.truncate(w);
    nd.truncate(w);
    nprev.truncate(w);
    np.shrink_to(2 * w + 1024);
    nd.shrink_to(2 * w + 1024);
    nprev.shrink_to(2 * w + 1024);
    for h in head.iter_mut() {
        if *h != NIL {
            *h = map[*h as usize];
        }
    }
}

/// `top`: only numbers with 0 <= x <= top are wanted. A partial sum that can no longer reach that range,
/// whatever the remaining primes do, is dropped: below 0 it has a smaller d than S_i itself (an HCN), so it
/// can never be the reason another entry is not a record; above top it only matters for larger numbers.
pub fn front(eps: f64, a: &[i32], lp: &[f64], bmax: f64, top: f64) -> Front {
    let mut x = vec![0.0f64];
    let mut b = vec![0.0f64];
    let mut nx: Vec<f64> = Vec::new();
    let mut nb: Vec<f64> = Vec::new();
    let mut head: Vec<u32> = vec![NIL];
    let mut nh: Vec<u32> = Vec::new();
    let (mut np, mut nd, mut nprev): (Vec<u32>, Vec<i8>, Vec<u32>) = (Vec::new(), Vec::new(), Vec::new());
    let mut gc_at = 1usize << 22;
    let mut opts: Vec<(f64, f64, i8)> = Vec::new();
    // first pass: the ambiguous primes and how far each can move x up or down
    let mut amb: Vec<(usize, f64, f64)> = Vec::new();
    for i in 0..a.len() {
        let c = a[i];
        let l = lp[i];
        let cf = c as f64;
        let up = eps * l - ((cf + 2.0) / (cf + 1.0)).ln();
        let dn = if c > 0 { -eps * l - (cf / (cf + 1.0)).ln() } else { f64::INFINITY };
        if up.min(dn) > bmax {
            continue;
        }
        let (mut mx, mut mn) = (0.0f64, 0.0f64);
        for s in [1i32, -1] {
            let mut k = c + s;
            while k >= 0 {
                let v = eps * (k - c) as f64 * l - ((k + 1) as f64 / (c + 1) as f64).ln();
                if v > bmax {
                    break;
                }
                let dx = (k - c) as f64 * l;
                mx = mx.max(dx);
                mn = mn.min(dx);
                k += s;
            }
        }
        amb.push((i, mx, mn));
    }
    // suffix sums: after prime t, the remaining primes can add at most up[t+1] and take away at most dn[t+1]
    let mut sup = vec![0.0f64; amb.len() + 1];
    let mut sdn = vec![0.0f64; amb.len() + 1];
    for t in (0..amb.len()).rev() {
        sup[t] = sup[t + 1] + amb[t].1;
        sdn[t] = sdn[t + 1] - amb[t].2;
    }
    for (t, &(i, _, _)) in amb.iter().enumerate() {
        let c = a[i];
        let l = lp[i];
        let cf = c as f64;
        let up = eps * l - ((cf + 2.0) / (cf + 1.0)).ln();
        let dn = if c > 0 { -eps * l - (cf / (cf + 1.0)).ln() } else { f64::INFINITY };
        if up.min(dn) > bmax {
            continue;
        }
        assert!(i + 1 < a.len(), "prime limit too small: the largest prime is still in play");
        opts.clear();
        opts.push((0.0, 0.0, 0));
        for s in [1i32, -1] {
            let mut k = c + s;
            while k >= 0 {
                let v = eps * (k - c) as f64 * l - ((k + 1) as f64 / (c + 1) as f64).ln();
                if v > bmax {
                    break;
                }
                opts.push(((k - c) as f64 * l, v, (k - c) as i8));
                k += s;
            }
        }
        // k-way merge of the shifted copies of the front (each sorted by x), in the order numpy's stable
        // lexsort on (x, b) gives: by x, then b, then copy; pruning to d-records on the fly.
        let k = opts.len();
        let mut pos = vec![0usize; k];
        let n = x.len();
        nx.clear();
        nb.clear();
        nh.clear();
        let mut m = f64::NEG_INFINITY;
        let mut first = true;
        loop {
            let mut best: Option<(usize, f64, f64)> = None;
            for o in 0..k {
                // skip entries over the benefit bound
                while pos[o] < n && b[pos[o]] + opts[o].1 > bmax {
                    pos[o] += 1;
                }
                if pos[o] < n {
                    let cx = x[pos[o]] + opts[o].0;
                    let cb = b[pos[o]] + opts[o].1;
                    let better = match best {
                        None => true,
                        Some((_, bx, bb)) => cx < bx || (cx == bx && cb < bb),
                    };
                    if better {
                        best = Some((o, cx, cb));
                    }
                }
            }
            let Some((o, cx, cb)) = best else { break };
            let j = pos[o];
            pos[o] += 1;
            let d = eps * cx - cb;
            let reach = cx + sup[t + 1] >= -TOL && cx - sdn[t + 1] <= top + TOL;
            if (first || d > m + TOL) && reach {
                nx.push(cx);
                nb.push(cb);
                let dch = opts[o].2;
                if dch == 0 {
                    nh.push(head[j]);
                } else {
                    assert!(np.len() < NIL as usize, "node arena full");
                    np.push(i as u32);
                    nd.push(dch);
                    nprev.push(head[j]);
                    nh.push((np.len() - 1) as u32);
                }
            }
            if reach {
                first = false;
            }
            if d > m {
                m = d;
            }
        }
        std::mem::swap(&mut x, &mut nx);
        std::mem::swap(&mut b, &mut nb);
        std::mem::swap(&mut head, &mut nh);
        if np.len() >= gc_at {
            compact(&mut head, &mut np, &mut nd, &mut nprev);
            gc_at = (3 * np.len()).max(1 << 22);
        }
    }
    Front { x, b, head, np, nd, nprev }
}

/// One try of `step` with benefit bound `bnd`: returns (need, list). The list holds every HCN in
/// (S_i, S_{i+1}] when need <= bnd; otherwise retry with a larger bound.
pub fn step_once(st: &Steps, i: usize, a: &[i32], bnd: f64) -> (f64, Vec<(f64, f64, Vec<(usize, i32)>)>) {
    let eps = st.ste[i];
    let top = st.lp[st.sti[i] as usize];
    let f = front(eps, a, &st.lp, bnd + 1e-9, top);
    let w: Vec<usize> = (0..f.x.len()).filter(|&j| f.x[j] >= -TOL && f.x[j] <= top + TOL).collect();
    let mut need = f64::NEG_INFINITY;
    for t in 0..w.len().saturating_sub(1) {
        need = need.max(f.b[w[t]] + eps * (f.x[w[t + 1]] - f.x[w[t]]));
    }
    if need > bnd + 1e-9 {
        return (need, Vec::new());
    }
    let mut out = Vec::with_capacity(w.len().saturating_sub(1));
    for &j0 in w.iter().skip(1) {
        let mut ch = Vec::new();
        let mut v = f.head[j0];
        while v != NIL {
            ch.push((f.np[v as usize] as usize, f.nd[v as usize] as i32));
            v = f.nprev[v as usize];
        }
        out.push((f.x[j0], f.b[j0], ch));
    }
    (need, out)
}
