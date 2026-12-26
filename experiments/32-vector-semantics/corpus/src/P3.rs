#![no_std]

use core::arch::x86_64::*;

type V = __m256i;

// Each bit position is an independent counter. Return (carry, sum).
#[inline(always)]
unsafe fn csa(a: V, b: V, c: V) -> (V, V) {
    let ab = _mm256_xor_si256(a, b);
    let carry = _mm256_or_si256(_mm256_and_si256(a, b), _mm256_and_si256(ab, c));
    (carry, _mm256_xor_si256(ab, c))
}

// p points to four words with a valid predecessor.
#[inline(always)]
unsafe fn delta(p: *const u64) -> V {
    _mm256_xor_si256(
        _mm256_loadu_si256(p.cast()),
        _mm256_loadu_si256(p.sub(1).cast()),
    )
}

#[inline(always)]
unsafe fn byte_counts(v: V) -> V {
    let table = _mm256_broadcastsi128_si256(_mm_setr_epi8(
        0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2, 3, 2, 3, 3, 4,
    ));
    let mask = _mm256_set1_epi8(15);
    let lo = _mm256_and_si256(v, mask);
    let hi = _mm256_and_si256(_mm256_srli_epi16::<4>(v), mask);
    _mm256_add_epi8(_mm256_shuffle_epi8(table, lo), _mm256_shuffle_epi8(table, hi))
}

#[inline(always)]
unsafe fn count_pair(p: *const u64) -> V {
    _mm256_add_epi8(byte_counts(delta(p)), byte_counts(delta(p.add(4))))
}

#[no_mangle]
#[target_feature(enable = "avx2,popcnt")]
pub unsafe extern "C" fn worker(x: *const u64, n: usize) -> u64 {
    if n < 2 {
        return 0;
    }

    let mut result = 0u64;
    let mut i = 1;
    if n >= 16 {
        // Provide the missing predecessor in lane zero by duplicating x[0].
        let first = _mm256_loadu_si256(x.cast());
        let mut d0 = _mm256_xor_si256(first, _mm256_permute4x64_epi64::<0x90>(first));
        let zero = _mm256_setzero_si256();
        let mut total = zero;
        let mut bytes;
        if n >= 32 {
            let mut ones = zero;
            let mut twos = zero;
            let mut fours = zero;
            i = 0;
            loop {
                let p = x.add(i);
                let (a, s) = csa(ones, d0, delta(p.add(4)));
                let (b, s) = csa(s, delta(p.add(8)), delta(p.add(12)));
                let (c, t) = csa(twos, a, b);
                let (a, s) = csa(s, delta(p.add(16)), delta(p.add(20)));
                let (b, s) = csa(s, delta(p.add(24)), delta(p.add(28)));
                let (d, t) = csa(t, a, b);
                let (eights, f) = csa(fours, c, d);
                ones = s;
                twos = t;
                fours = f;
                total = _mm256_add_epi64(total, _mm256_sad_epu8(byte_counts(eights), zero));
                i += 32;
                if n - i < 32 {
                    break;
                }
                d0 = delta(x.add(i));
            }
            total = _mm256_slli_epi64::<3>(total);
            let f = byte_counts(fours);
            let ft = _mm256_add_epi8(_mm256_add_epi8(f, f), byte_counts(twos));
            bytes = _mm256_add_epi8(_mm256_add_epi8(ft, ft), byte_counts(ones));
        } else {
            bytes = byte_counts(d0);
            i = 4;
        }

        // At most 7 * 8 counts per byte from the low bits and 7 * 8 more here.
        if n - i >= 16 {
            let a = count_pair(x.add(i));
            let b = count_pair(x.add(i + 8));
            bytes = _mm256_add_epi8(bytes, _mm256_add_epi8(a, b));
            i += 16;
        }
        if n - i >= 8 {
            bytes = _mm256_add_epi8(bytes, count_pair(x.add(i)));
            i += 8;
        }
        if n - i >= 4 {
            bytes = _mm256_add_epi8(bytes, byte_counts(delta(x.add(i))));
            i += 4;
        }
        total = _mm256_add_epi64(total, _mm256_sad_epu8(bytes, zero));
        let halves = _mm_add_epi64(
            _mm256_castsi256_si128(total),
            _mm256_extracti128_si256::<1>(total),
        );
        result = _mm_cvtsi128_si64(_mm_add_epi64(halves, _mm_srli_si128::<8>(halves))) as u64;
    }

    if i < n {
        let mut prev = *x.add(i - 1);
        while i < n {
            let next = *x.add(i);
            result += (prev ^ next).count_ones() as u64;
            prev = next;
            i += 1;
        }
    }
    result
}
