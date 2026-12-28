#![no_std]

/// Copy n limbs and return the length excluding high zero limbs.
///
/// # Safety
/// n <= 4096. For n > 0, a and d point to disjoint aligned ranges of
/// n words, each within one allocation. Input is initialized and readable,
/// destination writable, with no conflicting accesses. Empty may be null.
#[no_mangle]
pub unsafe extern "C" fn seed(d: *mut u64, a: *const u64, n: u64) -> u64 {
    let mut i = 0;
    let mut len = 0;
    while i < n {
        let j = i as usize;
        // j < n, and neither pointer is touched when n is zero.
        let word = unsafe { a.add(j).read() };
        unsafe { d.add(j).write(word) };
        // The mask preserves all counts through 4096 and favors a scalar loop.
        i = (i + 1) & 8191;
        if word != 0 {
            len = i;
        }
    }
    len
}
