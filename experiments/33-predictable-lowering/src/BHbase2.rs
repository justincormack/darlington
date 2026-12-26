#![no_std]

use core::arch::x86_64::*;

#[inline(always)]
unsafe fn count_four(
    words: __m256i,
    table: __m256i,
    mask: __m256i,
) -> __m256i {
    let low = _mm256_and_si256(words, mask);
    let high = _mm256_and_si256(_mm256_srli_epi16::<4>(words), mask);
    let bytes = _mm256_add_epi8(
        _mm256_shuffle_epi8(table, low),
        _mm256_shuffle_epi8(table, high),
    );
    _mm256_sad_epu8(bytes, _mm256_setzero_si256())
}

#[inline(always)]
unsafe fn horizontal_sum(sums: __m256i) -> u32 {
    let pair = _mm_add_epi64(
        _mm256_castsi256_si128(sums),
        _mm256_extracti128_si256::<1>(sums),
    );
    _mm_cvtsi128_si32(_mm_add_epi64(pair, _mm_srli_si128::<8>(pair))) as u32
}

#[inline(always)]
unsafe fn prefix_count(x: *const u64, word: usize, bits: u32) -> u32 {
    let mask = 1u64.wrapping_shl(bits).wrapping_sub(1);
    (*x.add(word) & mask).count_ones()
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

    let mut j = 0usize;
    while j < m {
        let query = q.add(j.wrapping_mul(2));
        let lo = *query;
        let hi = *query.add(1);
        let start = (lo >> 6) as usize;
        let end = (hi >> 6) as usize;
        let vector_end = end.wrapping_sub(end.wrapping_sub(start) & 3);

        let mut i = start;
        let mut sums = _mm256_setzero_si256();
        while i < vector_end {
            let words = _mm256_loadu_si256(x.add(i).cast());
            sums = _mm256_add_epi64(sums, count_four(words, table, mask));
            i = i.wrapping_add(4);
        }

        let mut total = horizontal_sum(sums);
        while i < end {
            total = total.wrapping_add((*x.add(i)).count_ones());
            i = i.wrapping_add(1);
        }

        // Same-word intervals can wrap temporarily after the subtraction.
        if lo & 63 != 0 {
            total = total.wrapping_sub(prefix_count(x, start, lo & 63));
        }
        if hi & 63 != 0 {
            total = total.wrapping_add(prefix_count(x, end, hi & 63));
        }
        *out.add(j) = total;
        j = j.wrapping_add(1);
    }
}
