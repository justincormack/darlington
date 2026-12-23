#[cfg(feature = "selection")]
pub mod borrowed;
pub mod idiomatic;
pub mod matched;
#[cfg(feature = "recycle")]
pub mod receiver;
pub mod reduction;

use reduction::sum_words;
use std::hint::black_box;
use std::time::{Duration, Instant};

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Caller {
    Early,
    Required,
    Audit,
}

#[derive(Clone, Copy)]
pub struct Config {
    pub width: usize,
    pub queries: usize,
    pub left: usize,
    pub caller: Caller,
    pub checkpoint: bool,
}

pub enum Report {
    Scan(u8),
    External(Vec<usize>),
}

/// Structural errors apply to the batch. IDs are checked later per interval.
pub fn decode(wire: &[Vec<u8>]) -> Result<[Report; 6], &'static str> {
    if wire.len() == 6 && wire.iter().all(|x| x.len() == 1) {
        return Ok(std::array::from_fn(|i| Report::Scan(wire[i][0])));
    }
    if wire.len() != 12 {
        return Err("frame count");
    }
    let mut buckets = Buckets::default();
    buckets.append(wire)?;
    buckets.finish()
}

#[derive(Default)]
struct Buckets {
    ids: [Vec<usize>; 6],
    counts: [u8; 6],
}

impl Buckets {
    fn append(&mut self, wire: &[Vec<u8>]) -> Result<(), &'static str> {
        for msg in wire {
            let (&tag, body) = msg.split_first().ok_or("empty fragment")?;
            let t = usize::from(tag);
            let (words, tail) = body.as_chunks::<4>();
            if t >= 6 || !tail.is_empty() {
                return Err("fragment");
            }
            self.counts[t] += 1;
            self.ids[t].extend(words.iter().map(|&x| u32::from_le_bytes(x) as usize));
        }
        Ok(())
    }

    fn finish(self) -> Result<[Report; 6], &'static str> {
        if self.counts != [2; 6] {
            return Err("fragment counts");
        }
        Ok(self.ids.map(Report::External))
    }
}

fn initial(i: usize) -> u64 {
    match i % 127 {
        0 => u64::MAX,
        1 => u64::MAX - 1,
        _ => (i as u64)
            .wrapping_mul(6364136223846793005)
            .wrapping_add(1442695040888963407),
    }
}

pub trait Grid: Clone {
    type Message<'a>;
    fn decode(wire: &[Vec<u8>]) -> Result<[Self::Message<'_>; 6], &'static str>;
    #[cfg(feature = "recycle")]
    fn receive<'a>(
        rx: &'a mut receiver::Receiver,
        feed: &mut receiver::Feed<'_>,
    ) -> Result<[Self::Message<'a>; 6], &'static str>;
    fn prepare(n: usize, checkpoint: bool) -> Self;
    fn cells(&self) -> &[u64];
    fn apply(&mut self, width: usize, msg: &Self::Message<'_>) -> bool;
}

fn combine(h: u64, x: u64) -> u64 {
    h.wrapping_mul(31).wrapping_add(x)
}

fn row_totals(cells: &[u64], width: usize) -> Vec<u64> {
    cells.chunks_exact(width).map(sum_words).collect()
}

fn rectangles(cells: &[u64], c: Config, t: usize, results: &mut Vec<u64>) {
    for j in 0..c.queries {
        let first = (t + j) % 3;
        let rows = &cells[first * c.width..(first + 6) * c.width];
        let mut v = 0u64;
        for row in rows.chunks_exact(c.width) {
            v = v.wrapping_add(sum_words(&row[c.left..c.left + c.width - 1]));
        }
        results.push(v);
    }
}

#[derive(Default)]
pub struct Sample {
    pub times: [Duration; 6],
    pub digest: u64,
    pub replacements: usize,
}

pub fn service<G: Grid, const TRACE: bool>(
    c: Config,
    wire: &[Vec<u8>],
) -> Result<Sample, &'static str> {
    stream::<G, TRACE, false>(c, wire, &mut Vec::new())
}

/// Repeat the same workload for timing. Storage is private to one batch.
/// Only the reuse policy keeps finished snapshots between streams.
pub fn batch<G: Grid, const TRACE: bool, const REUSE: bool>(
    c: Config,
    wire: &[Vec<u8>],
    streams: usize,
) -> Result<Sample, &'static str> {
    let mut saved = Vec::new();
    let mut total = Sample::default();
    for _ in 0..streams {
        let s = stream::<G, TRACE, REUSE>(c, wire, &mut saved)?;
        total.digest = total.digest.wrapping_add(s.digest);
        total.replacements += s.replacements;
        for (t, x) in total.times.iter_mut().zip(s.times) {
            *t += x;
        }
    }
    if REUSE {
        let release = Instant::now();
        drop(saved);
        total.times[5] += release.elapsed();
    }
    Ok(total)
}

fn snapshot<G: Grid>(saved: &mut Vec<G>, slot: usize, grid: &G) {
    if let Some(old) = saved.get_mut(slot) {
        old.clone_from(grid);
    } else {
        saved.push(grid.clone());
    }
}

// A batch fixes both shape and caller. Required consumes slot 0 after
// each update. Audit consumes slots 0 and 1 only at the end of the stream.
#[inline(never)]
fn stream<G: Grid, const TRACE: bool, const REUSE: bool>(
    c: Config,
    wire: &[Vec<u8>],
    saved: &mut Vec<G>,
) -> Result<Sample, &'static str> {
    if !(1..=65536).contains(&c.width) || c.left > 1 {
        return Err("shape");
    }
    let start = Instant::now();
    let mut grid = G::prepare(8 * c.width, c.checkpoint);
    #[cfg(feature = "recycle")]
    let mut receiver = receiver::Receiver::default();
    #[cfg(feature = "recycle")]
    let frames = receiver.read::<G>(wire)?;
    #[cfg(not(feature = "recycle"))]
    let frames = G::decode(wire)?;
    let mut stats = Sample::default();
    stats.times[0] = start.elapsed();
    let mut h = 0;
    for (t, msg) in frames.iter().enumerate() {
        let i = (t + 1) * c.width - 1;
        let a = Instant::now();
        if c.caller == Caller::Audit && (t == 0 || t == 2) {
            if REUSE {
                snapshot(saved, t / 2, &grid);
            } else {
                saved.push(grid.clone());
            }
        }
        let pre = if TRACE {
            Some(grid.cells().as_ptr())
        } else {
            None
        };
        let (old, ok) = if REUSE && c.caller == Caller::Required {
            snapshot(saved, 0, &grid);
            let ok = grid.apply(c.width, msg);
            (black_box(saved[0].cells())[i], ok)
        } else if c.caller == Caller::Required {
            let previous = grid.clone();
            let ok = grid.apply(c.width, msg);
            (black_box(previous.cells())[i], ok)
        } else {
            let old = grid.cells()[i];
            (old, grid.apply(c.width, msg))
        };
        let b = Instant::now();
        let mut results = row_totals(grid.cells(), c.width);
        let d = Instant::now();
        rectangles(grid.cells(), c, t, &mut results);
        let e = Instant::now();
        if let Some(ptr) = pre {
            stats.replacements += usize::from(grid.cells().as_ptr() != ptr);
            println!(
                "[{ok},{old},{:?},{:?},{:?}]",
                grid.cells(),
                &results[..8],
                &results[8..]
            );
        }
        h = results
            .into_iter()
            .fold(combine(h, old).wrapping_add(ok as u64), combine);
        let f = Instant::now();
        stats.times[1] += b - a;
        stats.times[2] += (d - b) + (f - e);
        stats.times[3] += e - d;
    }
    let inspect = Instant::now();
    let archive = if c.caller == Caller::Audit {
        saved.as_slice()
    } else {
        &[]
    };
    for old in archive {
        h = row_totals(old.cells(), c.width)
            .into_iter()
            .fold(h, combine);
    }
    if TRACE {
        println!("{:?}", archive.iter().map(Grid::cells).collect::<Vec<_>>());
    }
    let release = Instant::now();
    if !REUSE {
        drop(std::mem::take(saved));
    }
    drop(grid);
    stats.times[4] = release - inspect;
    stats.times[5] = release.elapsed();
    stats.digest = h;
    Ok(stats)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn malformed_batches() {
        let good: Vec<_> = (0..6).chain(0..6).map(|x| vec![x]).collect();
        assert!(decode(&good).is_ok());
        #[cfg(feature = "selection")]
        assert!(borrowed::Borrowed::decode(&good).is_ok());
        for bad in [vec![], good[..11].to_vec(), vec![vec![]; 6]] {
            assert!(decode(&bad).is_err());
            #[cfg(feature = "selection")]
            assert!(borrowed::Borrowed::decode(&bad).is_err());
        }
        for first in [vec![], vec![0, 1], vec![6], vec![1]] {
            let mut bad = good.clone();
            bad[0] = first;
            assert!(decode(&bad).is_err());
            #[cfg(feature = "selection")]
            assert!(borrowed::Borrowed::decode(&bad).is_err());
        }
    }
}
