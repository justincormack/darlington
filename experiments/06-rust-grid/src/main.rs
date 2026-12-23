use activity_grid::{
    Caller, Config, Grid,
    idiomatic::Owned,
    matched::{Matched, Native, Seen},
    service,
};
use std::hint::black_box;
use std::io::{self, BufRead};
use std::time::{Duration, Instant};

fn bench<G: Grid>(c: Config, wire: &[Vec<u8>], count: &str) -> Result<(), String> {
    bench_batch::<G, false>(c, wire, count)
}

fn bench_batch<G: Grid, const REUSE: bool>(
    c: Config,
    wire: &[Vec<u8>],
    count: &str,
) -> Result<(), String> {
    if count == "test" {
        let s = if REUSE {
            activity_grid::batch::<G, true, REUSE>(c, wire, 1)?
        } else {
            service::<G, true>(c, wire)?
        };
        println!("{}", s.digest);
        eprintln!("{}", s.replacements);
        return Ok(());
    }
    let (count, streams) = count.split_once('x').unwrap_or((count, "1"));
    let streams = streams.parse().map_err(|_| "streams")?;
    let reps: usize = count.parse().map_err(|_| "count")?;
    let mut times = [Duration::ZERO; 7];
    let mut h = 0u64;
    for i in 0..reps + 3 {
        let start = Instant::now();
        let s = activity_grid::batch::<G, false, REUSE>(black_box(c), black_box(wire), streams)?;
        let total = start.elapsed();
        black_box(s.digest);
        if i >= 3 {
            times[0] += total;
            for (a, b) in times[1..].iter_mut().zip(s.times) {
                *a += b;
            }
            h = h.wrapping_add(s.digest);
        }
    }
    for t in times {
        print!("{} ", t.as_nanos());
    }
    println!("{h}");
    Ok(())
}

fn main() -> Result<(), String> {
    let args: Vec<_> = std::env::args().skip(1).collect();
    let [kind, source, caller, width, q, x, reps] = args.as_slice() else {
        return Err("expected variant source caller width queries left reps|test".into());
    };
    let c = Config {
        caller: match caller.as_str() {
            "early" => Caller::Early,
            "required" => Caller::Required,
            "audit" => Caller::Audit,
            _ => return Err("caller".into()),
        },
        width: width.parse().map_err(|_| "width")?,
        queries: q.parse().map_err(|_| "queries")?,
        left: x.parse().map_err(|_| "left")?,
        checkpoint: match source.as_str() {
            "direct" => false,
            "checkpoint" => true,
            _ => return Err("source".into()),
        },
    };
    let mut wire = Vec::new();
    for line in io::stdin().lock().lines() {
        let line = line.map_err(|e| e.to_string())?;
        if !line.is_ascii() || line.len() % 2 != 0 {
            return Err("hex length".into());
        }
        wire.push(
            (0..line.len())
                .step_by(2)
                .map(|i| u8::from_str_radix(&line[i..i + 2], 16).map_err(|_| "hex"))
                .collect::<Result<Vec<_>, _>>()?,
        );
    }
    match kind.as_str() {
        #[cfg(feature = "selection")]
        "borrowed" => bench_batch::<activity_grid::borrowed::Borrowed, false>(c, &wire, reps),
        #[cfg(feature = "selection")]
        "reused" => bench_batch::<activity_grid::borrowed::Borrowed, true>(c, &wire, reps),
        "native" => bench::<Native>(c, &wire, reps),
        "seen" => bench::<Seen>(c, &wire, reps),
        "idiomatic" => bench::<Owned>(c, &wire, reps),
        "matched" => bench::<Matched>(c, &wire, reps),
        _ => Err("variant".into()),
    }
}
