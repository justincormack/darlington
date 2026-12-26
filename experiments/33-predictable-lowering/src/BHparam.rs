#![no_std]

use core::arch::x86_64::*;

#[inline(always)]
unsafe fn prefix_count(x: *const u64, word: usize, bits: u32) -> u32 {
    if bits == 0 {
        return 0;
    }
    let mask = 1u64.wrapping_shl(bits).wrapping_sub(1);
    (*x.add(word) & mask).count_ones()
}

#[inline(always)]
unsafe fn shift_words<const SHIFT: i32>(words: __m256i) -> __m256i {
    _mm256_srli_epi16::<SHIFT>(words)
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
    let table = _mm256_broadcastsi128_si256(_mm_setr_epi8(
        0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2, 3, 2, 3, 3, 4,
    ));
    let mask = _mm256_set1_epi8(15);
    let zero = _mm256_setzero_si256();

    let mut j = 0usize;
    while j < m {
        let pair = q.add(j.wrapping_mul(2));
        let lo = *pair;
        let hi = *pair.add(1);
        let first = (lo >> 6) as usize;
        let end = (hi >> 6) as usize;

        let mut i = first;
        let mut sums = zero;
        while end.wrapping_sub(i) >= 4 {
            let words = _mm256_loadu_si256(x.add(i).cast());
            let low = _mm256_and_si256(words, mask);
            let high = _mm256_and_si256(shift_words::<4>(words), mask);
            let counts = _mm256_add_epi8(
                _mm256_shuffle_epi8(table, low),
                _mm256_shuffle_epi8(table, high),
            );
            sums = _mm256_add_epi64(sums, _mm256_sad_epu8(counts, zero));
            i = i.wrapping_add(4);
        }

        let halves = _mm_add_epi64(
            _mm256_castsi256_si128(sums),
            _mm256_extracti128_si256::<1>(sums),
        );
        let total = _mm_add_epi64(halves, _mm_srli_si128::<8>(halves));
        let mut count = _mm_cvtsi128_si64(total) as u32;
        while i < end {
            count = count.wrapping_add((*x.add(i)).count_ones());
            i = i.wrapping_add(1);
        }

        // For a single word the two prefixes form the entire difference.
        count = count.wrapping_sub(prefix_count(x, first, lo & 63));
        count = count.wrapping_add(prefix_count(x, end, hi & 63));
        *out.add(j) = count;
        j = j.wrapping_add(1);
    }
}
