#![no_std]

#[inline]
unsafe fn count(x: *const u64, lo: usize, hi: usize) -> u32 {
    let (mut i, end) = (lo / 64, hi / 64);
    let mut result = 0u32;
    // Full words only, no shared index or cross-query reuse.  Each nibble
    // indexes a 16-byte table replicated for both 128-bit shuffle lanes.
    use core::arch::x86_64::*;
    if i + 4 <= end {
        let lut = _mm256_setr_epi8(
            0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2, 3, 2, 3, 3, 4, 0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2, 3, 2,
            3, 3, 4,
        );
        let mask = _mm256_set1_epi8(15);
        let zero = _mm256_setzero_si256();
        let mut lanes = zero;
        while i + 4 <= end {
            let w = _mm256_loadu_si256(x.add(i).cast());
            let low = _mm256_shuffle_epi8(lut, _mm256_and_si256(w, mask));
            let high = _mm256_shuffle_epi8(lut, _mm256_and_si256(_mm256_srli_epi16::<4>(w), mask));
            let sums = _mm256_sad_epu8(_mm256_add_epi8(low, high), zero);
            lanes = _mm256_add_epi64(lanes, sums);
            i += 4;
        }
        result = (_mm256_extract_epi64::<0>(lanes)
            + _mm256_extract_epi64::<1>(lanes)
            + _mm256_extract_epi64::<2>(lanes)
            + _mm256_extract_epi64::<3>(lanes)) as u32;
    }
    while i < end {
        result = result.wrapping_add((*x.add(i)).count_ones());
        i += 1;
    }
    if lo % 64 != 0 {
        result = result.wrapping_sub((*x.add(lo / 64) & ((1 << (lo % 64)) - 1)).count_ones());
    }
    if hi % 64 != 0 {
        result = result.wrapping_add((*x.add(end) & ((1 << (hi % 64)) - 1)).count_ones());
    }
    result
}

#[no_mangle]
pub unsafe extern "C" fn work(
    x: *const u64,
    _n: usize,
    q: *const u32,
    m: usize,
    out: *mut u32,
    _scratch: *mut u32,
) {
    for j in 0..m {
        *out.add(j) = count(x, *q.add(2 * j) as usize, *q.add(2 * j + 1) as usize);
    }
}
