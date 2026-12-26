#![no_std]

use core::arch::x86_64::*;

#[repr(C)]
pub struct ResultPair {
    pub count: u64,
    pub sum: u64,
}

// Each selected qword contributes its low and high dword in that order.
// Uncommitted lanes may repeat qword zero.
static SELECTORS: [[u8; 8]; 16] = [
    [0, 1, 0, 1, 0, 1, 0, 1], // 0000
    [0, 1, 0, 1, 0, 1, 0, 1], // 0001
    [2, 3, 0, 1, 0, 1, 0, 1], // 0010
    [0, 1, 2, 3, 0, 1, 0, 1], // 0011
    [4, 5, 0, 1, 0, 1, 0, 1], // 0100
    [0, 1, 4, 5, 0, 1, 0, 1], // 0101
    [2, 3, 4, 5, 0, 1, 0, 1], // 0110
    [0, 1, 2, 3, 4, 5, 0, 1], // 0111
    [6, 7, 0, 1, 0, 1, 0, 1], // 1000
    [0, 1, 6, 7, 0, 1, 0, 1], // 1001
    [2, 3, 6, 7, 0, 1, 0, 1], // 1010
    [0, 1, 2, 3, 6, 7, 0, 1], // 1011
    [4, 5, 6, 7, 0, 1, 0, 1], // 1100
    [0, 1, 4, 5, 6, 7, 0, 1], // 1101
    [2, 3, 4, 5, 6, 7, 0, 1], // 1110
    [0, 1, 2, 3, 4, 5, 6, 7], // 1111
];

#[inline(always)]
unsafe fn pack(words: __m256i, mask: usize) -> __m256i {
    let row = SELECTORS.as_ptr().add(mask);
    let bytes = _mm_loadl_epi64(row.cast());
    _mm256_permutevar8x32_epi32(words, _mm256_cvtepu8_epi32(bytes))
}

#[inline(always)]
unsafe fn horizontal_sum(sums: __m256i) -> u64 {
    let low = _mm256_castsi256_si128(sums);
    let high = _mm256_extracti128_si256::<1>(sums);
    let pairs = _mm_add_epi64(low, high);
    let total = _mm_add_epi64(pairs, _mm_srli_si128::<8>(pairs));
    _mm_cvtsi128_si64(total) as u64
}

#[inline(always)]
unsafe fn process_group(
    x: *const u64,
    out: *mut u64,
    mut count: usize,
    mut sums: __m256i,
) -> (usize, __m256i) {
    let words = _mm256_loadu_si256(x.cast());
    let signs = _mm256_slli_epi64::<63>(words);
    let mask = _mm256_movemask_pd(_mm256_castsi256_pd(signs)) as usize;

    _mm256_storeu_si256(out.add(count).cast(), pack(words, mask));
    count = count.wrapping_add(mask.count_ones() as usize);

    let odd = _mm256_cmpgt_epi64(_mm256_setzero_si256(), signs);
    sums = _mm256_add_epi64(sums, _mm256_and_si256(words, odd));
    (count, sums)
}

#[no_mangle]
pub unsafe extern "C" fn work(x: *const u64, n: usize, out: *mut u64) -> ResultPair {
    let end = n & !3;
    let mut i = 0usize;
    let mut count = 0usize;
    let mut sums_a = _mm256_setzero_si256();
    let mut sums_b = _mm256_setzero_si256();

    let paired_end = n & !7;
    while i < paired_end {
        (count, sums_a) = process_group(x.add(i), out, count, sums_a);
        i = i.wrapping_add(4);
        (count, sums_b) = process_group(x.add(i), out, count, sums_b);
        i = i.wrapping_add(4);
    }
    if i < end {
        (count, sums_a) = process_group(x.add(i), out, count, sums_a);
        i = i.wrapping_add(4);
    }

    let mut sum = horizontal_sum(_mm256_add_epi64(sums_a, sums_b));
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
