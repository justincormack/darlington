#![no_std]

#[inline(always)]
fn changed_bits(old: u64, new: u64) -> u64 {
    old ^ new
}

#[inline(never)]
fn diff(old: u64, new: u64) -> u64 {
    changed_bits(old, new).count_ones() as u64
}

#[no_mangle]
pub unsafe extern "C" fn work(x: *const u64, n: usize) -> u64 {
    if n < 2 {
        return 0;
    }

    let mut old = x.read();
    let mut sum = 0u64;
    let mut i = 1usize;
    while i < n {
        let new = x.add(i).read();
        sum = sum.wrapping_add(diff(old, new));
        old = new;
        i = i.wrapping_add(1);
    }
    sum
}
