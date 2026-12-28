#![no_std]

/// Copy every limb and return the length without high zero limbs.
///
/// # Safety
/// n <= 4096. For nonzero n, a and d must refer to disjoint, aligned
/// ranges of n words, each within one allocation. The source must be
/// readable and initialized and the destination writable. No conflicting
/// accesses or references. Empty ranges may use null pointers.
#[no_mangle]
pub unsafe extern "C" fn seed(d: *mut u64, a: *const u64, n: u64) -> u64 {
    let mut len = 0;
    let mut i = 0;
    while i < n {
        let j = i as usize;
        // Both accesses are within the nonempty ranges above.
        // Keep the copy loop scalar under autovectorization.
        let word = unsafe { a.add(j).read_volatile() };
        unsafe { d.add(j).write(word) };
        i += 1;
        if word != 0 {
            len = i;
        }
    }
    len
}
