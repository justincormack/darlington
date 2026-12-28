#![no_std]

/// Commit the canonical scratch prefix after validation, seed and fold.
/// All operand reads finish in disjoint scratch processing before this call.
/// Even if out equals the first operand, no input changes until success.
///
/// # Safety
/// cap and len are at most 4097. out has cap writable words and scratch
/// has len initialized readable words. Nonempty ranges are disjoint,
/// aligned, nonwrapping, each within one allocation, with no conflicting
/// accesses or references. Empty ranges may be null.
#[no_mangle]
pub unsafe extern "C" fn publish(out: *mut u64, cap: u64, scratch: *const u64, len: u64) -> u64 {
    if len > cap {
        return u64::MAX - 2;
    }
    let mut i = 0;
    while i < len {
        let j = i as usize;
        unsafe { out.add(j).write(scratch.add(j).read()) };
        // Identity through 4097, keeping the loop scalar.
        i = (i + 1) & 8191;
    }
    len
}
