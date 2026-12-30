//! Minimal reader and writer for NumPy .npy files (little-endian, C order), so the Rust tools and the
//! Python scripts share data without any dependency.
use std::fs::File;
use std::io::{BufReader, BufWriter, Read, Write};

fn write_header(w: &mut impl Write, descr: &str, shape: &str) -> std::io::Result<()> {
    let mut h = format!("{{'descr': '{}', 'fortran_order': False, 'shape': {}, }}", descr, shape);
    while (10 + h.len() + 1) % 64 != 0 {
        h.push(' ');
    }
    h.push('\n');
    w.write_all(b"\x93NUMPY\x01\x00")?;
    w.write_all(&(h.len() as u16).to_le_bytes())?;
    w.write_all(h.as_bytes())
}

pub fn write_i16_2d(path: &str, data: &[i16], rows: usize, cols: usize) -> std::io::Result<()> {
    let mut w = BufWriter::new(File::create(path)?);
    write_header(&mut w, "<i2", &format!("({}, {})", rows, cols))?;
    for v in data {
        w.write_all(&v.to_le_bytes())?;
    }
    Ok(())
}

pub fn write_f64_1d(path: &str, data: &[f64]) -> std::io::Result<()> {
    let mut w = BufWriter::new(File::create(path)?);
    write_header(&mut w, "<f8", &format!("({},)", data.len()))?;
    for v in data {
        w.write_all(&v.to_le_bytes())?;
    }
    Ok(())
}

pub fn write_i64_1d(path: &str, data: &[i64]) -> std::io::Result<()> {
    let mut w = BufWriter::new(File::create(path)?);
    write_header(&mut w, "<i8", &format!("({},)", data.len()))?;
    for v in data {
        w.write_all(&v.to_le_bytes())?;
    }
    Ok(())
}

/// Returns (descr, shape, raw little-endian bytes).
fn read_raw(path: &str) -> std::io::Result<(String, Vec<usize>, Vec<u8>)> {
    let mut r = BufReader::new(File::open(path)?);
    let mut magic = [0u8; 8];
    r.read_exact(&mut magic)?;
    assert!(&magic[..6] == b"\x93NUMPY", "{path}: not a .npy file");
    let hlen = if magic[6] == 1 {
        let mut b = [0u8; 2];
        r.read_exact(&mut b)?;
        u16::from_le_bytes(b) as usize
    } else {
        let mut b = [0u8; 4];
        r.read_exact(&mut b)?;
        u32::from_le_bytes(b) as usize
    };
    let mut h = vec![0u8; hlen];
    r.read_exact(&mut h)?;
    let h = String::from_utf8_lossy(&h).to_string();
    assert!(!h.contains("'fortran_order': True"), "{path}: Fortran order not supported");
    let d0 = h.find("'descr':").unwrap() + 8;
    let q1 = h[d0..].find('\'').unwrap() + d0 + 1;
    let q2 = h[q1..].find('\'').unwrap() + q1;
    let descr = h[q1..q2].to_string();
    let s0 = h.find("'shape':").unwrap() + 8;
    let p1 = h[s0..].find('(').unwrap() + s0 + 1;
    let p2 = h[p1..].find(')').unwrap() + p1;
    let shape: Vec<usize> = h[p1..p2].split(',').map(|t| t.trim()).filter(|t| !t.is_empty()).map(|t| t.parse().unwrap()).collect();
    let mut data = Vec::new();
    r.read_to_end(&mut data)?;
    Ok((descr, shape, data))
}

pub fn read_i16_2d(path: &str) -> std::io::Result<(Vec<i16>, usize, usize)> {
    let (descr, shape, raw) = read_raw(path)?;
    assert!(descr == "<i2" && shape.len() == 2, "{path}: expected 2-d int16, got {descr} {shape:?}");
    let v = raw.chunks_exact(2).map(|c| i16::from_le_bytes([c[0], c[1]])).collect();
    Ok((v, shape[0], shape[1]))
}

pub fn read_f64_1d(path: &str) -> std::io::Result<Vec<f64>> {
    let (descr, shape, raw) = read_raw(path)?;
    assert!(descr == "<f8" && shape.len() == 1, "{path}: expected 1-d float64, got {descr} {shape:?}");
    Ok(raw.chunks_exact(8).map(|c| f64::from_le_bytes(c.try_into().unwrap())).collect())
}

pub fn read_i64_1d(path: &str) -> std::io::Result<Vec<i64>> {
    let (descr, shape, raw) = read_raw(path)?;
    assert!(descr == "<i8" && shape.len() == 1, "{path}: expected 1-d int64, got {descr} {shape:?}");
    Ok(raw.chunks_exact(8).map(|c| i64::from_le_bytes(c.try_into().unwrap())).collect())
}
