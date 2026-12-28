#![no_std]

/// Commit a canonical sum after validation, seed and fold have finished.
/// All input reads precede this call, so out may replace the first operand.
/// Until the capacity check passes, only disjoint scratch has been modified.
///
/// # Safety
/// cap and len are at most 4097. out is writable for cap words, scratch
/// initialized and readable for len. Both ranges are disjoint and aligned,
/// each within one allocation. Empty ranges may be null. No conflicting
/// accesses or references.
#[no_mangle]
pub unsafe extern "C" fn publish(out: *mut u64, cap: u64, scratch: *const u64, len: u64) -> u64 {
    if len > cap {
        return u64::MAX - 2;
    }
    let mut i = 0;
    while i < len {
        let j = i as usize;
        unsafe { out.add(j).write(scratch.add(j).read()) };
        // Identity up to 4097, keeping the copy scalar.
        i = (i + 1) & 8191;
    }
    len
}
