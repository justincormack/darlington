#![no_std]
#[inline]
unsafe fn at(x: *const u64, pref: *const u32, p: u32) -> u32 {
    let i = (p / 64) as usize;
    let r = p % 64;
    let mut count = *pref.add(i);
    if r > 0 {
        count += (*x.add(i) & ((1u64 << r) - 1)).count_ones();
    }
    count
}

#[no_mangle]
pub unsafe extern "C" fn work(
    x: *const u64,
    n: usize,
    q: *const u32,
    m: usize,
    out: *mut u32,
    pref: *mut u32,
) {
    let mut count = 0u32;
    *pref = count;
    for i in 0..n {
        count += (*x.add(i)).count_ones();
        *pref.add(i + 1) = count;
    }
    for i in 0..m {
        let a = at(x, pref, *q.add(2 * i));
        let b = at(x, pref, *q.add(2 * i + 1));
        *out.add(i) = b.wrapping_sub(a);
    }
}
