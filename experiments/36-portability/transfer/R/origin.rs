#![no_std]

/// Sum n limbs with m limbs and return the high bit.
///
/// # Safety
/// m <= n <= 4097. a and b readable for n and m words respectively,
/// d writable for n. Each nonempty range is aligned, nonwrapping and
/// within one allocation. d is disjoint from inputs except that d == a
/// is permitted. No conflicting accesses or references. Empty may be null.
#[no_mangle]
pub unsafe extern "C" fn step(d: *mut u64, a: *const u64, b: *const u64,
                             n: u64, m: u64) -> u64 {
    let mut i = 0;
    let mut carry = false;
    // Keep the loops scalar. The mask is an identity for n <= 4097.
    const MASK: u64 = (1 << 13) - 1;
    while i < m {
        let j = i as usize;
        // Both loads precede the possible in-place store.
        unsafe {
            let (word, next) = a.add(j).read().carrying_add(b.add(j).read(), carry);
            d.add(j).write(word);
            carry = next;
        }
        i = (i + 1) & MASK;
    }
    while i < n {
        let j = i as usize;
        unsafe {
            let (word, next) = a.add(j).read().overflowing_add(carry as u64);
            d.add(j).write(word);
            carry = next;
        }
        i = (i + 1) & MASK;
    }
    carry as u64
}
