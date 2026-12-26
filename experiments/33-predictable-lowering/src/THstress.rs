#![no_std]

#[inline(never)]
fn diff(old: u64, new: u64) -> u64 {
    (old ^ new).count_ones() as u64
}

#[no_mangle]
pub unsafe extern "C" fn work(x: *const u64, n: usize) -> u64 {
    if n < 2 {
        return 0;
    }

    let mut old = x.read();
    let mut sum0 = 0u64;
    let mut sum1 = 0u64;
    let mut i = 1usize;
    while i < n.wrapping_sub(1) {
        let first = x.add(i).read();
        sum0 = sum0.wrapping_add(diff(old, first));
        i = i.wrapping_add(1);

        let second = x.add(i).read();
        sum1 = sum1.wrapping_add(diff(first, second));
        old = second;
        i = i.wrapping_add(1);
    }
    if i < n {
        let new = x.add(i).read();
        sum0 = sum0.wrapping_add(diff(old, new));
    }
    sum0.wrapping_add(sum1)
}
