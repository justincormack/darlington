#![no_std]
#[repr(C)]
pub struct Pair {
    pub count: usize,
    pub sum: u64,
}

#[no_mangle]
pub unsafe extern "C" fn work(x: *const u64, n: usize, out: *mut u64) -> Pair {
    let mut k = 0usize;
    let mut s = 0u64;
    for i in 0..n {
        let v = *x.add(i);
        *out.add(k) = v;
        k += (v & 1) as usize;
        s = s.wrapping_add(if v & 1 != 0 { v } else { 0 });
    }
    Pair { count: k, sum: s }
}
