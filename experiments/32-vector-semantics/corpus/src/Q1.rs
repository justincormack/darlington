#![no_std]

use core::arch::x86_64::*;

// Each bit position is a separate counter. Keep the low bit in a and
// return the carry to the next higher bit plane.
#[inline(always)]
unsafe fn carry(a: &mut __m256i, b: __m256i, c: __m256i) -> __m256i {
    let ab = _mm256_xor_si256(*a, b);
    let high = _mm256_or_si256(_mm256_and_si256(*a, b), _mm256_and_si256(ab, c));
    *a = _mm256_xor_si256(ab, c);
    high
}

#[inline(always)]
unsafe fn four(p: *const __m256i, ones: &mut __m256i, twos: &mut __m256i) -> __m256i {
    let a = carry(ones, _mm256_loadu_si256(p), _mm256_loadu_si256(p.add(1)));
    let b = carry(ones, _mm256_loadu_si256(p.add(2)), _mm256_loadu_si256(p.add(3)));
    carry(twos, a, b)
}

#[inline(always)]
unsafe fn eight(
    p: *const __m256i,
    ones: &mut __m256i,
    twos: &mut __m256i,
    fours: &mut __m256i,
) -> __m256i {
    let a = four(p, ones, twos);
    let b = four(p.add(4), ones, twos);
    carry(fours, a, b)
}

#[inline(always)]
unsafe fn pop(v: __m256i) -> __m256i {
    // SAD sums (4 + popcount(lo)) - (4 - popcount(hi)) in each u64.
    let plus = _mm256_setr_epi8(
        4, 5, 5, 6, 5, 6, 6, 7, 5, 6, 6, 7, 6, 7, 7, 8,
        4, 5, 5, 6, 5, 6, 6, 7, 5, 6, 6, 7, 6, 7, 7, 8,
    );
    let minus = _mm256_setr_epi8(
        4, 3, 3, 2, 3, 2, 2, 1, 3, 2, 2, 1, 2, 1, 1, 0,
        4, 3, 3, 2, 3, 2, 2, 1, 3, 2, 2, 1, 2, 1, 1, 0,
    );
    let mask = _mm256_set1_epi8(15);
    let lo = _mm256_and_si256(v, mask);
    let hi = _mm256_and_si256(_mm256_srli_epi16::<4>(v), mask);
    _mm256_sad_epu8(_mm256_shuffle_epi8(plus, lo), _mm256_shuffle_epi8(minus, hi))
}

#[inline(always)]
unsafe fn whole_words(mut p: *const u64, mut len: usize) -> u32 {
    let mut count = 0;
    if len >= 4 {
        let zero = _mm256_setzero_si256();
        let mut sum = zero;
        if len >= 64 {
            let mut ones = zero;
            let mut twos = zero;
            let mut fours = zero;
            let mut eights = zero;
            while len >= 64 {
                let v = p.cast::<__m256i>();
                let a = eight(v, &mut ones, &mut twos, &mut fours);
                let b = eight(v.add(8), &mut ones, &mut twos, &mut fours);
                let sixteens = carry(&mut eights, a, b);
                sum = _mm256_add_epi64(sum, pop(sixteens));
                p = p.add(64);
                len -= 64;
            }
            let high = _mm256_add_epi64(
                _mm256_slli_epi64::<4>(sum),
                _mm256_slli_epi64::<3>(pop(eights)),
            );
            let mid = _mm256_add_epi64(
                _mm256_slli_epi64::<2>(pop(fours)),
                _mm256_slli_epi64::<1>(pop(twos)),
            );
            sum = _mm256_add_epi64(high, _mm256_add_epi64(mid, pop(ones)));
        }
        while len >= 16 {
            let v = p.cast::<__m256i>();
            let a = pop(_mm256_loadu_si256(v));
            let b = pop(_mm256_loadu_si256(v.add(1)));
            let c = pop(_mm256_loadu_si256(v.add(2)));
            let d = pop(_mm256_loadu_si256(v.add(3)));
            let ab = _mm256_add_epi64(a, b);
            let cd = _mm256_add_epi64(c, d);
            sum = _mm256_add_epi64(sum, _mm256_add_epi64(ab, cd));
            p = p.add(16);
            len -= 16;
        }
        while len >= 4 {
            sum = _mm256_add_epi64(sum, pop(_mm256_loadu_si256(p.cast())));
            p = p.add(4);
            len -= 4;
        }
        let pair = _mm_add_epi64(_mm256_castsi256_si128(sum), _mm256_extracti128_si256::<1>(sum));
        count = _mm_cvtsi128_si64(pair) as u32 + _mm_extract_epi64::<1>(pair) as u32;
    }
    if len >= 2 {
        count += (*p).count_ones() + (*p.add(1)).count_ones();
        p = p.add(2);
    }
    if len & 1 != 0 {
        count += (*p).count_ones();
    }
    count
}

#[inline(always)]
unsafe fn range(x: *const u64, start: u32, end: u32) -> u32 {
    if start == end {
        return 0;
    }
    let first = (start >> 6) as usize;
    let last = ((end - 1) >> 6) as usize;
    let skip = start & 63;
    let trim = end.wrapping_neg() & 63;
    let head = *x.add(first);
    if first == last {
        return ((head & (u64::MAX >> trim)) >> skip).count_ones();
    }
    let edges = (head >> skip).count_ones() + (*x.add(last) << trim).count_ones();
    edges + whole_words(x.add(first + 1), last - first - 1)
}

#[no_mangle]
#[target_feature(enable = "avx2,popcnt")]
pub unsafe extern "C" fn work(
    x: *const u64,
    _n: usize,
    q: *const u32,
    m: usize,
    out: *mut u32,
    _scratch: *mut u32,
) {
    for j in 0..m {
        let endpoints = q.add(2 * j);
        *out.add(j) = range(x, *endpoints, *endpoints.add(1));
    }
}
