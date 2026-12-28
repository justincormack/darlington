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
    let mut carry = 0u128;
    while i < m && i < n {
        let j = i as usize;
        // Both loads precede the possible in-place store.
        unsafe {
            let sum = a.add(j).read() as u128 + b.add(j).read() as u128 + carry;
            d.add(j).write(sum as u64);
            carry = sum >> 64;
        }
        i += 1;
    }
    while i < n {
        let j = i as usize;
        unsafe {
            let sum = a.add(j).read() as u128 + carry;
            d.add(j).write(sum as u64);
            carry = sum >> 64;
        }
        i += 1;
    }
    carry as u64
}
