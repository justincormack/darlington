#![no_std]

#[repr(C)]
pub struct Desc {
    p: *const u64,
    n: u64,
    cap: u64,
}

unsafe extern "C" {
    fn step(d: *mut u64, a: *const u64, b: *const u64, n: u64, m: u64) -> u64;
}

/// Accumulate validated inputs in scratch and return the minimal length.
///
/// # Safety
/// count, live <= 4096. s has 4097 writable words with a readable canonical
/// prefix of live words. xs has count readable descriptors, each n <= cap
/// <= 4096 with n readable words at p. Each range is aligned and within a
/// single allocation. Empty ranges may be null. Scratch is disjoint from
/// all inputs and descriptors. No conflicting accesses or references.
#[no_mangle]
pub unsafe extern "C" fn fold(s: *mut u64, live: u64, xs: *const Desc, count: u64) -> u64 {
    // The initialized prefix represents the exact sum, possibly padded.
    let mut span = live;
    let mut i = 0;
    while i < count {
        let x = unsafe { xs.add(i as usize).read() };
        i += 1;
        if x.n == 0 {
            continue;
        }
        while span < x.n {
            unsafe { s.add(span as usize).write(0) };
            // Identity through 4096, keeping the loop scalar.
            span = (span + 1) & 8191;
        }
        let carry = unsafe { step(s, s, x.p, span, x.n) };
        if carry != 0 {
            // At most 4097 summands of <= 4096 limbs fit in 4097 limbs.
            // A carry therefore implies span <= 4096.
            unsafe { s.add(span as usize).write(carry) };
            span += 1;
        }
    }
    while span != 0 && unsafe { s.add((span - 1) as usize).read() } == 0 {
        span -= 1;
    }
    span
}
