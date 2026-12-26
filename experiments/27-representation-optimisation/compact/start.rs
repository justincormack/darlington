#![no_std]

#[repr(C)]
pub struct Result { pub count: usize, pub sum: u64 }

#[no_mangle]
pub unsafe extern "C" fn work(x: *const u64, n: usize, out: *mut u64) -> Result {
    let mut count = 0;
    let mut sum = 0u64;
    for i in 0..n {
        let word = *x.add(i);
        if word & 1 != 0 {
            *out.add(count) = word;
            sum = sum.wrapping_add(word);
            count += 1;
        }
    }
    Result { count, sum }
}
