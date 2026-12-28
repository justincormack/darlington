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
    use core::arch::x86_64::_addcarry_u64;

    let mut i = 0;
    let mut carry = 0u8;
    // Restore and save carry once per eight overlapping words.
    // Every index in the inner loop is strictly below m.
    let grouped = m & !7;
    while i < grouped {
        for offset in 0..8 {
            let j = (i + offset) as usize;
            let mut word = 0;
            unsafe {
                carry = _addcarry_u64(carry, a.add(j).read(), b.add(j).read(), &mut word);
                d.add(j).write(word);
            }
        }
        i += 8;
    }
    while i < m {
        let j = i as usize;
        // The temporary avoids a mutable reference to the possible input.
        let mut word = 0;
        unsafe {
            carry = _addcarry_u64(carry, a.add(j).read(), b.add(j).read(), &mut word);
            d.add(j).write(word);
        }
        i += 1;
    }
    while i < n {
        let j = i as usize;
        let mut word = 0;
        unsafe {
            carry = _addcarry_u64(carry, a.add(j).read(), 0, &mut word);
            d.add(j).write(word);
        }
        i += 1;
    }
    carry as u64
}
