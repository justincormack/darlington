#![no_std]

#[inline(never)]
fn diff(old: u64, new: u64) -> u64 {
    (old ^ new).count_ones() as u64
}

/// # Safety
/// For n >= 2, x must point to n readable, aligned u64 words.
#[no_mangle]
pub unsafe extern "C" fn work(x: *const u64, n: usize) -> u64 {
    if n < 2 {
        return 0;
    }

    let mut previous = *x;
    let mut sum = 0u64;
    let mut i = 1usize;
    while i < n {
        let current = *x.add(i);
        sum = sum.wrapping_add(diff(previous, current));
        previous = current;
        i = i.wrapping_add(1);
    }
    sum
}
