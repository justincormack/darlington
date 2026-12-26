use engine::{worker, Input, Output};
use std::{hint::black_box, time::Instant};
#[cfg(probe)]
mod meter;
fn rnd(x: &mut u64) -> u32 {
    *x ^= *x << 13;
    *x ^= *x >> 7;
    *x ^= *x << 17;
    (*x >> 16) as u32
}
#[cfg(lookup)]
fn generate(mut s: u64, c: usize) -> Input {
    let (n, b, m, domain) = match c {
        0 => (512, 1, 64, 262144),
        1 => (8192, 1, 4096, 65536),
        2 => (8192, 12, 4096, 65536),
        3 => (32768, 4, 8192, 262144),
        4 => (65536, 1, 128, 4096),
        _ => (1024, 32, 2048, 262144),
    };
    let rows: Vec<_> = (0..n)
        .map(|_| (rnd(&mut s) % domain, rnd(&mut s)))
        .collect();
    let qs = (0..b)
        .map(|_| {
            (0..m)
                .map(|j| {
                    let t = rnd(&mut s);
                    if j % 3 == 0 {
                        t % domain
                    } else {
                        rows[t as usize % (if c == 5 { 16 } else { n })].0
                    }
                })
                .collect()
        })
        .collect();
    (rows, qs)
}
#[cfg(lookup)]
fn expected(x: &Input) -> Output {
    let mut map = std::collections::BTreeMap::new();
    for &(k, v) in &x.0 {
        map.insert(k, u64::from(v) + 1);
    }
    x.1.iter()
        .map(|q| q.iter().map(|k| map.get(k).copied().unwrap_or(0)).collect())
        .collect()
}
#[cfg(lookup)]
fn edges() -> Vec<Input> {
    let mut xs = vec![
        (vec![], vec![]),
        (vec![], vec![vec![], vec![0, 262143]]),
        (
            vec![(0, 1), (262143, 0), (0, u32::MAX)],
            vec![vec![0, 0, 1, 262143], vec![]],
        ),
    ];
    for n in [1, 2, 3, 7, 8, 15, 16, 17, 31, 32, 33, 63, 64, 65, 257, 4097] {
        xs.push((
            (0..n).map(|i| ((i * 1024) % 262144, i)).collect(),
            vec![(0..n).map(|i| ((n - i) * 1024) % 262144).collect()],
        ));
    }
    xs
}
#[cfg(pipeline)]
fn generate(mut s: u64, c: usize) -> Input {
    let n = [1027, 32771, 65539, 131071, 262147, 16381][c];
    let rows = (0..n)
        .map(|i| {
            let a = rnd(&mut s);
            let b = rnd(&mut s);
            engine::Event {
                group: match c {
                    2 if i % 10 != 0 => 0,
                    3 => (i / 128 % 1024) as u16,
                    5 => (a % 8) as u16,
                    _ => (a % 1024) as u16,
                },
                tags: (b >> 16) as u16,
                score: if c == 3 {
                    if i / 512 % 2 == 0 {
                        0
                    } else {
                        u32::MAX
                    }
                } else {
                    rnd(&mut s)
                },
                amount: ((rnd(&mut s) as u64) << 32) | rnd(&mut s) as u64,
            }
        })
        .collect();
    (
        rows,
        [0, 0x80000000, 0x10000000, 1, 0xfc000000, 0][c],
        [1, 65535, 65535, 65535, 1, 65535][c],
    )
}
#[cfg(pipeline)]
fn expected(x: &Input) -> Output {
    let mut groups = std::collections::BTreeMap::new();
    for r in
        x.0.iter()
            .filter(|e| e.score >= x.1)
            .filter(|e| e.tags & x.2 > 0)
    {
        let pair = groups.entry(r.group).or_insert((0, 0u64));
        pair.0 += 1;
        pair.1 = pair.1.wrapping_add(r.amount);
    }
    (0..1024)
        .map(|k| groups.get(&k).copied().unwrap_or_default())
        .collect()
}
#[cfg(pipeline)]
fn edges() -> Vec<Input> {
    let mut xs = vec![];
    for n in [
        0, 1, 2, 3, 4, 7, 8, 15, 16, 17, 31, 32, 33, 63, 64, 65, 257, 4097,
    ] {
        for m in [0, 1, 65535] {
            xs.push((
                (0..n)
                    .map(|i| engine::Event {
                        group: if i % 5 == 0 { 0 } else { 1023 },
                        tags: m,
                        score: u32::MAX,
                        amount: u64::MAX,
                    })
                    .collect(),
                u32::MAX,
                m,
            ));
        }
    }
    xs
}
fn main() {
    let a: Vec<_> = std::env::args()
        .skip(1)
        .map(|x| x.parse::<usize>().unwrap())
        .collect();
    if a.is_empty() {
        for x in edges() {
            assert!(worker(&x) == expected(&x));
        }
        return;
    }
    for &c in &a[3..] {
        let x = generate((a[0] * 41 + c + 1) as u64, c);
        let want = expected(&x);
        #[cfg(probe)]
        {
            let mark = meter::begin();
            let out = black_box(worker(black_box(&x)));
            let bytes = meter::growth(mark);
            assert!(out == want && bytes <= 64 * 1024 * 1024);
            #[cfg(lookup)]
            let (build, batch) = engine::phases(&x);
            #[cfg(pipeline)]
            let (build, batch) = (0, 0);
            println!("{c} {bytes} {build} {batch}");
            continue;
        }
        #[cfg(not(probe))]
        for r in 0..=a[1] {
            let start = Instant::now();
            for _ in 0..a[2] {
                drop(black_box(worker(black_box(&x))));
            }
            let ns = start.elapsed().as_nanos();
            assert!(worker(&x) == want);
            println!("{c} {r} {ns}");
        }
    }
}
