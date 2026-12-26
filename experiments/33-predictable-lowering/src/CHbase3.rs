#![no_std]

use core::arch::x86_64::*;

#[repr(C)]
pub struct ResultPair {
    pub count: u64,
    pub sum: u64,
}

// Each selector pair copies one whole word. Unused pairs copy word zero.
static SELECTORS: [[u8; 8]; 16] = [
    [0, 1, 0, 1, 0, 1, 0, 1],
    [0, 1, 0, 1, 0, 1, 0, 1],
    [2, 3, 0, 1, 0, 1, 0, 1],
    [0, 1, 2, 3, 0, 1, 0, 1],
    [4, 5, 0, 1, 0, 1, 0, 1],
    [0, 1, 4, 5, 0, 1, 0, 1],
    [2, 3, 4, 5, 0, 1, 0, 1],
    [0, 1, 2, 3, 4, 5, 0, 1],
    [6, 7, 0, 1, 0, 1, 0, 1],
    [0, 1, 6, 7, 0, 1, 0, 1],
    [2, 3, 6, 7, 0, 1, 0, 1],
    [0, 1, 2, 3, 6, 7, 0, 1],
    [4, 5, 6, 7, 0, 1, 0, 1],
    [0, 1, 4, 5, 6, 7, 0, 1],
    [2, 3, 4, 5, 6, 7, 0, 1],
    [0, 1, 2, 3, 4, 5, 6, 7],
];

#[inline(always)]
unsafe fn compact_four(words: __m256i, dst: *mut u64, sums: &mut __m256i) -> usize {
    let signs = _mm256_slli_epi64::<63>(words);
    let mask = _mm256_movemask_pd(_mm256_castsi256_pd(signs)) as usize;
    let row = SELECTORS.as_ptr().add(mask);
    let indices = _mm256_cvtepu8_epi32(_mm_loadl_epi64(row.cast()));
    let packed = _mm256_permutevar8x32_epi32(words, indices);
    _mm256_storeu_si256(dst.cast(), packed);

    let odd = _mm256_cmpgt_epi64(_mm256_setzero_si256(), signs);
    *sums = _mm256_add_epi64(*sums, _mm256_and_si256(words, odd));
    mask.count_ones() as usize
}

#[no_mangle]
pub unsafe extern "C" fn work(x: *const u64, n: usize, out: *mut u64) -> ResultPair {
    let mut i = 0usize;
    let mut count = 0usize;
    let mut sums = _mm256_setzero_si256();
    let end = n & !3;
    while i < end {
        let words = _mm256_loadu_si256(x.add(i).cast());
        count = count.wrapping_add(compact_four(words, out.add(count), &mut sums));
        i = i.wrapping_add(4);
    }

    let halves = _mm_add_epi64(_mm256_castsi256_si128(sums), _mm256_extracti128_si256::<1>(sums));
    let mut sum = (_mm_cvtsi128_si64(halves) as u64)
        .wrapping_add(_mm_extract_epi64::<1>(halves) as u64);

    while i < n {
        let word = *x.add(i);
        if word & 1 != 0 {
            *out.add(count) = word;
            count = count.wrapping_add(1);
            sum = sum.wrapping_add(word);
        }
        i = i.wrapping_add(1);
    }
    ResultPair { count: count as u64, sum }
}
