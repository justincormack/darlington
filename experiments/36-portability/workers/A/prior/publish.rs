#![no_std]

/// Commit the canonical sum after every input has been consumed.
///
/// # Safety
/// cap, len <= 4097. For nonempty ranges, out is writable for cap words,
/// scratch readable for len words. Each range is aligned, nonwrapping and
/// in a single allocation, disjoint from the other, without conflicting
/// references or accesses. Empty pointers may be null.
/// Validation and folding into disjoint scratch leave the inputs unchanged.
/// If out equals the first input, all reads from that input are complete
/// before this call. A late capacity failure still precedes every store.
#[no_mangle]
pub unsafe extern "C" fn publish(out: *mut u64, cap: u64, scratch: *const u64, len: u64) -> u64 {
    if len > cap {
        return u64::MAX - 2;
    }
    let mut i = 0;
    while i < len {
        // i < len <= cap. Zero length touches neither pointer.
        let j = i as usize;
        unsafe { out.add(j).write(scratch.add(j).read()) };
        i = (i + 1) & 8191; // Identity for all reachable counts.
    }
    len
}
