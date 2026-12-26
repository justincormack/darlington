#![no_std]

#[inline]
unsafe fn count(x: *const u64, lo: usize, hi: usize) -> u32 {
    let (mut i, end) = (lo / 64, hi / 64);
    let mut result = 0u32;
    while i < end {
        result = result.wrapping_add((*x.add(i)).count_ones());
        i += 1;
    }
    if lo % 64 != 0 {
        result = result.wrapping_sub((*x.add(lo / 64) & ((1 << (lo % 64)) - 1)).count_ones());
    }
    if hi % 64 != 0 {
        result = result.wrapping_add((*x.add(end) & ((1 << (hi % 64)) - 1)).count_ones());
    }
    result
}

#[no_mangle]
pub unsafe extern "C" fn work(x: *const u64, _n: usize, q: *const u32, m: usize,
                              out: *mut u32, _scratch: *mut u32) {
    for j in 0..m {
        *out.add(j) = count(x, *q.add(2*j) as usize, *q.add(2*j+1) as usize);
    }
}
