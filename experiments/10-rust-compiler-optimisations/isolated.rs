use activity_grid::reduction::sum_words;
use std::hint::black_box;
use std::time::Instant;

// Deliberate boundary for comparison with inlined rectangles.
#[inline(never)]
fn kernel(words: &[u64]) -> u64 {
    sum_words(words)
}

fn main() {
    let n: usize = std::env::args().nth(1).unwrap().parse().unwrap();
    let data: Vec<_> = (0..=n as u64).map(|x| u64::MAX - x).collect();
    let words = &data[1..];
    let oracle = words.iter().map(|&x| x as u128).sum::<u128>() as u64;
    let reps = 4096;
    for _ in 0..64 {
        assert_eq!(kernel(black_box(words)), oracle);
    }
    let start = Instant::now();
    let mut total = 0u64;
    for _ in 0..reps {
        total = total.wrapping_add(kernel(black_box(words)));
    }
    let ns = start.elapsed().as_nanos();
    assert_eq!(total, oracle.wrapping_mul(reps));
    println!("{reps} {ns} {total}");
}
