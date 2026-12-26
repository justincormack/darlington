#[no_mangle]
pub unsafe extern "C" fn worker(x: *const u64, n: usize) -> u64 {
    if n < 2 {
        return 0;
    }

    let mut last = *x;
    let mut next = x.add(1);
    let mut remaining = n - 1;
    let mut sum = 0u64;

    while remaining != 0 {
        let word = *next;
        sum += (last ^ word).count_ones() as u64;
        last = word;
        next = next.add(1);
        remaining -= 1;
    }

    sum
}
