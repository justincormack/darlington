#![no_std]

/// Commit the canonical result after validation and all input reads.
/// The fold only writes disjoint scratch, so out may still hold operand
/// zero until this function succeeds, even when the last add overflows.
///
/// # Safety
/// cap and len are at most 4097. The cap writable words at out and
/// len initialized readable words at scratch form disjoint aligned
/// ranges, each nonwrapping and within one allocation. Empty ranges
/// may be null. No conflicting accesses or references.
#[no_mangle]
pub unsafe extern "C" fn publish(out: *mut u64, cap: u64,
                                scratch: *const u64, len: u64) -> u64 {
    if len > cap {
        return u64::MAX - 2;
    }
    let mut i = 0;
    while i < len {
        let j = i as usize;
        // j < len <= cap. Empty ranges never enter this loop.
        unsafe { out.add(j).write(scratch.add(j).read()) };
        // Identity through 4097, keeping the copy loop scalar.
        i = (i + 1) & 8191;
    }
    len
}
