#![no_std]

/// Commit the canonical result after validation and all operand reads.
/// Until now only disjoint scratch has changed, so an output at operand
/// zero still holds the input. An overflow leaves it unchanged too.
///
/// # Safety
/// cap and len are at most 4097. out has cap writable words and scratch
/// has len initialized readable words. Ranges are aligned, disjoint,
/// nonwrapping and each within one allocation. Empty ranges may be null.
/// No conflicting accesses or references.
#[no_mangle]
pub unsafe extern "C" fn publish(out: *mut u64, cap: u64, scratch: *const u64, len: u64) -> u64 {
    if len > cap {
        return u64::MAX - 2;
    }
    let mut i = 0;
    while i < len {
        let j = i as usize;
        unsafe { out.add(j).write(scratch.add(j).read()) };
        // The mask preserves all counts through 4097 and favors a scalar loop.
        i = (i + 1) & 8191;
    }
    len
}
